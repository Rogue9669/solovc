"""Unified async LLM client supporting OpenAI, Anthropic, Gemini, and local Ollama."""

from __future__ import annotations

import json
import re
from typing import Any
import httpx


def _extract_json_block(text: str) -> dict[str, Any]:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        text = text[start : end + 1]
    return json.loads(text)


async def call_llm_json(
    *,
    provider: str,
    model: str,
    api_key: str,
    system_prompt: str,
    user_prompt: str,
    ollama_base_url: str = "http://localhost:11434",
) -> dict[str, Any]:
    provider = (provider or "local").lower().strip()

    async with httpx.AsyncClient(timeout=90.0) as client:
        if provider == "openai":
            if not api_key:
                raise ValueError("OpenAI API key is required")
            resp = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model or "gpt-4o-mini",
                    "response_format": {"type": "json_object"},
                    "temperature": 0.3,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                },
            )
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
            return _extract_json_block(content)

        if provider == "anthropic":
            if not api_key:
                raise ValueError("Anthropic API key is required")
            resp = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model or "claude-3-5-sonnet-latest",
                    "max_tokens": 4096,
                    "temperature": 0.3,
                    "system": system_prompt,
                    "messages": [{"role": "user", "content": user_prompt}],
                },
            )
            resp.raise_for_status()
            parts = resp.json().get("content", [])
            text = "".join(p.get("text", "") for p in parts if p.get("type") == "text")
            return _extract_json_block(text)

        if provider == "gemini":
            if not api_key:
                raise ValueError("Gemini API key is required")
            gem_model = model or "gemini-2.5-flash"
            resp = await client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{gem_model}:generateContent",
                params={"key": api_key},
                headers={"Content-Type": "application/json"},
                json={
                    "systemInstruction": {"parts": [{"text": system_prompt}]},
                    "contents": [{"parts": [{"text": user_prompt}]}],
                    "generationConfig": {
                        "temperature": 0.3,
                        "responseMimeType": "application/json",
                    },
                },
            )
            resp.raise_for_status()
            cands = resp.json().get("candidates", [])
            text = cands[0]["content"]["parts"][0]["text"]
            return _extract_json_block(text)

        if provider == "ollama":
            url = f"{ollama_base_url.rstrip('/')}/api/chat"
            resp = await client.post(
                url,
                json={
                    "model": model or "llama3.1",
                    "stream": False,
                    "format": "json",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                },
            )
            resp.raise_for_status()
            text = resp.json()["message"]["content"]
            return _extract_json_block(text)

    raise ValueError(f"Unsupported LLM provider: {provider}")
