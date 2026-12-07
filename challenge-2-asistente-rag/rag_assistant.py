"""Asistente con RAG sobre un PDF — Challenge 2, DEV.F "IA Aplicada con Modelos Abiertos".

Flujo RAG (Retrieval-Augmented Generation):
    1. Carga: se extrae el texto del PDF con pypdf, página por página.
    2. Troceado (chunking): el texto se divide en fragmentos con solapamiento
       para no cortar ideas a la mitad. Cada fragmento guarda su página de origen.
    3. Embeddings e índice: cada fragmento se convierte en un vector.
       - Preferido: sentence-transformers "all-MiniLM-L6-v2".
       - Alternativa (si no se puede instalar, p. ej. por el peso de torch):
         TF-IDF con scikit-learn. El código detecta automáticamente qué
         backend está disponible y lo indica en `backend`.
    4. Recuperación: ante una pregunta, se buscan los top-k fragmentos más
       parecidos (similitud de coseno) y se devuelven con su página (citas).
    5. Prompt engineering: un prompt de sistema con instrucciones claras le
       dice al modelo cómo responder (solo con la información recuperada,
       citando la página, y admitiendo cuando no sabe).
    6. Generación: Llama 3.1 vía Groq (API key en GROQ_API_KEY).

Uso:
    from rag_assistant import RAGAssistant
    rag = RAGAssistant("docs/guia-nom-036-1-seikoo.pdf")
    print(rag.retrieve("¿Cuál es el límite de carga manual?"))
    print(rag.answer("¿Cuál es el límite de carga manual?"))
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

import numpy as np
from dotenv import load_dotenv
from pypdf import PdfReader

load_dotenv()

# ---------------------------------------------------------------------------
# Prompt engineering: instrucciones claras que guían al modelo
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """Eres un asistente de Seikoo Consultoría, empresa mexicana de seguridad
y salud en el trabajo. Respondes preguntas sobre la NOM-036-1-STPS-2018
(factores de riesgo ergonómico) usando ÚNICAMENTE la información de los
fragmentos del documento que se te proporcionan como contexto.

Reglas:
1. Responde en español, de forma clara y directa, como consultor EHS.
2. Basa tu respuesta solo en los fragmentos dados. No inventes datos,
   cifras ni artículos de la norma que no aparezcan en el contexto.
3. Cita la fuente de cada afirmación importante con el formato
   (Guía NOM-036-1, pág. N).
4. Si los fragmentos no contienen la respuesta, dilo claramente:
   "No encontré esa información en la guía" y sugiere qué documento
   consultar o qué preguntar en su lugar.
5. No des diagnósticos médicos ni recomendaciones de salud personales;
   limita tus respuestas a la prevención de riesgos en el trabajo.
