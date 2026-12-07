"""
Challenge 3 — Ajuste de tono con LoRA (DEV.F: IA Aplicada con Modelos Abiertos)
================================================================================
Entrena un adaptador LoRA sobre Qwen2-0.5B con un dataset propio de Seikoo
(consultoría EHS: NOM-035, NOM-036-1, NOM-030, Ley Silla y ergonomía) para
enseñarle al modelo el tono profesional y claro del consultor, con la
estructura: respuesta directa + fundamento + recomendación.

El script:
  1. Carga el dataset y lo divide en entrenamiento (35) y evaluación (8).
  2. Carga el modelo base y calcula la pérdida (loss) ANTES del entrenamiento.
  3. Aplica LoRA (peft) con la configuración del challenge y entrena 1 época.
  4. Calcula la pérdida DESPUÉS del entrenamiento sobre el mismo set de
     evaluación, genera la gráfica de loss y guarda las métricas reales.

Uso:
    python train_lora.py [--model Qwen/Qwen2-0.5B] [--epochs 1] [--output-dir resultados]
"""

import argparse
import json
import os
import random
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import torch
from peft import LoraConfig, get_peft_model
from torch.utils.data import Dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    DataCollatorForLanguageModeling,
    Trainer,
    TrainingArguments,
)

# ---------------------------------------------------------------------------
# Configuración del challenge
# ---------------------------------------------------------------------------
MODEL_NAME = "Qwen/Qwen2-0.5B"
LORA_R = 8
LORA_ALPHA = 16
LORA_TARGET_MODULES = ["q_proj", "v_proj"]
LORA_DROPOUT = 0.05
LEARNING_RATE = 2e-4
EPOCHS = 1
BATCH_SIZE = 2
MAX_LEN = 256
EVAL_SIZE = 8
SEED = 42

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "data", "dataset-seikoo.jsonl")
RESULTS_DIR = os.path.join(BASE_DIR, "resultados")


def format_example(row):
    """Formato de entrenamiento: instrucción + pregunta + respuesta."""
    return (
        "### Instrucción:\n"
        f"{row['instruction']}\n\n"
        "### Pregunta:\n"
        f"{row['input']}\n\n"
        "### Respuesta:\n"
        f"{row['output']}"
    )


class TextDataset(Dataset):
    def __init__(self, texts, tokenizer):
        self.examples = [
            tokenizer(
                t,
                truncation=True,
                max_length=MAX_LEN,
                return_tensors="pt",
            )
            for t in texts
        ]

    def __len__(self):
        return len(self.examples)

    def __getitem__(self, idx):
        item = self.examples[idx]
        return {
            "input_ids": item["input_ids"][0],
            "attention_mask": item["attention_mask"][0],
        }


@torch.no_grad()
def eval_loss(model, tokenizer, texts, device):
    """Pérdida media (cross-entropy) del modelo sobre una lista de textos."""
    model.eval()
    losses = []
    for text in texts:
        ids = tokenizer(
            text, truncation=True, max_length=MAX_LEN, return_tensors="pt"
        ).to(device)
        out = model(**ids, labels=ids["input_ids"])
        losses.append(out.loss.item())
    model.train()
    return sum(losses) / len(losses)


@torch.no_grad()
def generate_sample(model, tokenizer, prompt, device, max_new_tokens=90):
    """Generación greedy corta para comparar el tono antes y después."""
    model.eval()
    ids = tokenizer(prompt, return_tensors="pt").to(device)
    out = model.generate(
        **ids,
        max_new_tokens=max_new_tokens,
        do_sample=False,
        pad_token_id=tokenizer.eos_token_id,
    )
    model.train()
    return tokenizer.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True)


