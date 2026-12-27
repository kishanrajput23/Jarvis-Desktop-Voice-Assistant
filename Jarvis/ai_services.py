"""OpenAI-compatible AI service access."""

from __future__ import annotations

import os

import requests


def chat_completion(settings: dict[str, str], messages: list[dict[str, str]], **options: object) -> str | None:
    api_key = os.environ.get("JARVIS_AI_API_KEY") or os.environ.get("OPENAI_API_KEY")
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    try:
        response = requests.post(
            settings["base_url"].rstrip("/") + "/chat/completions",
            headers=headers,
            json={"model": settings["model"], "messages": messages, **options},
            timeout=60,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"].strip()
    except (requests.exceptions.RequestException, KeyError, IndexError, ValueError):
        return None
