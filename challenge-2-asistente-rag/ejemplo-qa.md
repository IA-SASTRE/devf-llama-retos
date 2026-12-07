# Ejemplo de preguntas y respuestas — Challenge 2 (Asistente RAG)

> **Nota:** estas respuestas se redactaron a partir de los fragmentos **realmente recuperados**
> por el sistema contra `docs/guia-nom-036-1-seikoo.pdf` (backend TF-IDF, top-3).
> No había `GROQ_API_KEY` disponible en este entorno, así que la **generación con Llama
> está marcada como ejemplo**: con la clave configurada, la misma respuesta la produce
> `rag.answer()` siguiendo el prompt de sistema de `rag_assistant.py`.
> Para reproducir la recuperación: `python main.py --pregunta "..." --solo-recuperacion`.

---

## Pregunta 1
**¿Cuál es el límite recomendado para el levantamiento manual de cargas?**

**Fragmentos recuperados (top-3):**
- [1] pág. 1, similitud 0.347 — "Manejo manual de cargas: levantar, bajar, empujar, jalar o transportar cargas. El límite recomendado para levantamiento ocasional es de 25 kg en hombres y 15 kg en mujeres; para levantamiento frecuente, 15 kg y 10 kg respectivamente."
- [2] pág. 1, similitud 0.232 — fragmento del método de evaluación (identificación de puestos con manejo manual de cargas).
- [3] pág. 1, similitud 0.196 — introducción y objetivo de la norma.

**Respuesta (ejemplo, basada en los fragmentos):**
El límite recomendado para el levantamiento ocasional es de **25 kg en hombres y 15 kg en mujeres**; para el levantamiento frecuente, **15 kg y 10 kg respectivamente** (Guía NOM-036-1, pág. 1). Estos límites aplican al manejo manual de cargas: levantar, bajar, empujar, jalar o transportar cargas.

---

## Pregunta 2
**¿Qué métodos se usan para evaluar las posturas forzadas?**

**Fragmentos recuperados (top-3):**
- [1] pág. 1, similitud 0.302 — "Segundo, el análisis: se aplican herramientas de evaluación según el factor. Para posturas se usa el método REBA o RULA; para movimientos repetitivos, el método OCRA o la lista de verificación de la norma; para manejo manual de cargas, la ecuación de NIOSH o las tablas de la norma."
- [2] pág. 2, similitud 0.149 — medidas administrativas y de capacitación.
- [3] pág. 1, similitud 0.134 — niveles de riesgo y priorización de puestos.

**Respuesta (ejemplo, basada en los fragmentos):**
Para evaluar las posturas forzadas se usan los métodos **REBA o RULA** (Guía NOM-036-1, pág. 1). La evaluación se hace puesto por puesto en tres etapas —identificación, análisis y priorización— y cada método asigna un nivel de riesgo: aceptable, moderado, alto o muy alto. Los puestos con riesgo alto o muy alto se atienden primero.

---

## Pregunta 3
**¿Qué medidas de control de ingeniería propone la guía para reducir el riesgo ergonómico?**

**Fragmentos recuperados (top-3):**
- [1] pág. 1, similitud 0.450 — "Las medidas se aplican en orden de jerarquía. Las medidas de ingeniería eliminan o reducen el riesgo en la fuente: rediseño del puesto, ajuste de alturas de trabajo, ayudas mecánicas para el manejo de cargas y herramientas ergonómicas."
- [2] pág. 1, similitud 0.393 — introducción y objetivo de la norma.
- [3] pág. 1, similitud 0.376 — programa de ergonomía del patrón.

**Respuesta (ejemplo, basada en los fragmentos):**
Las medidas de ingeniería eliminan o reducen el riesgo en la fuente y son las primeras en la jerarquía de controles (Guía NOM-036-1, pág. 1). La guía propone: **rediseño del puesto, ajuste de alturas de trabajo, ayudas mecánicas para el manejo de cargas y herramientas ergonómicas**. Después siguen las medidas administrativas (rotación de puestos, pausas activas de 10 minutos cada 2 horas) y la capacitación.
