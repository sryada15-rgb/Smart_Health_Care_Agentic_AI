from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib import error, request

from .models import PatientRequest


@dataclass(frozen=True)
class LLMSettings:
    provider: str
    api_key: str | None
    model: str
    api_url: str
    timeout_seconds: float
    app_name: str
    app_url: str


_ENV_LOADED = False


def _load_local_env() -> None:
    global _ENV_LOADED
    if _ENV_LOADED:
        return

    env_path = Path(__file__).resolve().parents[2] / ".env"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue
            key, value = stripped.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())

    _ENV_LOADED = True


def get_llm_settings() -> LLMSettings | None:
    _load_local_env()
    provider = os.getenv("LLM_PROVIDER", "none").strip().lower()
    api_key = os.getenv("LLM_API_KEY", "").strip() or None

    if provider == "none":
        return None

    if provider == "openrouter":
        if not api_key:
            return None

        return LLMSettings(
            provider=provider,
            api_key=api_key,
            model=os.getenv("LLM_MODEL", "openrouter/free").strip() or "openrouter/free",
            api_url=(
                os.getenv("LLM_API_URL", "https://openrouter.ai/api/v1/chat/completions").strip()
                or "https://openrouter.ai/api/v1/chat/completions"
            ),
            timeout_seconds=float(os.getenv("LLM_TIMEOUT_SECONDS", "20")),
            app_name=os.getenv("LLM_APP_NAME", "agentic-healthcare-assistant").strip()
            or "agentic-healthcare-assistant",
            app_url=os.getenv("LLM_APP_URL", "http://localhost:5173").strip()
            or "http://localhost:5173",
        )

    if provider == "ollama":
        return LLMSettings(
            provider=provider,
            api_key=None,
            model=os.getenv("LLM_MODEL", "llama3.2").strip() or "llama3.2",
            api_url=(
                os.getenv("LLM_API_URL", "http://localhost:11434/api/chat").strip()
                or "http://localhost:11434/api/chat"
            ),
            timeout_seconds=float(os.getenv("LLM_TIMEOUT_SECONDS", "30")),
            app_name=os.getenv("LLM_APP_NAME", "agentic-healthcare-assistant").strip()
            or "agentic-healthcare-assistant",
            app_url=os.getenv("LLM_APP_URL", "http://localhost:5173").strip()
            or "http://localhost:5173",
        )

    return None


def _openrouter_payload(settings: LLMSettings, system_prompt: str, user_prompt: dict[str, Any]) -> bytes:
    return json.dumps(
        {
            "model": settings.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(user_prompt)},
            ],
            "temperature": 0.2,
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": "clinical_note",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "properties": {
                            "summary": {"type": "string"},
                            "guidance": {"type": "string"},
                        },
                        "required": ["summary", "guidance"],
                        "additionalProperties": False,
                    },
                },
            },
        }
    ).encode("utf-8")


def _ollama_payload(settings: LLMSettings, system_prompt: str, user_prompt: dict[str, Any]) -> bytes:
    return json.dumps(
        {
            "model": settings.model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(user_prompt)},
            ],
            "format": {
                "type": "object",
                "properties": {
                    "summary": {"type": "string"},
                    "guidance": {"type": "string"},
                },
                "required": ["summary", "guidance"],
                "additionalProperties": False,
            },
            "options": {"temperature": 0.2},
        }
    ).encode("utf-8")


def _headers(settings: LLMSettings) -> dict[str, str]:
    headers = {"Content-Type": "application/json"}
    if settings.provider == "openrouter" and settings.api_key:
        headers["Authorization"] = f"Bearer {settings.api_key}"
        headers["HTTP-Referer"] = settings.app_url
        headers["X-Title"] = settings.app_name
    return headers


def _extract_content(settings: LLMSettings, raw_response: str) -> str | None:
    try:
        decoded = json.loads(raw_response)
    except json.JSONDecodeError:
        return None

    try:
        if settings.provider == "openrouter":
            return decoded["choices"][0]["message"]["content"]
        if settings.provider == "ollama":
            return decoded["message"]["content"]
    except (KeyError, IndexError, TypeError):
        return None

    return None


def llm_status() -> dict[str, Any]:
    settings = get_llm_settings()
    return {
        "enabled": settings is not None,
        "provider": settings.provider if settings else None,
        "model": settings.model if settings else None,
    }


def generate_case_note(request_payload: PatientRequest, clinical_context: str) -> dict[str, str] | None:
    settings = get_llm_settings()
    if settings is None:
        return None

    system_prompt = (
        "You are assisting a healthcare demo application. "
        "Do not diagnose with certainty. "
        "Return strict JSON with keys summary and guidance. "
        "summary must be one concise paragraph. "
        "guidance must be a short plain-language sentence. "
        "Mention urgent escalation when symptoms suggest it. "
        "Never claim this replaces a clinician."
    )
    user_prompt = {
        "patient_id": request_payload.patient_id,
        "symptoms": request_payload.symptoms,
        "vitals": request_payload.vitals.model_dump(mode="json"),
        "medical_history": request_payload.medical_history,
        "clinical_context": clinical_context,
    }

    payload = (
        _openrouter_payload(settings, system_prompt, user_prompt)
        if settings.provider == "openrouter"
        else _ollama_payload(settings, system_prompt, user_prompt)
    )

    http_request = request.Request(
        settings.api_url,
        data=payload,
        headers=_headers(settings),
        method="POST",
    )

    try:
        with request.urlopen(http_request, timeout=settings.timeout_seconds) as response:
            raw_response = response.read().decode("utf-8")
    except (error.URLError, TimeoutError, ValueError):
        return None

    try:
        content = _extract_content(settings, raw_response)
        if not content:
            return None
        note = json.loads(content)
    except (TypeError, json.JSONDecodeError):
        return None

    summary = str(note.get("summary", "")).strip()
    guidance = str(note.get("guidance", "")).strip()
    if not summary or not guidance:
        return None

    return {"summary": summary, "guidance": guidance}
