# Challenge 3 — Ajuste de tono con LoRA

**Curso:** DEV.F · IA Aplicada con Modelos Abiertos (Módulo 1)
**Alumno:** Eduardo Sastre Flores — Seikoo Grupo de Consultorías (México)
**Objetivo:** ajustar el tono de un modelo de lenguaje con LoRA para que responda
como consultor EHS de Seikoo: respuesta directa, fundamento normativo y
recomendación práctica, en español claro y profesional.

## ¿Qué es LoRA?

LoRA (*Low-Rank Adaptation*) es una técnica de ajuste fino eficiente: en lugar
de reentrenar todos los parámetros del modelo base, **congela el modelo y
entrena solo dos matrices pequeñas de bajo rango** (`A` y `B`) que se insertan
en las capas de atención. El cambio de pesos es `ΔW = B·A`, con rango `r`
mucho menor que la dimensión original.

Ventajas frente al fine-tuning completo:

- Se entrenan **menos del 1 % de los parámetros** (en este reto, ~0.4 M de ~500 M).
- El modelo base no se modifica: el adaptador se guarda aparte y se puede
  activar o desactivar.
- Cabe en CPU y en poca memoria, ideal para practicar el ajuste de tono.

## Configuración elegida

| Parámetro | Valor | Por qué |
|---|---|---|
| Modelo base | `Qwen/Qwen2-0.5B` | Pequeño (0.5 B), con módulos `q_proj`/`v_proj`; entrenable en CPU |
| `r` | 8 | Rango bajo: suficiente para aprender un tono y un formato, sin sobreajustar un dataset de 43 pares |
| `lora_alpha` | 16 | Escala del adaptador (`alpha/r = 2`): el ajuste influye sin dominar al modelo base |
| `target_modules` | `q_proj`, `v_proj` | Las proyecciones de consulta y valor de la atención: donde el modelo decide *qué* atender y *qué* transmitir |
| `lora_dropout` | 0.05 | Regularización ligera contra el sobreajuste en un dataset pequeño |
| `task_type` | `CAUSAL_LM` | Modelado causal de lenguaje (generación de texto) |
| Épocas / batch / LR | 1 / 2 / 2e-4 | Entrenamiento corto en CPU, con LR típica para LoRA |

## Dataset

`data/dataset-seikoo.jsonl` — **43 pares** `{"instruction", "input", "output"}`
en español, escritos con casos reales de consultoría EHS:

- **NOM-035-STPS-2018** (10): factores de riesgo psicosocial, cuestionarios, política de prevención.
- **NOM-036-1-STPS-2018** (10): REBA, RULA, OCRA, ecuación NIOSH, manejo manual de cargas.
- **NOM-030-STPS-2009** (7): servicios preventivos, diagnóstico, comisión de seguridad e higiene.
- **Ergonomía** (7): posturas forzadas, pausas activas, puestos de oficina.
- **Ley Silla** (6): descansos de 2.5 h / 10 min, sillas ergonómicas, Reglamento Interior.
- **Servicios de Seikoo** (3): estudios ergonómicos, NOM-035, auditorías.

Cada respuesta sigue la misma estructura: **respuesta directa + fundamento +
recomendación**. El formato de entrenamiento es:

```
### Instrucción:
<instrucción>

### Pregunta:
<pregunta del cliente>

### Respuesta:
<respuesta del consultor>
```

35 pares se usan para entrenar y 8 para evaluar la pérdida antes y después.

## Cómo correrlo

```bash
# 1. Crear el entorno e instalar dependencias (torch CPU)
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Entrenar (descarga Qwen2-0.5B de Hugging Face la primera vez)
python train_lora.py

# 3. Ver resultados
#    - resultados/loss.png       (gráfica de loss)
#    - resultados/metricas.json  (loss inicial, loss final y configuración)
#    - resultados/lora-seikoo/   (adaptador LoRA entrenado)
```

También está el notebook `challenge-3-lora.ipynb`, con los mismos pasos
explicados celda por celda.

## Resultados

Corrida real ejecutada en esta máquina (CPU, ~8 min, 18 pasos, 1 época):

- **Loss de evaluación antes:** 2.8907 (modelo base Qwen2-0.5B)
- **Loss de evaluación después:** 2.7077 (modelo base + adaptador LoRA)
- **Mejora:** −0.1830 (−6.33 %) sobre el mismo set de 8 ejemplos
- **Loss de entrenamiento:** de 2.65 a 2.67 (media 2.683)
- **Parámetros entrenables:** 540,672 de 494,573,440 (0.1093 %)

Los valores están en `resultados/metricas.json` y en la gráfica
`resultados/loss.png`. El entrenamiento compara la pérdida (cross-entropy)
del modelo base y del modelo con LoRA **sobre el mismo set de 8 ejemplos de
evaluación**, por lo que la mejora refleja el ajuste al tono y al formato de
Seikoo, no un cambio de datos.

Ejemplo cualitativo (pregunta sobre la política de prevención de la NOM-035):
el modelo base responde con un párrafo genérico, mientras que tras LoRA
empieza a estructurar la respuesta mencionando a Seikoo y a enumerar los
elementos de la política. Ambas generaciones están guardadas en
`resultados/metricas.json` (`ejemplo_antes` / `ejemplo_despues`).

> Nota: el modelo base quedó descargado en `model-base/` (copia local de
> Qwen/Qwen2-0.5B) y la corrida se hizo con `HF_HUB_OFFLINE=1` para no
> depender del token de Hugging Face. Para correrlo con descarga directa
> desde Hugging Face basta usar el identificador `Qwen/Qwen2-0.5B`:
> `python train_lora.py --model Qwen/Qwen2-0.5B`.

> Nota: con un dataset pequeño y 1 época, la mejora de loss es modesta y el
> modelo no se convierte en un experto en EHS; el objetivo del reto es
> demostrar el flujo completo de LoRA (configuración, dataset propio,
> entrenamiento y comparación de loss), no sustituir al consultor.

## Estructura del proyecto

```
challenge-3-lora/
├── data/
│   └── dataset-seikoo.jsonl      # 43 pares instrucción/pregunta/respuesta
├── resultados/
│   ├── loss.png                  # gráfica de loss
│   ├── metricas.json             # métricas reales de la corrida
│   └── lora-seikoo/              # adaptador LoRA entrenado
├── train_lora.py                 # script de entrenamiento
├── challenge-3-lora.ipynb        # notebook del reto
├── requirements.txt
└── README.md
```
