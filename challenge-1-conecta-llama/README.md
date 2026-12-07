# Challenge 1 — Conecta con Llama 3.1 🤖

**Curso:** IA Aplicada con Modelos Abiertos — DEV.F (Módulo 1)
**Alumno:** Eduardo Sastre Flores — Consultor EHS, Seikoo Consultoría (México)

## ¿Qué hace?

Establece y gestiona una conexión de API para interactuar con **Llama 3.1**:

- **Groq (nube, recomendado):** modelo `llama-3.1-8b-instant`, rápido y gratuito con límites generosos.
- **Ollama (local, alternativo):** modelo `llama3.1` corriendo en tu propia computadora, sin API key ni internet.
- Conversación con **historial** y un *system prompt* especializado en seguridad y salud en el trabajo en México (NOM-030, NOM-036-1, Ley Silla, etc.).
- **Manejo de errores y timeouts**: clave faltante, red, modelo no disponible y reintentos automáticos.

Archivos:

| Archivo | Descripción |
|---|---|
| `challenge-1-llama-api.ipynb` | Notebook con la explicación, la conexión, la conversación de ejemplo (3 preguntas EHS) y la alternativa Ollama |
| `llama_client.py` | Cliente reutilizable (`LlamaClient`, `chat()`, `chat_stream()`, `chat_with_retry()`) |
| `main.py` | Demo por CLI |
| `requirements.txt` | Dependencias (`groq`, `python-dotenv`) |
| `.env.example` | Plantilla de variables de entorno (cópiala como `.env`) |
| `ejemplo-salida.md` | Salida de ejemplo (ilustrativa) |

## Cómo conseguir la API key de Groq

1. Crea una cuenta gratuita en https://console.groq.com/
2. Entra a **API Keys** → https://console.groq.com/keys → **Create API Key**
3. Copia la clave (empieza por `gsk_...`). Es gratis y no necesitas tarjeta.
4. **Nunca** la pegues en el código ni la subas a GitHub: va en el archivo `.env` (que está en `.gitignore`).

## Cómo correrlo en local

```bash
# 1. Instala dependencias
pip install -r requirements.txt

# 2. Configura tu clave
cp .env.example .env
# Edita .env y pon tu clave: GROQ_API_KEY=gsk_...

# 3. Corre la demo (pregunta por defecto: NOM-036-1)
python main.py

# Tu propia pregunta:
python main.py "¿Qué obligaciones trae la Ley Silla para los empleadores?"

# En streaming:
python main.py --stream "¿Qué es la NOM-030-STPS-2009?"

# Con Ollama local (sin API key):
ollama pull llama3.1   # una sola vez
ollama serve           # en otra terminal
python main.py --backend ollama "¿Qué es la NOM-036-1-STPS-2018?"
```

## Cómo correrlo en Google Colab

1. Sube a Colab `challenge-1-llama-api.ipynb` y `llama_client.py` (o clona el repo).
2. Ejecuta la celda de instalación (`!pip install -q groq python-dotenv`).
3. Agrega tu clave como secreto: panel izquierdo 🔑 → **Add secret** → nombre `GROQ_API_KEY` → pega tu clave.
4. Ejecuta las celdas en orden. El notebook ya incluye el código para leer el secreto de Colab.

## Ejemplo de salida esperada

```
Backend: groq | Modelo: llama-3.1-8b-instant
Pregunta: ¿Cuáles son los principales factores de riesgo ergonómico
que identifica la NOM-036-1-STPS-2018 y cómo se evalúan?

La NOM-036-1-STPS-2018 identifica factores de riesgo ergonómico como
la carga manual, las posturas forzadas, los movimientos repetitivos y
las vibraciones... [respuesta completa del modelo]
```

Ver la salida completa de ejemplo en [`ejemplo-salida.md`](ejemplo-salida.md) (marcada como ilustrativa: se generó sin llamada real a la API porque en esta máquina no hay API key ni Ollama instalado).

## Seguridad

- La API key **nunca** se hardcodea: se lee de `GROQ_API_KEY` (variable de entorno / `.env` / secreto de Colab).
- `.env` está en `.gitignore` y no se sube a GitHub.
- Si la clave falta, el cliente avisa con un error claro en lugar de fallar de forma extraña.
