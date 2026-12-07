"""CLI del asistente RAG — Challenge 2, DEV.F.

Uso:
    # Una pregunta (muestra fragmentos recuperados y la respuesta de Llama):
    python main.py --pregunta "¿Cuál es el límite de carga manual?"

    # Solo recuperación, sin llamar a Llama (no necesita GROQ_API_KEY):
    python main.py --pregunta "¿Qué es el método REBA?" --solo-recuperacion

    # Modo interactivo:
    python main.py

    # Otro PDF o más fragmentos:
    python main.py --pdf docs/otro.pdf --top-k 5 --pregunta "..."
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rag_assistant import RAGAssistant  # noqa: E402


def mostrar_fragmentos(fragmentos, titulo="Fuentes recuperadas"):
    print(f"\n--- {titulo} ---")
    for i, c in enumerate(fragmentos, start=1):
        print(f"\n[{i}] pág. {c.page} | similitud: {c.score:.3f}")
        print(c.text[:400] + ("..." if len(c.text) > 400 else ""))


def responder(rag: RAGAssistant, pregunta: str, top_k: int, solo_recuperacion: bool):
    fragmentos = rag.retrieve(pregunta, top_k=top_k)
    mostrar_fragmentos(fragmentos)
    if solo_recuperacion:
        print("\n(Modo solo-recuperación: no se llamó a Llama.)")
        return
    print("\n--- Respuesta (Llama 3.1 vía Groq) ---")
    try:
        print(rag.answer(pregunta, top_k=top_k))
    except RuntimeError as exc:
        print(f"\n[aviso] {exc}")
        print("Se muestran solo los fragmentos recuperados arriba.")


def main():
    parser = argparse.ArgumentParser(description="Asistente RAG NOM-036-1 (Seikoo)")
    parser.add_argument("--pdf", default="docs/guia-nom-036-1-seikoo.pdf",
                        help="Ruta al PDF base del conocimiento")
    parser.add_argument("--pregunta", help="Pregunta a responder")
    parser.add_argument("--top-k", type=int, default=3,
                        help="Número de fragmentos a recuperar (def. 3)")
    parser.add_argument("--solo-recuperacion", action="store_true",
                        help="Solo muestra los fragmentos, sin generar con Llama")
    args = parser.parse_args()

    rag = RAGAssistant(pdf_path=args.pdf)
    print(f"Backend de embeddings: {rag.index.backend}")

    if args.pregunta:
        responder(rag, args.pregunta, args.top_k, args.solo_recuperacion)
        return

    print("Modo interactivo. Escribe tu pregunta (o 'salir' para terminar).")
    while True:
        try:
            pregunta = input("\nPregunta: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nHasta luego.")
            break
        if not pregunta or pregunta.lower() in {"salir", "exit", "quit"}:
            print("Hasta luego.")
            break
        responder(rag, pregunta, args.top_k, args.solo_recuperacion)


if __name__ == "__main__":
    main()
