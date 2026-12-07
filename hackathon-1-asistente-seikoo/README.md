# 🦺 Seikoo Asistente EHS — Hackathon 1

**Curso:** IA Aplicada con Modelos Abiertos (DEV.F)
**Equipo:** Eduardo Sastre — Seikoo Consultoría, México

Asistente inteligente que responde preguntas de seguridad y salud en el
trabajo con base en documentos normativos mexicanos (NOM-035, NOM-036-1,
NOM-030, Ley Silla), citando siempre sus fuentes. Integra todo el módulo:
conexión con Llama, prompt engineering, RAG y ajuste de tono.

## El problema

En una visita o auditoría, un empleador o trabajador pregunta: *"¿Cuánto
peso puede levantar un trabajador?"* o *"¿Qué me exige la NOM-035?"*. La
respuesta correcta está en normas de decenas de páginas, y buscarla a mano
toma minutos que no hay en planta. Peor: un modelo generativo sin
contexto puede inventar cifras o artículos que no existen.

## La solución

Un asistente RAG: la pregunta se busca primero en guías normativas
resumidas (el corpus), y solo esos fragmentos llegan a Llama 3.1, que
redacta la respuesta con el tono profesional de Seikoo y con citas. Si no
hay contexto suficiente, el asistente lo dice en lugar de inventar.

## Arquitectura

```
Pregunta ──▶ Recuperador TF-IDF ──▶ Top-k fragmentos (docs/*.pdf)
                                        │  con fuente y página
                                        ▼
              Prompt del sistema (tono Seikoo)
                        + contexto + pregunta
                                        ▼
              Llama 3.1 8B vía Groq ──▶ Respuesta con citas
                        │
                        └── sin GROQ_API_KEY ──▶ modo extractivo
                            (fragmentos + citas, sin inventar nada)
```

Ver el detalle en [ARCHITECTURE.md](ARCHITECTURE.md).

## Instalación

```bash
git clone <repo>
cd hackathon-1-asistente-seikoo
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # opcional: pon tu GROQ_API_KEY
```

La clave gratuita de Groq se consigue en https://console.groq.com/keys.
**Sin clave, el asistente funciona en modo extractivo** (muestra los
fragmentos normativos con sus citas).

## Uso

### CLI

```bash
python app/asistente.py "¿Cuánto peso puede levantar manualmente un trabajador?"
python app/asistente.py --sin-llama "¿Qué es un factor de riesgo psicosocial?"
python app/asistente.py --top-k 5 "¿Qué obligaciones tiene el patrón en la NOM-035?"
```

### Web (Streamlit)

```bash
streamlit run app/app_streamlit.py
```

Abre http://localhost:8501, escribe tu pregunta o usa un ejemplo.

### Regenerar los PDF del corpus

```bash
python scripts_generar_pdfs.py
```

## Estructura

```
hackathon-1-asistente-seikoo/
├── app/
│   ├── asistente.py        # CLI + orquestación (RAG → prompt → Llama)
│   ├── rag.py              # Carga de PDF, chunks y recuperación TF-IDF
│   └── app_streamlit.py    # Interfaz web
├── docs/                   # Corpus normativo (guías resumidas en PDF)
│   ├── NOM-035-STPS-2018-resumen.pdf
│   └── NOM-036-1-STPS-2018-resumen.pdf
├── demo/
│   ├── guion-demo.md       # Presentación de 5 minutos
│   └── ejemplo-sesion.md   # 3 preguntas y respuestas con fuentes
├── scripts_generar_pdfs.py # Genera los PDF del corpus con reportlab
├── requirements.txt
├── .env.example
├── README.md
└── ARCHITECTURE.md
```

## Decisiones técnicas

- **RAG con TF-IDF en Python puro** (sin embeddings externos): el corpus
  es pequeño y normativo; TF-IDF con expansión de sinónimos del dominio
  (peso ↔ masa, levantar ↔ levantamiento) recupera bien y no depende de
  ningún servicio externo ni de GPU.
- **Prompt engineering**: el prompt del sistema fija el rol (consultor
  EHS de Seikoo), el idioma, la obligación de citar y la prohibición de
  inventar cifras. Temperatura baja (0.2) para respuestas fieles.
- **Tono (Challenge 3)**: el tono Seikoo se aplica hoy vía prompt del
  sistema. El siguiente paso es afinarlo con LoRA sobre pares
  pregunta-respuesta reales de Seikoo (ver ARCHITECTURE.md).
- **Fallback extractivo**: sin API key, el asistente responde con los
  fragmentos recuperados y sus citas. Nunca responde sin fuente.
- **Fuentes con página**: cada chunk conserva `archivo, p. N`, así la
  respuesta es auditable, algo esencial en consultoría normativa.

## Trabajo futuro

1. Ampliar el corpus: NOM-030-STPS-2009, Ley Silla (bipedestación) y
   NOM-017-STPS-2008 (EPP), con sus guías resumidas.
2. Afinamiento LoRA del tono Seikoo con conversaciones reales anonimizadas.
3. Evaluación: conjunto de 20 preguntas con respuesta esperada y métrica
   de precisión de citas.
4. Despliegue del Streamlit en la nube para el equipo Seikoo.

## Aviso

Las guías de `docs/` son resúmenes con fines educativos. El texto
oficial es la norma publicada en el Diario Oficial de la Federación.
