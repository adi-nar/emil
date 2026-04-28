"""
Emil Model Client
-----------------
Single import for all layers. Reads config/models.yaml and returns a callable
that works identically regardless of whether the active provider is Groq or Gemini.

Usage (in any layer):
    from src.model_client import get_client
    client = get_client(layer="preprocessor")
    response_text = client.complete(prompt)
"""

from __future__ import annotations

import os
import yaml
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

_CONFIG_PATH = Path(__file__).parent.parent / "config" / "models.yaml"


def _load_config() -> dict:
    with open(_CONFIG_PATH) as f:
        return yaml.safe_load(f)


class ModelClient:
    """Provider-agnostic completion client. One interface for Groq and Gemini."""

    def __init__(self, layer: str):
        cfg = _load_config()
        self.provider_name = cfg["provider"]
        self.layer = layer
        self.role = cfg["layers"][layer]
        self.temperature = cfg["temperatures"].get(layer, 0.2)
        self.max_tokens = cfg["max_tokens"].get(layer, 4096)

        provider_cfg = cfg["providers"][self.provider_name]
        self.model_id = provider_cfg["models"][self.role]
        api_key = os.getenv(provider_cfg["api_key_env"])

        if not api_key:
            raise EnvironmentError(
                f"Missing API key: set {provider_cfg['api_key_env']} in .env "
                f"(active provider: {self.provider_name})"
            )

        if self.provider_name == "groq":
            self._init_groq(api_key, provider_cfg["base_url"])
        elif self.provider_name == "gemini":
            self._init_gemini(api_key)
        else:
            raise ValueError(f"Unknown provider: {self.provider_name}")

    def _init_groq(self, api_key: str, base_url: str):
        from openai import OpenAI
        self._client = OpenAI(api_key=api_key, base_url=base_url)
        self._backend = "groq"

    def _init_gemini(self, api_key: str):
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        self._client = genai.GenerativeModel(
            model_name=self.model_id,
            generation_config={
                "temperature": self.temperature,
                "max_output_tokens": self.max_tokens,
            }
        )
        self._backend = "gemini"

    def complete(self, prompt: str, system: Optional[str] = None) -> str:
        """
        Send a prompt and return the response text.
        system: optional system prompt (ignored by Gemini which folds it into user turn)
        """
        if self._backend == "groq":
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})
            resp = self._client.chat.completions.create(
                model=self.model_id,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
            return resp.choices[0].message.content

        elif self._backend == "gemini":
            full_prompt = f"{system}\n\n{prompt}" if system else prompt
            resp = self._client.generate_content(full_prompt)
            return resp.text

    def complete_json(self, prompt: str, system: Optional[str] = None) -> str:
        """
        Same as complete() but signals JSON-only output.
        For Groq: sets response_format. For Gemini: appends JSON reminder to prompt.
        """
        if self._backend == "groq":
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})
            resp = self._client.chat.completions.create(
                model=self.model_id,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                response_format={"type": "json_object"},
            )
            return resp.choices[0].message.content

        elif self._backend == "gemini":
            json_reminder = "\n\nReturn ONLY valid JSON. No text before or after. No markdown fences."
            full_prompt = f"{system}\n\n{prompt}{json_reminder}" if system else f"{prompt}{json_reminder}"
            resp = self._client.generate_content(full_prompt)
            return resp.text

    @property
    def info(self) -> dict:
        return {
            "provider": self.provider_name,
            "layer": self.layer,
            "model": self.model_id,
            "role": self.role,
            "temperature": self.temperature,
        }


def get_client(layer: str) -> ModelClient:
    """Factory — call this from any layer module."""
    return ModelClient(layer=layer)