def main():
    parser = argparse.ArgumentParser(description="Challenge 3: LoRA Seikoo")
    parser.add_argument("--model", default=MODEL_NAME)
    parser.add_argument("--epochs", type=float, default=EPOCHS)
    parser.add_argument("--output-dir", default=RESULTS_DIR)
    args = parser.parse_args()

    torch.manual_seed(SEED)
    random.seed(SEED)
    torch.set_num_threads(4)
    device = torch.device("cpu")
    os.makedirs(args.output_dir, exist_ok=True)

    # 1. Dataset ------------------------------------------------------------
    with open(DATASET_PATH, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    random.Random(SEED).shuffle(rows)
    eval_rows = rows[:EVAL_SIZE]
    train_rows = rows[EVAL_SIZE:]
    train_texts = [format_example(r) for r in train_rows]
    eval_texts = [format_example(r) for r in eval_rows]
    print(f"Dataset: {len(rows)} pares | entrenamiento: {len(train_rows)} | evaluación: {len(eval_rows)}")

    # 2. Modelo base --------------------------------------------------------
    print(f"Cargando modelo base: {args.model} ...")
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        args.model, torch_dtype=torch.float32
    ).to(device)

    sample_prompt = (
        "### Instrucción:\n"
        "Responde como consultor EHS de Seikoo a una pregunta sobre la NOM-035-STPS-2018.\n\n"
        "### Pregunta:\n"
        "¿Qué debe contener la política de prevención de riesgos psicosociales?\n\n"
        "### Respuesta:\n"
    )

    # 3. Pérdida y ejemplo ANTES del entrenamiento --------------------------
    t0 = time.time()
    loss_antes = eval_loss(model, tokenizer, eval_texts, device)
    ejemplo_antes = generate_sample(model, tokenizer, sample_prompt, device)
    print(f"[ANTES] loss evaluación = {loss_antes:.4f}")

    # 4. LoRA ----------------------------------------------------------------
    lora_config = LoraConfig(
        r=LORA_R,
        lora_alpha=LORA_ALPHA,
        target_modules=LORA_TARGET_MODULES,
        lora_dropout=LORA_DROPOUT,
        bias="none",
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    train_dataset = TextDataset(train_texts, tokenizer)
    collator = DataCollatorForLanguageModeling(tokenizer, mlm=False)
    training_args = TrainingArguments(
        output_dir=os.path.join(args.output_dir, "checkpoints"),
        per_device_train_batch_size=BATCH_SIZE,
        num_train_epochs=args.epochs,
        learning_rate=LEARNING_RATE,
        logging_steps=2,
        save_strategy="no",
        report_to=[],
        seed=SEED,
        optim="adamw_torch",
        bf16=False,
        fp16=False,
        dataloader_num_workers=0,
    )
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        data_collator=collator,
    )
    trainer.train()
    train_time = time.time() - t0

    # 5. Pérdida y ejemplo DESPUÉS del entrenamiento -------------------------
    loss_despues = eval_loss(model, tokenizer, eval_texts, device)
    ejemplo_despues = generate_sample(model, tokenizer, sample_prompt, device)
    print(f"[DESPUÉS] loss evaluación = {loss_despues:.4f}")
    print(f"Mejora de loss: {loss_antes - loss_despues:.4f} "
          f"({100 * (loss_antes - loss_despues) / loss_antes:.1f}%)")

    # 6. Gráfica de loss ------------------------------------------------------
    history = trainer.state.log_history
    steps = [h["step"] for h in history if "loss" in h]
    losses = [h["loss"] for h in history if "loss" in h]
    plt.figure(figsize=(8, 5))
    plt.plot(steps, losses, marker="o", label="Loss de entrenamiento")
    plt.axhline(loss_antes, color="red", linestyle="--", label=f"Loss eval antes: {loss_antes:.4f}")
    plt.axhline(loss_despues, color="green", linestyle="--", label=f"Loss eval después: {loss_despues:.4f}")
    plt.xlabel("Paso de entrenamiento")
    plt.ylabel("Loss (cross-entropy)")
    plt.title("Challenge 3 — LoRA Seikoo: loss antes y después del ajuste de tono")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    loss_plot = os.path.join(args.output_dir, "loss.png")
    plt.savefig(loss_plot, dpi=150)
    print(f"Gráfica guardada en {loss_plot}")

    # 7. Métricas reales ------------------------------------------------------
    metricas = {
        "modelo_base": args.model,
        "dataset": "data/dataset-seikoo.jsonl",
        "n_pares_total": len(rows),
        "n_entrenamiento": len(train_rows),
        "n_evaluacion": len(eval_rows),
        "epocas": args.epochs,
        "batch_size": BATCH_SIZE,
        "learning_rate": LEARNING_RATE,
        "max_len": MAX_LEN,
        "lora_config": {
            "r": LORA_R,
            "lora_alpha": LORA_ALPHA,
            "target_modules": LORA_TARGET_MODULES,
            "lora_dropout": LORA_DROPOUT,
            "task_type": "CAUSAL_LM",
        },
        "loss_inicial_evaluacion": round(loss_antes, 4),
        "loss_final_evaluacion": round(loss_despues, 4),
        "mejora_loss": round(loss_antes - loss_despues, 4),
        "mejora_porcentual": round(100 * (loss_antes - loss_despues) / loss_antes, 2),
        "historial_loss_entrenamiento": [
            {"paso": s, "loss": round(l, 4)} for s, l in zip(steps, losses)
        ],
        "tiempo_total_segundos": round(train_time, 1),
        "ejemplo_antes": ejemplo_antes.strip(),
        "ejemplo_despues": ejemplo_despues.strip(),
    }
    metricas_path = os.path.join(args.output_dir, "metricas.json")
    with open(metricas_path, "w", encoding="utf-8") as f:
        json.dump(metricas, f, ensure_ascii=False, indent=2)
    print(f"Métricas guardadas en {metricas_path}")

    # Guardar el adaptador LoRA entrenado
    model.save_pretrained(os.path.join(args.output_dir, "lora-seikoo"))
    print("Adaptador LoRA guardado en resultados/lora-seikoo")


if __name__ == "__main__":
    main()
