# Challenge 2 — Asistente con RAG (Llama + PDF)

**Curso:** DEV.F "IA Aplicada con Modelos Abiertos" — Módulo 1
**Alumno:** Eduardo Sastre Flores (Seikoo Consultoría, México)

Asistente que responde preguntas sobre la **NOM-036-1-STPS-2018** (factores de riesgo
ergonómico) recuperando información de un PDF y generando respuestas con **Llama 3.1 vía Groq**.
Nada de lo que responde es inventado: toda afirmación viene de un fragmento del documento,
con su página citada.

## Cómo funciona el RAG, paso a paso

1. **Carga** — `load_pdf()` extrae el texto de `docs/guia-nom-036-1-seikoo.pdf` con
   `pypdf`, página por página.
2. **Troceado (chunking)** — `chunk_text()` divide el texto en fragmentos de ~800
   caracteres con 150 de solapamiento, sin cortar palabras a la mitad. Cada fragmento
   guarda su página de origen para poder citarla.
3. **Embeddings** — cada fragmento se convierte en un vector:
   - Preferido: `sentence-transformers` (`all-MiniLM-L6-v2`).
   - Alternativa documentada: **TF-IDF con scikit-learn**. El código detecta
     automáticamente qué backend está disponible y lo imprime. En este entorno
     `sentence-transformers` no se pudo instalar (la descarga de torch falla por
     red), así que el sistema corre con TF-IDF y recupera correctamente los
     fragmentos en las 3 preguntas de ejemplo.
4. **Índice y recuperación** — ante una pregunta se calcula la similitud de coseno
   contra todos los fragmentos y se devuelven los **top-k** (por defecto 3) con su
   página y su puntaje.
5. **Prompt engineering** — `SYSTEM_PROMPT` da instrucciones claras al modelo:
   responder solo con la información recuperada, citar la página (`Guía NOM-036-1, pág. N`),
   admitir cuando no sabe y no dar diagnósticos médicos.
6. **Generación** — Llama 3.1 (`llama-3.1-8b-instant`) vía Groq, con `temperature=0.2`
   para respuestas fieles al contexto.

## Instalación

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # agrega tu GROQ_API_KEY de https://console.groq.com/keys
```

## Cómo correrlo

```bash
# Una pregunta (fragmentos + respuesta de Llama):
python main.py --pregunta "¿Cuál es el límite recomendado para el levantamiento manual de cargas?"

# Solo recuperación, sin llamar a Llama (no necesita API key):
python main.py --pregunta "¿Qué métodos se usan para evaluar las posturas forzadas?" --solo-recuperacion

# Modo interactivo:
python main.py

# Otro PDF o más fragmentos:
python main.py --pdf docs/otro.pdf --top-k 5 --pregunta "..."
```

El notebook `challenge-2-rag.ipynb` recorre los mismos pasos celda por celda.

## Cómo cambiar el PDF

1. Sustituye `docs/guia-nom-036-1-seikoo.pdf` por tu documento (o ponlo en `docs/`).
2. Vuelve a correr `main.py` o el notebook con `--pdf docs/tu-archivo.pdf`.
3. Si tu documento es largo, ajusta `chunk_size` y `overlap` en `RAGAssistant(...)`.
4. Para regenerar la guía de ejemplo: `python scripts/crear_guia_pdf.py`.

## Archivos

| Archivo | Descripción |
|---|---|
| `docs/guia-nom-036-1-seikoo.pdf` | PDF de ejemplo (2 págs.): guía breve de la NOM-036-1-STPS-2018 |
| `scripts/crear_guia_pdf.py` | Genera el PDF de ejemplo con fpdf2 |
| `rag_assistant.py` | Módulo RAG: carga, troceado, embeddings, recuperación, prompt y generación |
| `main.py` | CLI: responde preguntas y muestra las fuentes recuperadas |
| `challenge-2-rag.ipynb` | Notebook con el flujo completo paso a paso |
| `ejemplo-qa.md` | 3 preguntas y respuestas con sus fuentes (recuperación real; generación marcada como ejemplo porque no había API key) |
| `requirements.txt` | Dependencias |
| `.env.example` | Plantilla de variables de entorno (GROQ_API_KEY) |
| `README.md` | Este archivo |

## Notas

- El `.env` con la clave **nunca** se sube al repositorio (está en `.gitignore`).
- Sin `GROQ_API_KEY`, el programa muestra los fragmentos recuperados y avisa que
  falta la clave; la recuperación funciona igual.
- Los puntajes de similitud TF-IDF son bajos en valor absoluto (0.1–0.5) pero el
  orden es correcto: el fragmento relevante queda siempre en primer lugar.
