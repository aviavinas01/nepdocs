import os
from typing import Protocol

import httpx


class LlmProvider(Protocol):
    def generate(self, system_prompt: str, user_prompt: str) -> str: ...


class HostedLlmProvider:
    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        model: str | None = None,
    ) -> None:
        self.base_url = (
            base_url
            or os.getenv("LLM_BASE_URL")
            or "https://api.openai.com/v1"
        )
        self.api_key = api_key or os.getenv("LLM_API_KEY")
        self.model = model or os.getenv("LLM_MODEL")
        if not self.api_key:
            raise RuntimeError("LLM_API_KEY is required for the hosted provider.")
        if not self.model:
            raise RuntimeError("LLM_MODEL is required for the hosted provider.")

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        response = httpx.post(
            f"{self.base_url.rstrip('/')}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0,
                "response_format": {"type": "json_object"},
            },
            timeout=60,
        )
        response.raise_for_status()
        payload = response.json()
        return payload["choices"][0]["message"]["content"]


class LocalLlmProvider:
    def __init__(
        self,
        base_url: str | None = None,
        model: str | None = None,
    ) -> None:
        self.base_url = (
            base_url
            or os.getenv("LOCAL_LLM_BASE_URL")
            or "http://localhost:11434"
        )
        self.model = model or os.getenv("LOCAL_LLM_MODEL")
        if not self.model:
            raise RuntimeError("LOCAL_LLM_MODEL is required for local inference.")

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        response = httpx.post(
            f"{self.base_url.rstrip('/')}/api/chat",
            json={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "stream": False,
                "format": "json",
                "options": {"temperature": 0},
            },
            timeout=120,
        )
        response.raise_for_status()
        payload = response.json()
        content = payload["message"]["content"]
        return content if isinstance(content, str) else str(content)