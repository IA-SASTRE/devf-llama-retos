"""Cliente reutilizable para conversar con Llama 3.1.

Challenge 1 - IA Aplicada con Modelos Abiertos (DEV.F)
Autor: Eduardo Sastre Flores (Seikoo Consultoria, Mexico)

Dos backends:
  1. Groq (nube, recomendado): modelo llama-3.1-8b-instant.
     La API key se lee de la variable de entorno GROQ_API_KEY
     (nunca hardcodeada; ve .env.example).
  2. Ollama (local, alternativo): modelo llama3.1 corriendo en
     http://localhost:11434 (sin API key).

Uso:
    from llama_client import LlamaClient

    client = LlamaClient()                      # Groq si hay GROQ_API_KEY
    client = LlamaClient(backend="ollama")      # Ollama local
    print(client.chat("¿Qué es la NOM-036-1-STPS-2018?"))
"""

from __future__ import annotations

import os
import time

DEFAULT_MODEL_GROQ = "llama-3.1-8b-instant"
DEFAULT_MODEL_OLLAMA = "llama3.1"
DEFAULT_SYSTEM_PROMPT = (
    "Eres un asistente experto en seguridad y salud en el trabajo en México, "
    "con conocimiento de las NOM de la STPS (NOM-030, NOM-036-1, Ley Silla, "
    "NOM-001, NOM-017, entre otras). Responde en español, de forma clara y "
    "práctica, y cuando aplique cita la norma correspondiente."
)


class LlamaClientError(Exception):
    """Error al comunicarse con el modelo (red, clave, timeout, etc.)."""


class LlamaClient:
    """Cliente sencillo para Llama 3.1 con backend Groq u Ollama."""

    def __init__(
        self,
        backend: str = "groq",
        model: str | None = None,
        api_key: str | None = None,
        system_prompt: str = DEFAULT_SYSTEM_PROMPT,
        timeout: int = 60,
    ) -> None:
        backend = backend.lower()
        if backend not in ("groq", "ollama"):
            raise ValueError("backend debe ser 'groq' u 'ollama'")
        self.backend = backend
        self.system_prompt = system_prompt
        self.timeout = timeout

        if backend == "groq":
            self.model = model or DEFAULT_MODEL_GROQ
            self.api_key = api_key or os.getenv("GROQ_API_KEY")
            if not self.api_key:
                raise LlamaClientError(
                    "Falta GROQ_API_KEY. Consigue una en "
                    "https://console.groq.com/keys y ponla en tu archivo .env "
                    "(ve .env.example) o exporta la variable de entorno."
                )
            try:
                from groq import Groq
            except ImportError as exc:  # pragma: no cover
                raise LlamaClientError(
                    "Falta la librería 'groq'. Instálala con: "
                    "pip install -r requirements.txt"
                ) from exc
            self._client = Groq(api_key=self.api_key, timeout=timeout)
        else:
            self.model = model or DEFAULT_MODEL_OLLAMA
            self.base_url = os.getenv("OLLAMA_HOST", "http://localhost:11434")
            self._client = None

    # ------------------------------------------------------------------
    def _messages(self, prompt: str, history: list | None = None) -> list:
        messages = [{"role": "system", "content": self.system_prompt}]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": prompt})
        return messages

    def chat(
        self,
        prompt: str,
        history: list | None = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> str:
        """Una respuesta completa del modelo (texto)."""
        if not prompt or not prompt.strip():
            raise ValueError("El mensaje no puede estar vacío.")
        try:
            if self.backend == "groq":
                return self._chat_groq(prompt, history, temperature, max_tokens)
            return self._chat_ollama(prompt, history, temperature, max_tokens)
        except LlamaClientError:
            raise
        except Exception as exc:  # timeout, red, modelo no disponible...
            raise LlamaClientError(
                f"No se pudo completar la llamada a Llama 3.1 "
                f"({self.backend}/{self.model}): {exc}"
            ) from exc

    def chat_stream(
        self,
        prompt: str,
        history: list | None = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ):
        """Generador que entrega la respuesta por fragmentos (streaming)."""
        if not prompt or not prompt.strip():
            raise ValueError("El mensaje no puede estar vacío.")
        try:
            if self.backend == "groq":
                completion = self._client.chat.completions.create(
                    model=self.model,
                    messages=self._messages(prompt, history),
                    temperature=temperature,
                    max_tokens=max_tokens,
                    stream=True,
                )
                for chunk in completion:
                    delta = chunk.choices[0].delta.content
                    if delta:
                        yield delta
            else:
                import json
                import urllib.request

                payload = json.dumps(
                    {
                        "model": self.model,
                        "messages": self._messages(prompt, history),
                        "stream": True,
                        "options": {
                            "temperature": temperature,
                            "num_predict": max_tokens,
                        },
                    }
                ).encode()
                req = urllib.request.Request(
                    f"{self.base_url}/api/chat",
                    data=payload,
                    headers={"Content-Type": "application/json"},
                )
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    for line in resp:
                        if not line.strip():
                            continue
                        data = json.loads(line)
                        if data.get("message", {}).get("content"):
                            yield data["message"]["content"]
                        if data.get("done"):
                            break
        except LlamaClientError:
            raise
        except Exception as exc:
            raise LlamaClientError(
                f"Error en el streaming con Llama 3.1 "
                f"({self.backend}/{self.model}): {exc}"
            ) from exc

    # ------------------------------------------------------------------
    def _chat_groq(self, prompt, history, temperature, max_tokens) -> str:
        completion = self._client.chat.completions.create(
            model=self.model,
            messages=self._messages(prompt, history),
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return completion.choices[0].message.content

    def _chat_ollama(self, prompt, history, temperature, max_tokens) -> str:
        import json
        import urllib.request

        payload = json.dumps(
            {
                "model": self.model,
                "messages": self._messages(prompt, history),
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,
                },
            }
        ).encode()
        req = urllib.request.Request(
            f"{self.base_url}/api/chat",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read())
        except Exception as exc:
            raise LlamaClientError(
                "No se pudo conectar con Ollama en "
                f"{self.base_url}. ¿Está corriendo? Inícialo con "
                "'ollama serve' y descarga el modelo con "
                "'ollama pull llama3.1'. Detalle: {exc}"
            ) from exc
        return data["message"]["content"]


def chat_with_retry(prompt: str, retries: int = 2, **kwargs) -> str:
    """chat() con reintentos ante fallos transitorios (timeout/red)."""
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            return LlamaClient(**kwargs).chat(prompt)
        except LlamaClientError as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(2 * (attempt + 1))
    raise last_error  # type: ignore[misc]
