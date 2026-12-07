"""Asistente EHS de Seikoo — CLI.

Preguntas de seguridad y salud en el trabajo respondidas con base en
documentos normativos (NOM-035, NOM-036-1, NOM-030, Ley Silla) mediante
RAG + Llama 3.1 (Groq).

Uso:
    python asistente.py "¿Cuánto peso puede levantar un trabajador?"
    python asistente.py --sin-llama "¿Qué es un factor de riesgo psicosocial?"
    GROQ_API_KEY=... python asistente.py --top-k 4 "pregunta..."

Sin GROQ_API_KEY (o con --sin-llama) el asistente responde en modo
extractivo: devuelve los fragmentos normativos más relevantes con sus
citas. El modo extractivo es el fallback documentado y no inventa
contenido fuera de los documentos.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

# Permite ejecutar `python asistente.py` desde app/ o desde la raíz.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from rag import (  # noqa: E402
    Recuperador,
    construir_contexto,
    cargar_documentos,
)

# Instrucciones de tono Seikoo (Challenge 3: ajuste de tono).
# En el módulo, el tono se ajustaría con LoRA; aquí se aplica con el
# prompt del sistema porque no contamos con un modelo afinado propio.
SYSTEM_PROMPT = """Eres el Asistente EHS de Seikoo Consultoría, un consultor experto en
seguridad y salud en el trabajo en México. Respondes en español, con un
tono profesional, claro y práctico, orientado a ayudar a empleadores y
trabajadores a cumplir la normativa.

Reglas:
- Responde ÚNICAMENTE con base en el contexto normativo proporcionado.
- Si el contexto no contiene la respuesta, dilo claramente: "No encontré
  esa información en los documentos de referencia" y sugiere consultar el
  texto oficial de la norma o a un consultor de Seikoo.
- Cita siempre la fuente entre corchetes, por ejemplo [NOM-035-STPS-2018,
  p. 1].
- Usa viñetas y un cierre con una acción concreta recomendada.
- No inventes cifras, artículos ni obligaciones que no estén en el
  contexto. Si la cifra es aproximada, indícalo.
- Al final, añade una línea: "Resumen elaborado por Seikoo Consultoría
  con fines informativos; el texto oficial es la norma publicada en el DOF."
"""

MODELO_LLAMA = "llama-3.1-8b-instant"


def generar_con_llama(pregunta: str, contexto: str) -> str | None:
    """Genera la respuesta con Llama 3.1 vía Groq. None si no hay key."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return None
    try:
        from groq import Groq
    except ImportError:
        print("Aviso: el paquete 'groq' no está instalado.", file=sys.stderr)
        return None
    cliente = Groq(api_key=api_key)
    respuesta = cliente.chat.completions.create(
        model=MODELO_LLAMA,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",
             "content": f"Contexto normativo:\n{contexto}\n\n"
                        f"Pregunta: {pregunta}"},
        ],
        temperature=0.2,
        max_tokens=700,
    )
    return respuesta.choices[0].message.content.strip()


def respuesta_extractiva(pregunta: str, resultados) -> str:
    """Fallback sin LLM: responde con los fragmentos recuperados y citas."""
    lineas = [
        "Modo sin LLM (no hay GROQ_API_KEY). Respuesta basada en los "
        "fragmentos normativos más relevantes:",
        "",
    ]
    for i, (chunk, puntaje) in enumerate(resultados, start=1):
        lineas.append(f"[{i}] {chunk.texto}")
        lineas.append(f"    Fuente: {chunk.cita()} (relevancia: {puntaje:.2f})")
        lineas.append("")
    lineas.append(
        "Resumen elaborado por Seikoo Consultoría con fines informativos; "
        "el texto oficial es la norma publicada en el DOF.")
    return "\n".join(lineas)


def responder(pregunta: str, recuperador: Recuperador,
              top_k: int = 3, usar_llama: bool = True) -> tuple[str, list]:
    """Recupera contexto y genera la respuesta. Devuelve (respuesta, fuentes)."""
    resultados = recuperador.recuperar(pregunta, k=top_k)
    if not resultados:
        return ("No encontré información relacionada en los documentos de "
                "referencia (NOM-035 y NOM-036-1). Consulta el texto oficial "
                "de la norma o a un consultor de Seikoo.", [])
    contexto = construir_contexto(resultados)
    fuentes = [chunk.cita() for chunk, _ in resultados]
    respuesta = None
    if usar_llama:
        respuesta = generar_con_llama(pregunta, contexto)
    if respuesta is None:
        respuesta = respuesta_extractiva(pregunta, resultados)
    return respuesta, fuentes


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Asistente EHS de Seikoo (RAG + Llama 3.1)")
    parser.add_argument("pregunta", nargs="?", help="Pregunta a responder")
    parser.add_argument("--top-k", type=int, default=3,
                        help="Fragmentos a recuperar (por defecto 3)")
    parser.add_argument("--sin-llama", action="store_true",
                        help="No usar Groq/Llama; responder en modo extractivo")
    parser.add_argument("--docs", default=None,
                        help="Carpeta con los PDF (por defecto ../docs)")
    args = parser.parse_args()

    if not args.pregunta:
        parser.print_help()
        return 2

    docs = Path(args.docs) if args.docs else Path(__file__).resolve().parent.parent / "docs"
    chunks = cargar_documentos(docs)
    if not chunks:
        print(f"Error: no se encontraron PDFs en {docs}", file=sys.stderr)
        return 1
    recuperador = Recuperador(chunks)
    print(f"Corpus cargado: {len(chunks)} fragmentos de {len(list(docs.glob('*.pdf')))} PDF.\n")

    respuesta, fuentes = responder(args.pregunta, recuperador,
                                   top_k=args.top_k,
                                   usar_llama=not args.sin_llama)
    print(respuesta)
    if fuentes:
        print("\nFuentes consultadas:")
        for fuente in fuentes:
            print(f"  - {fuente}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
