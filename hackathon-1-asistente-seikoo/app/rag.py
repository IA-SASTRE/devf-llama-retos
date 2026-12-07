"""RAG mínimo para el Asistente EHS de Seikoo.

Lee los PDFs de ``docs/``, los divide en fragmentos (chunks) y recupera los
más relevantes para una pregunta con TF-IDF implementado en Python puro
(sin dependencias pesadas). Cada fragmento conserva su fuente (archivo y
página) para poder citarla en la respuesta.
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader

# Palabras sin contenido semántico para la búsqueda (español).
STOPWORDS = {
    "el", "la", "los", "las", "de", "del", "en", "y", "a", "con", "para",
    "por", "que", "se", "su", "sus", "al", "un", "una", "unos", "unas",
    "es", "son", "como", "más", "pero", "o", "u", "si", "no", "este",
    "esta", "estos", "estas", "ese", "esa", "eso", "su", "sus", "al",
    "lo", "le", "les", "me", "te", "nos", "os", "ya", "cuando", "donde",
    "qué", "cuál", "cuáles", "cómo", "cuánto", "cuánta", "ser", "estar",
    "hay", "fue", "han", "sobre", "entre", "hasta", "desde", "sin",
    "también", "muy", "cada", "todo", "todos", "toda", "todas", "uno",
    "dos", "tres", "puede", "pueden", "debe", "deben", "será",
}


@dataclass
class Chunk:
    """Un fragmento de documento con su fuente."""

    texto: str
    fuente: str  # p. ej. "NOM-035-STPS-2018-resumen.pdf, p. 1"

    def cita(self) -> str:
        return self.fuente


def _normalizar(texto: str) -> str:
    texto = texto.lower()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto


def _tokens(texto: str) -> list[str]:
    palabras = re.findall(r"[a-záéíóúñ0-9]+", _normalizar(texto))
    return [p for p in palabras if p not in STOPWORDS and len(p) > 2]


def _unir_lineas(texto: str) -> str:
    """Une las líneas cortadas por el salto de línea del PDF.

    pypdf devuelve el texto con un salto por cada línea visual; una frase
    puede quedar partida en varias líneas. Se unen las líneas que no
    terminan en signo de puntuación final.
    """
    texto = re.sub(r"(?<![.!?:])\n(?!\n)", " ", texto)
    return texto


SINONIMOS = {
    "peso": ["masa", "carga"],
    "masa": ["peso", "carga"],
    "carga": ["cargas", "masa", "peso"],
    "cargas": ["carga", "masa"],
    "levantar": ["levantamiento"],
    "levantamiento": ["levantar"],
    "trabajador": ["trabajadores", "personal"],
    "trabajadores": ["trabajador"],
    "psicosocial": ["psicosociales"],
    "psicosociales": ["psicosocial"],
    "jornada": ["horas", "tiempo"],
    "silla": ["sillas", "descanso", "bipedestacion"],
    "descanso": ["pausas", "silla"],
}


def cargar_documentos(directorio: Path) -> list[Chunk]:
    """Lee todos los PDF de ``directorio`` y los divide en chunks.

    Un chunk = un párrafo largo o un bloque de ~600 caracteres, sin cortar
    frases a la mitad cuando es posible.
    """
    chunks: list[Chunk] = []
    for pdf in sorted(directorio.glob("*.pdf")):
        lector = PdfReader(str(pdf))
        for i, pagina in enumerate(lector.pages, start=1):
            texto = pagina.extract_text() or ""
            texto = _unir_lineas(texto)
            for bloque in _dividir_en_bloques(texto):
                chunks.append(Chunk(
                    texto=bloque.strip(),
                    fuente=f"{pdf.name}, p. {i}",
                ))
    return chunks


def _dividir_en_bloques(texto: str, max_chars: int = 600) -> list[str]:
    """Divide el texto en bloques por párrafos y frases."""
    bloques: list[str] = []
    for parrafo in texto.split("\n"):
        parrafo = parrafo.strip()
        if not parrafo:
            continue
        if len(parrafo) <= max_chars:
            bloques.append(parrafo)
            continue
        # Párrafo largo: cortar por frases.
        actual = ""
        for frase in re.split(r"(?<=[.!?])\s+", parrafo):
            if len(actual) + len(frase) + 1 > max_chars and actual:
                bloques.append(actual)
                actual = frase
            else:
                actual = f"{actual} {frase}".strip()
        if actual:
            bloques.append(actual)
    return bloques


class Recuperador:
    """Recuperación TF-IDF: puntúa cada chunk contra la pregunta."""

    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self._doc_freq: Counter[str] = Counter()
        self._vectores: list[Counter[str]] = []
        for chunk in chunks:
            tokens = Counter(_tokens(chunk.texto))
            self._vectores.append(tokens)
            for token in tokens:
                self._doc_freq[token] += 1
        self._n_docs = max(len(chunks), 1)

    def _idf(self, token: str) -> float:
        return math.log((self._n_docs + 1) / (self._doc_freq.get(token, 0) + 1)) + 1

    def recuperar(self, pregunta: str, k: int = 3) -> list[tuple[Chunk, float]]:
        """Devuelve los ``k`` chunks más relevantes con su puntuación."""
        consulta = Counter(_tokens(pregunta))
        # Expansión con sinónimos del dominio EHS (peso <-> masa, etc.).
        for token in list(consulta):
            for sinonimo in SINONIMOS.get(token, []):
                consulta[sinonimo] += consulta[token] * 0.5
        if not consulta:
            return []
        resultados: list[tuple[Chunk, float]] = []
        for chunk, vector in zip(self.chunks, self._vectores):
            puntaje = 0.0
            for token, veces in consulta.items():
                if token in vector:
                    puntaje += veces * vector[token] * self._idf(token)
            # Bonificación si el chunk contiene la frase exacta.
            if _normalizar(pregunta)[:25] in _normalizar(chunk.texto):
                puntaje += 1.0
            if puntaje > 0:
                resultados.append((chunk, puntaje))
        resultados.sort(key=lambda item: item[1], reverse=True)
        return resultados[:k]


def construir_contexto(resultados: list[tuple[Chunk, float]]) -> str:
    """Arma el bloque de contexto con citas para el prompt."""
    partes = []
    for i, (chunk, _) in enumerate(resultados, start=1):
        partes.append(f"[Fuente {i}: {chunk.cita()}]\n{chunk.texto}")
    return "\n\n".join(partes)
