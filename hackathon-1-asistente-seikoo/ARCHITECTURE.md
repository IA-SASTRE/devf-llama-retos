# Arquitectura — Seikoo Asistente EHS

## Componentes

| Componente | Archivo | Responsabilidad |
|---|---|---|
| Corpus | `docs/*.pdf` | Guías resumidas NOM-035 y NOM-036-1 |
| Generador de PDF | `scripts_generar_pdfs.py` | Crea los PDF con reportlab |
| Carga y chunks | `app/rag.py` (`cargar_documentos`) | Extrae texto con pypdf, une líneas cortadas y divide en párrafos (~600 caracteres) |
| Recuperación | `app/rag.py` (`Recuperador`) | TF-IDF en Python puro + expansión de sinónimos del dominio EHS |
| Orquestación | `app/asistente.py` | Recupera → arma prompt → llama a Llama 3.1 (Groq) o al fallback extractivo |
| Tono | `app/asistente.py` (`SYSTEM_PROMPT`) | Instrucciones de rol y tono Seikoo (Challenge 3, vía prompt) |
| CLI | `app/asistente.py` (`main`) | Pregunta por argumento, `--top-k`, `--sin-llama` |
| Web | `app/app_streamlit.py` | Interfaz Streamlit con ejemplos y control de top-k |

## Flujo de una pregunta

1. **Carga del corpus** (una vez, al arrancar): se leen los PDF de
   `docs/`, se extrae el texto y se divide en 14 fragmentos con su fuente
   (`archivo, p. N`).
2. **Recuperación**: la pregunta se tokeniza (sin stopwords, sin acentos)
   y se expande con sinónimos del dominio (peso ↔ masa, levantar ↔
   levantamiento). Cada fragmento se puntúa por TF-IDF y se devuelven los
   `k` mejores (por defecto 3).
3. **Prompt**: se arma el contexto con los fragmentos y sus citas, y se
   envía a Llama 3.1 junto con el prompt del sistema (rol, reglas de
   citación, prohibición de inventar, tono Seikoo).
4. **Generación**: Llama 3.1 8B (`llama-3.1-8b-instant`) vía Groq,
   temperatura 0.2, máximo 700 tokens.
5. **Fallback**: sin `GROQ_API_KEY` o con `--sin-llama`, se responde en
   modo extractivo: los fragmentos recuperados con su fuente y relevancia.
   El asistente nunca responde sin citar.

## Por qué TF-IDF y no embeddings

- El corpus es pequeño (2 guías, 14 fragmentos) y el vocabulario es
  normativo y preciso: la coincidencia léxica con sinónimos de dominio
  funciona y es explicable ("¿por qué salió este fragmento?").
- Cero dependencias externas, cero costo y cero latencia de red en la
  recuperación; funciona offline salvo la llamada a Groq.
- Cuando el corpus crezca (NOM-030, Ley Silla, NOM-017...), el siguiente
  paso es un índice vectorial con embeddings; la interfaz `Recuperador`
  se puede sustituir sin tocar el resto.

## LoRA y el tono (Challenge 3)

El tono Seikoo hoy se aplica con el prompt del sistema. El plan de
afinamiento LoRA es:

1. Construir un dataset de ~100 pares pregunta-respuesta con el tono
   Seikoo (profesional, claro, práctico, con cita y acción concreta).
2. Afinar Llama 3.1 8B con LoRA (r=16) solo en las capas de atención.
3. Comparar respuestas del modelo base + prompt vs. modelo LoRA con un
   juez humano (el equipo Seikoo) y medir la fidelidad de las citas.

## Seguridad

- La clave de Groq vive en `.env`, nunca en el repo (ver `.gitignore`).
- El asistente no ejecuta código ni accede a datos del usuario: solo lee
  los PDF locales.
- Las respuestas advierten que son informativas y remiten al texto
  oficial de la norma.
