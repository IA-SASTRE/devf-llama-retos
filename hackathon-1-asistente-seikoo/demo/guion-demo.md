# Guion de demo — Seikoo Asistente EHS (5 minutos)

## 0:00–0:45 — El problema

> "En una auditoría, un cliente pregunta: *¿cuánto peso puede levantar
> un trabajador?* La respuesta está en la NOM-036-1, pero buscarla a mano
> toma minutos. Y si le preguntas a un chatbot genérico, puede inventar
> la cifra. En seguridad laboral, una cifra inventada es un riesgo real."

Mostrar el problema: una pregunta típica de un empleador y el riesgo de
responder sin fuente.

## 0:45–1:45 — La solución (demo en vivo)

Abrir la app Streamlit y preguntar:

1. *"¿Cuánto peso puede levantar manualmente un trabajador?"*
2. *"¿Qué es un factor de riesgo psicosocial según la NOM-035?"*

Mostrar que la respuesta llega con citas (archivo y página) y con una
acción concreta al final. Repetir la segunda pregunta en la CLI para
mostrar que el mismo motor funciona en terminal.

## 1:45–3:00 — Decisiones técnicas

- **RAG antes que generación**: la pregunta se busca primero en las
  guías normativas; Llama solo redacta con ese contexto. Si no hay
  contexto, el asistente lo dice en vez de inventar.
- **Prompting**: el prompt del sistema fija el rol (consultor EHS de
  Seikoo), la obligación de citar y la temperatura baja (0.2) para
  respuestas fieles al documento.
- **Recuperación TF-IDF en Python puro**: corpus pequeño y vocabulario
  normativo; con expansión de sinónimos de dominio (peso ↔ masa,
  levantar ↔ levantamiento) recupera bien sin servicios externos.
- **Tono (Challenge 3)**: hoy se aplica con el prompt del sistema; el
  siguiente paso es afinarlo con LoRA sobre conversaciones reales de
  Seikoo.

## 3:00–4:00 — Lo que no salió a la primera

- La primera versión partía los PDF línea por línea: los fragmentos eran
  frases incompletas ("trabajador.") y la respuesta no tenía sentido.
  Solución: unir las líneas cortadas del PDF antes de dividir en
  párrafos.
- La pregunta "¿cuánto peso...?" no encontraba el fragmento de "25 kg"
  porque la norma habla de "masa", no de "peso". Solución: sinónimos de
  dominio en la consulta.

## 4:00–5:00 — Cierre y trabajo futuro

> "El asistente ya responde con fuente y tono Seikoo. Siguiente paso:
> ampliar el corpus a NOM-030, Ley Silla y NOM-017, afinar el tono con
> LoRA y desplegarlo para el equipo."

Preguntas del jurado.
