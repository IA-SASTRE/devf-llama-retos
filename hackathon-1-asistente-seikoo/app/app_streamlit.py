"""Asistente EHS de Seikoo — interfaz web con Streamlit.

Uso:
    streamlit run app_streamlit.py

Responde preguntas de seguridad y salud en el trabajo con base en los
PDF normativos de docs/ (RAG + Llama 3.1 vía Groq). Sin GROQ_API_KEY,
responde en modo extractivo con los fragmentos y sus citas.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

from asistente import responder  # noqa: E402
from rag import Recuperador, cargar_documentos  # noqa: E402

st.set_page_config(page_title="Seikoo Asistente EHS",
                   page_icon="🦺", layout="centered")

st.title("🦺 Seikoo Asistente EHS")
st.markdown(
    "Preguntas de seguridad y salud en el trabajo respondidas con base en "
    "documentos normativos mexicanos (NOM-035, NOM-036-1, NOM-030, Ley "
    "Silla). Las respuestas citan siempre su fuente."
)

DOCS = Path(__file__).resolve().parent.parent / "docs"


@st.cache_resource
def _cargar_recuperador() -> Recuperador:
    chunks = cargar_documentos(DOCS)
    return Recuperador(chunks)


recuperador = _cargar_recuperador()
pdfs = sorted(p.name for p in DOCS.glob("*.pdf"))
st.caption(f"Corpus: {len(recuperador.chunks)} fragmentos de "
           f"{len(pdfs)} documentos: {', '.join(pdfs)}")

con_llama = bool(os.getenv("GROQ_API_KEY"))
st.caption("Modo: Llama 3.1 (Groq)" if con_llama
           else "Modo: extractivo (sin GROQ_API_KEY) — muestra los "
           "fragmentos normativos con sus citas")

ejemplos = [
    "¿Cuánto peso puede levantar manualmente un trabajador?",
    "¿Qué es un factor de riesgo psicosocial según la NOM-035?",
    "¿Qué obligaciones tiene el patrón para prevenir riesgos psicosociales?",
]
for ejemplo in ejemplos:
    if st.button(ejemplo, key=ejemplo):
        st.session_state["pregunta"] = ejemplo

pregunta = st.text_input(
    "Tu pregunta:",
    value=st.session_state.get("pregunta", ""),
    placeholder="Ej. ¿Cuánto peso puede levantar manualmente un trabajador?",
)
top_k = st.slider("Fragmentos a recuperar", 1, 5, 3)

if st.button("Responder") and pregunta.strip():
    with st.spinner("Consultando los documentos normativos..."):
        respuesta, fuentes = responder(pregunta, recuperador,
                                       top_k=top_k, usar_llama=con_llama)
    st.markdown("### Respuesta")
    st.write(respuesta)
    if fuentes:
        st.markdown("### Fuentes consultadas")
        for fuente in fuentes:
            st.markdown(f"- {fuente}")

st.divider()
st.caption(
    "Resumen elaborado por Seikoo Consultoría con fines informativos; "
    "el texto oficial es la norma publicada en el DOF.")
