# Ejemplo de salida — Challenge 1

> ⚠️ **SALIDA ILUSTRATIVA — NO EJECUTADA.** En esta máquina no hay API key de Groq (`GROQ_API_KEY`) ni Ollama instalado, por lo que **no se hizo ninguna llamada real al modelo**. El texto de abajo muestra el formato y el tipo de respuesta que se espera al correr el notebook o `main.py` con una clave válida. Para obtener la salida real, sigue el README.md (conseguir la API key en https://console.groq.com/keys y correr `python main.py`).

---

## Comando

```bash
python main.py
```

## Salida esperada (formato)

```text
Backend: groq | Modelo: llama-3.1-8b-instant
Pregunta: ¿Cuáles son los principales factores de riesgo ergonómico que identifica la NOM-036-1-STPS-2018 y cómo se evalúan?

La NOM-036-1-STPS-2018 identifica como factores de riesgo ergonómico
principales: la carga manual de materiales, las posturas forzadas,
los movimientos repetitivos y la exposición a vibraciones.

Para evaluarlos, la norma establece métodos como:
- La guía de referencia para el análisis de la carga manual (levantamiento,
  transporte, empuje y arrastre).
- La evaluación de posturas forzadas y movimientos repetitivos mediante
  listas de verificación y métodos observacionales.
- La identificación de trabajadores expuestos y la determinación del nivel
  de riesgo para definir medidas de control (administrativas, de ingeniería
  y equipo de protección personal).

Además, el patrón debe realizar un análisis de los puestos de trabajo,
documentar los resultados y dar seguimiento a las medidas adoptadas.
```

## Las 3 preguntas EHS del notebook (ejemplo)

1. **NOM-036-1-STPS-2018** — factores de riesgo ergonómico y su evaluación.
2. **NOM-030-STPS-2009** — contenido del programa de seguridad y salud en el trabajo.
3. **Ley Silla (bipedestación)** — obligaciones de los empleadores y entrada en vigor en 90 días.

## Verificación real realizada en esta máquina (sin API key)

```text
$ python main.py
Error de configuración: Falta GROQ_API_KEY. Consigue una en
https://console.groq.com/keys y ponla en tu archivo .env (ve .env.example)
o exporta la variable de entorno.
```

El manejo de errores funciona como se diseñó: sin clave, el programa avisa claramente en lugar de fallar.
