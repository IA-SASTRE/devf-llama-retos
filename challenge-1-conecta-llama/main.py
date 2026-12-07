"""Demo por CLI del Challenge 1: conecta con Llama 3.1.

Uso:
    python main.py                          # pregunta por defecto (NOM-036-1)
    python main.py "¿Qué es la Ley Silla?" # tu propia pregunta
    python main.py --backend ollama "¿Qué dice la NOM-030-STPS-2009?"
    python main.py --stream "¿Qué es la NOM-036-1-STPS-2018?"

Requisitos: ver README.md (GROQ_API_KEY en .env, o Ollama local).
"""

from __future__ import annotations

import argparse
import sys

from dotenv import load_dotenv

from llama_client import LlamaClient, LlamaClientError

DEFAULT_QUESTION = (
    "¿Cuáles son los principales factores de riesgo ergonómico "
    "que identifica la NOM-036-1-STPS-2018 y cómo se evalúan?"
)


def main() -> int:
    load_dotenv()  # carga GROQ_API_KEY desde .env si existe
    parser = argparse.ArgumentParser(
        description="Challenge 1 DEV.F: conversa con Llama 3.1 (Groq u Ollama)."
    )
    parser.add_argument("pregunta", nargs="?", default=DEFAULT_QUESTION,
                        help="Pregunta para Llama 3.1")
    parser.add_argument("--backend", choices=["groq", "ollama"],
                        default="groq", help="Backend a usar (defecto: groq)")
    parser.add_argument("--stream", action="store_true",
                        help="Mostrar la respuesta en streaming")
    parser.add_argument("--model", default=None,
                        help="Modelo a usar (defecto según backend)")
    args = parser.parse_args()

    try:
        client = LlamaClient(backend=args.backend, model=args.model)
    except LlamaClientError as exc:
        print(f"Error de configuración: {exc}", file=sys.stderr)
        return 1

    print(f"Backend: {client.backend} | Modelo: {client.model}")
    print(f"Pregunta: {args.pregunta}\n")
    try:
        if args.stream:
            for chunk in client.chat_stream(args.pregunta):
                print(chunk, end="", flush=True)
            print()
        else:
            print(client.chat(args.pregunta))
    except LlamaClientError as exc:
        print(f"Error al llamar a Llama 3.1: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