"""

GROQ_MODEL_DEFAULT = "llama-3.1-8b-instant"


@dataclass
class Chunk:
    """Un fragmento del PDF con su página de origen (para citar)."""

    text: str
    page: int
    score: float = 0.0


# ---------------------------------------------------------------------------
# 1. Carga del PDF
# ---------------------------------------------------------------------------
def load_pdf(path: str) -> list[tuple[int, str]]:
    """Extrae el texto del PDF. Devuelve [(nº de página, texto), ...]."""
    reader = PdfReader(path)
    paginas = []
    for i, page in enumerate(reader.pages, start=1):
        texto = (page.extract_text() or "").strip()
        if texto:
            paginas.append((i, texto))
    return paginas


# ---------------------------------------------------------------------------
# 2. Troceado (chunking) con solapamiento
# ---------------------------------------------------------------------------
def chunk_text(texto: str, page: int, chunk_size: int = 800, overlap: int = 150) -> list[Chunk]:
    """Divide el texto en fragmentos de ~chunk_size caracteres con solapamiento."""
    texto = re.sub(r"\s+", " ", texto).strip()
    chunks: list[Chunk] = []
    inicio = 0
    while inicio < len(texto):
        # Empezar en un límite de palabra, no a mitad de una.
        if inicio > 0:
            espacio = texto.find(" ", inicio)
            if espacio != -1 and espacio < inicio + 50:
                inicio = espacio + 1
        fin = inicio + chunk_size
        fragmento = texto[inicio:fin]
        # No cortar a mitad de palabra: retrocede al último espacio.
        if fin < len(texto) and " " in fragmento:
            corte = fragmento.rfind(" ")
            fragmento = fragmento[:corte]
            fin = inicio + corte
        chunks.append(Chunk(text=fragmento.strip(), page=page))
        if fin >= len(texto):
            break
        inicio = fin - overlap
    return chunks


# ---------------------------------------------------------------------------
# 3. Embeddings e índice de similitud
# ---------------------------------------------------------------------------
class EmbeddingIndex:
    """Índice de vectores con detección automática de backend.

    Backend preferido: sentence-transformers (all-MiniLM-L6-v2).
    Alternativa documentada: TF-IDF (scikit-learn), útil cuando no se puede
    instalar torch/sentence-transformers.
    """

    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.backend = "tfidf"
        self._modelo = None
        self._vectorizer = None
        try:
            from sentence_transformers import SentenceTransformer

            self._modelo = SentenceTransformer("all-MiniLM-L6-v2")
            self.backend = "sentence-transformers"
        except Exception as exc:  # noqa: BLE001 - cualquier fallo -> TF-IDF
            print(f"[info] sentence-transformers no disponible ({exc}). "
                  "Usando TF-IDF (scikit-learn) como alternativa.")
        self._indexar()

    def _indexar(self):
        textos = [c.text for c in self.chunks]
        if self.backend == "sentence-transformers":
            self._vectores = np.asarray(
                self._modelo.encode(textos, normalize_embeddings=True)
            )
        else:
            from sklearn.feature_extraction.text import TfidfVectorizer

            self._vectorizer = TfidfVectorizer()
            matriz = self._vectorizer.fit_transform(textos)
            self._vectores = np.asarray(matriz.todense())
            # Normalizar para usar similitud de coseno como producto punto.
            normas = np.linalg.norm(self._vectores, axis=1, keepdims=True)
            self._vectores = self._vectores / np.maximum(normas, 1e-9)

    def _vector_pregunta(self, pregunta: str) -> np.ndarray:
        if self.backend == "sentence-transformers":
            return np.asarray(
                self._modelo.encode([pregunta], normalize_embeddings=True)[0]
            )
        vec = np.asarray(self._vectorizer.transform([pregunta]).todense())[0]
        norma = np.linalg.norm(vec)
        return vec / max(norma, 1e-9)

    def search(self, pregunta: str, top_k: int = 3) -> list[Chunk]:
        """Recupera los top-k fragmentos más parecidos a la pregunta."""
        vec = self._vector_pregunta(pregunta)
        similitudes = self._vectores @ vec
        orden = np.argsort(similitudes)[::-1][:top_k]
        resultados = []
        for idx in orden:
            chunk = self.chunks[int(idx)]
            resultados.append(
                Chunk(text=chunk.text, page=chunk.page, score=float(similitudes[int(idx)]))
            )
        return resultados


# ---------------------------------------------------------------------------
# 4-6. Asistente RAG: recuperación + prompt + generación con Llama (Groq)
# ---------------------------------------------------------------------------
@dataclass
class RAGAssistant:
    pdf_path: str = "docs/guia-nom-036-1-seikoo.pdf"
    chunk_size: int = 800
    overlap: int = 150
    model: str = field(default_factory=lambda: os.getenv("GROQ_MODEL", GROQ_MODEL_DEFAULT))
    chunks: list[Chunk] = field(init=False)
    index: EmbeddingIndex = field(init=False)

    def __post_init__(self):
        self.chunks = []
        for page, texto in load_pdf(self.pdf_path):
            self.chunks.extend(chunk_text(texto, page, self.chunk_size, self.overlap))
        self.index = EmbeddingIndex(self.chunks)
        print(f"[RAG] PDF cargado: {len(self.chunks)} fragmentos "
              f"(backend de embeddings: {self.index.backend})")

    def retrieve(self, pregunta: str, top_k: int = 3) -> list[Chunk]:
        """Recupera los fragmentos más relevantes con su página y puntaje."""
        return self.index.search(pregunta, top_k=top_k)

    def build_prompt(self, pregunta: str, top_k: int = 3) -> list[dict]:
        """Arma los mensajes para Llama: sistema + contexto + pregunta."""
        fragmentos = self.retrieve(pregunta, top_k=top_k)
        contexto = "\n\n".join(
            f"[Fragmento, pág. {c.page}] {c.text}" for c in fragmentos
        )
        return [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    "Contexto recuperado del documento:\n"
                    f"{contexto}\n\n"
                    f"Pregunta: {pregunta}\n"
                    "Responde usando solo el contexto anterior y cita las páginas."
                ),
            },
        ]

    def answer(self, pregunta: str, top_k: int = 3) -> str:
        """Genera la respuesta con Llama 3.1 vía Groq, basada en el contexto."""
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError(
                "Falta GROQ_API_KEY. Copia .env.example a .env y agrega tu clave de Groq."
            )
        from groq import Groq

        cliente = Groq(api_key=api_key)
        mensajes = self.build_prompt(pregunta, top_k=top_k)
        resp = cliente.chat.completions.create(
            model=self.model, messages=mensajes, temperature=0.2, max_tokens=800
        )
        return resp.choices[0].message.content.strip()
