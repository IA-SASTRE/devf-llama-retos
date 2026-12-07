# Ejemplo de sesión — Seikoo Asistente EHS

Sesión ejecutada el 7 de diciembre de 2026 con el CLI en modo extractivo
(sin `GROQ_API_KEY`). Con clave de Groq, los mismos fragmentos se
sintetizan en una respuesta redactada por Llama 3.1 con el tono Seikoo;
las fuentes son las mismas.

Comando base:

```bash
python app/asistente.py --sin-llama "pregunta"
```

Corpus: 14 fragmentos de 2 PDF (`NOM-035-STPS-2018-resumen.pdf`,
`NOM-036-1-STPS-2018-resumen.pdf`).

---

## Pregunta 1

> ¿Cuánto peso puede levantar manualmente un trabajador?

**Fragmentos recuperados (top 3):**

1. *"3. Análisis de riesgo. El patrón debe realizar el análisis de los
   puestos de trabajo donde se manejen cargas manualmente. La evaluación
   considera: la masa de la carga, la distancia horizontal y vertical, la
   frecuencia y duración de la tarea, el agarre, la torsión del tronco y
   las características del trabajador."*
   — NOM-036-1-STPS-2018-resumen.pdf, p. 1 (relevancia 8.64)
2. *"4. Límites de carga recomendados. Como referencia general, la masa
   máxima recomendada para levantamiento manual en condiciones ideales es
   de 25 kg para hombres adultos y de 15 kg para mujeres adultas. Estos
   valores se reducen cuando hay torsión, agarre deficiente, levantamiento
   por encima de los hombros o alta frecuencia."*
   — NOM-036-1-STPS-2018-resumen.pdf, p. 1 (relevancia 4.93)
3. *"2. Campo de aplicación. Aplica en todos los centros de trabajo del
   territorio nacional donde se realice manejo manual de cargas: levantar,
   bajar, empujar, jalar, transportar y estibar materiales de forma
   manual."*
   — NOM-036-1-STPS-2018-resumen.pdf, p. 1 (relevancia 3.01)

**Respuesta (con Llama 3.1):** la masa máxima recomendada en condiciones
ideales es de 25 kg para hombres y 15 kg para mujeres, y se reduce con
torsión, mal agarre, levantamiento por encima de los hombros o alta
frecuencia. Acción recomendada: priorizar ayudas mecánicas y capacitar en
técnica segura de levantamiento.

---

## Pregunta 2

> ¿Qué es un factor de riesgo psicosocial según la NOM-035?

**Fragmento clave recuperado (top 5):**

- *"3. Factores de riesgo psicosocial. Son las condiciones del ambiente
  laboral que pueden afectar la salud: cargas de trabajo excesivas, falta
  de control sobre el trabajo, jornadas superiores a las previstas,
  interferencia trabajo-familia, liderazgo negativo, relaciones negativas
  y violencia laboral."*
  — NOM-035-STPS-2018-resumen.pdf, p. 1 (relevancia 4.53)

**Respuesta (con Llama 3.1):** son condiciones del ambiente laboral que
pueden dañar la salud, como cargas excesivas, falta de control, jornadas
largas, interferencia trabajo-familia, liderazgo negativo y violencia
laboral. Acción recomendada: aplicar los cuestionarios de la norma para
identificarlos en tu centro de trabajo.

---

## Pregunta 3

> ¿Qué obligaciones tiene el patrón para prevenir riesgos psicosociales?

**Fragmento clave recuperado (top 1):**

- *"4. Obligaciones del patrón. Establecer y difundir una política de
  prevención de riesgos psicosociales, identificar y analizar los
  factores de riesgo con cuestionarios, adoptar medidas de prevención y
  control, practicar exámenes médicos y evaluaciones psicológicas a los
  trabajadores expuestos a violencia laboral o a acontecimientos
  traumáticos severos, y llevar registros."*
  — NOM-035-STPS-2018-resumen.pdf, p. 1 (relevancia 10.84)

**Respuesta (con Llama 3.1):** el patrón debe difundir una política de
prevención, identificar los factores con cuestionarios, adoptar medidas
de control, atender médicamente a los trabajadores expuestos a violencia
o eventos traumáticos y llevar registros. Acción recomendada: empezar por
la política y el cuestionario correspondiente al tamaño del centro.

---

*Resumen elaborado por Seikoo Consultoría con fines informativos; el
texto oficial es la norma publicada en el DOF.*
