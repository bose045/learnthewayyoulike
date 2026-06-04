from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ltwyl.config import AppConfig


@dataclass(frozen=True)
class TutorRequest:
    provider: str
    language: str
    group: str
    concept: str
    title: str
    tutorial: str
    example: str
    question: str
    model: str
    endpoint: str
    history: list[dict[str, str]]
    prompt_override: str


@dataclass(frozen=True)
class TutorSettings:
    local_endpoint: str
    local_model: str
    openrouter_api_key: str = ""
    openrouter_model: str = ""


def load_tutor_settings(config: AppConfig) -> TutorSettings:
    settings = TutorSettings(
        local_endpoint=config.tutor_local_endpoint,
        local_model=config.tutor_local_model,
        openrouter_api_key=config.tutor_openrouter_api_key,
        openrouter_model=config.tutor_openrouter_model,
    )
    path = _settings_path(config)
    if not path.exists():
        return settings
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return settings
    return TutorSettings(
        local_endpoint=str(data.get("local_endpoint", settings.local_endpoint)),
        local_model=str(data.get("local_model", settings.local_model)),
        openrouter_api_key=str(data.get("openrouter_api_key", settings.openrouter_api_key)),
        openrouter_model=str(data.get("openrouter_model", settings.openrouter_model)),
    )


def save_tutor_settings(config: AppConfig, body: dict[str, object]) -> TutorSettings:
    current = load_tutor_settings(config)
    openrouter_api_key = str(body.get("openrouter_api_key", "")).strip() or current.openrouter_api_key
    settings = TutorSettings(
        local_endpoint=str(body.get("local_endpoint", current.local_endpoint)).strip() or current.local_endpoint,
        local_model=str(body.get("local_model", current.local_model)).strip() or current.local_model,
        openrouter_api_key=openrouter_api_key,
        openrouter_model=str(body.get("openrouter_model", current.openrouter_model)).strip(),
    )
    path = _settings_path(config)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {
                "local_endpoint": settings.local_endpoint,
                "local_model": settings.local_model,
                "openrouter_api_key": settings.openrouter_api_key,
                "openrouter_model": settings.openrouter_model,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return settings


def tutor_config_payload(settings: TutorSettings) -> dict[str, object]:
    return {
        "local": {
            "endpoint": settings.local_endpoint,
            "model": settings.local_model,
        },
        "openrouter": {
            "configured": bool(settings.openrouter_api_key and settings.openrouter_model),
            "has_api_key": bool(settings.openrouter_api_key),
            "model": settings.openrouter_model,
            "api_key_env": "LTWYL_OPENROUTER_API_KEY",
            "model_env": "LTWYL_OPENROUTER_MODEL",
        },
    }


def parse_tutor_request(body: dict[str, object], settings: TutorSettings) -> TutorRequest:
    provider = str(body.get("provider", "prompt")).strip() or "prompt"
    return TutorRequest(
        provider=provider,
        language=str(body.get("language", "")).strip(),
        group=str(body.get("group", "")).strip(),
        concept=str(body.get("concept", "")).strip(),
        title=str(body.get("title", "")).strip(),
        tutorial=str(body.get("tutorial", "")).strip(),
        example=str(body.get("example", "")).strip(),
        question=str(body.get("question", "")).strip(),
        model=str(body.get("model", "")).strip() or _default_model(provider, settings),
        endpoint=str(body.get("endpoint", "")).strip() or settings.local_endpoint,
        history=_parse_history(body.get("history", [])),
        prompt_override=str(body.get("prompt_override", "")).strip(),
    )


def build_tutor_prompt(request: TutorRequest) -> list[dict[str, str]]:
    if request.prompt_override:
        if request.group == "practice_problem":
            return [
                {
                    "role": "system",
                    "content": (
                        "You are a programming tutor for a practice problem. Do not provide the exact final solution, "
                        "complete replacement code, or hidden-test-specific answers. Help with syntax, concepts, "
                        "algorithmic strategy, debugging steps, and small illustrative snippets. If the learner asks "
                        "for the answer, redirect them to the next small step."
                    ),
                },
                {"role": "user", "content": request.prompt_override},
            ]
        return [{"role": "user", "content": request.prompt_override}]
    topic_path = ".".join(part for part in [request.language, request.group, request.concept] if part)
    question = request.question or "please further explain this concept with a short coding example and end with a short conceptual question for me on this topic"
    messages = [
        {
            "role": "system",
            "content": (
                "You are a patient programming tutor inside a local coding practice app. "
                "Use the provided syntax card as context. Start by asking one concise question "
                "about what the learner wants to understand unless the learner already asked a specific question. "
                "When explaining, use small examples, avoid long lectures, and encourage the learner to try one tiny edit."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Language: {request.language}\n"
                f"Topic path: {topic_path}\n"
                f"Title: {request.title}\n\n"
                f"Tutorial card:\n{request.tutorial}\n\n"
                f"Implementation example:\n{request.example}\n\n"
                "Use this context for the conversation. Do not repeat all of it unless the learner asks."
            ),
        },
    ]
    messages.extend(request.history)
    messages.append({"role": "user", "content": question})
    return messages


def tutor_prompt_text(messages: list[dict[str, str]]) -> str:
    return "\n\n".join(f"{message['role'].upper()}:\n{message['content']}" for message in messages)


def answer_tutor_request(body: dict[str, object], settings: TutorSettings) -> dict[str, object]:
    request = parse_tutor_request(body, settings)
    messages = build_tutor_prompt(request)
    prompt = tutor_prompt_text(messages)
    if request.provider == "prompt":
        return {"configured": False, "provider": "prompt", "prompt": prompt, "answer": ""}
    if request.provider == "local":
        return _chat_completion(
            endpoint=request.endpoint,
            model=request.model,
            api_key="",
            messages=messages,
            provider="local",
            prompt=prompt,
        )
    if request.provider == "openrouter":
        if not settings.openrouter_api_key or not request.model:
            return {
                "configured": False,
                "provider": "openrouter",
                "prompt": prompt,
                "answer": "",
                "error": "Set LTWYL_OPENROUTER_API_KEY and LTWYL_OPENROUTER_MODEL before using OpenRouter.",
            }
        return _chat_completion(
            endpoint="https://openrouter.ai/api/v1/chat/completions",
            model=request.model,
            api_key=settings.openrouter_api_key,
            messages=messages,
            provider="openrouter",
            prompt=prompt,
        )
    return {"configured": False, "provider": request.provider, "prompt": prompt, "answer": "", "error": "Unknown tutor provider."}


def scan_tutor_models(settings: TutorSettings) -> dict[str, object]:
    local_endpoints = _unique(
        [
            settings.local_endpoint,
            "http://localhost:11434/v1/chat/completions",
            "http://127.0.0.1:11434/v1/chat/completions",
            "http://localhost:1234/v1/chat/completions",
            "http://127.0.0.1:1234/v1/chat/completions",
            "http://localhost:8000/v1/chat/completions",
            "http://127.0.0.1:8000/v1/chat/completions",
            "http://localhost:5000/v1/chat/completions",
            "http://127.0.0.1:5000/v1/chat/completions",
        ]
    )
    local = [_scan_endpoint(endpoint) for endpoint in local_endpoints]
    payload: dict[str, object] = {"local": local, "openrouter": {"configured": bool(settings.openrouter_api_key)}}
    if settings.openrouter_api_key:
        payload["openrouter"] = _scan_models_url(
            "https://openrouter.ai/api/v1/models",
            {"Authorization": f"Bearer {settings.openrouter_api_key}"},
            "openrouter",
        )
    return payload


def _chat_completion(
    *,
    endpoint: str,
    model: str,
    api_key: str,
    messages: list[dict[str, str]],
    provider: str,
    prompt: str,
) -> dict[str, object]:
    payload = json.dumps({"model": model, "messages": messages, "temperature": 0.3}).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
        headers["HTTP-Referer"] = "http://127.0.0.1"
        headers["X-Title"] = "LTWYL"
    request = urllib.request.Request(endpoint, data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        return {"configured": False, "provider": provider, "prompt": prompt, "answer": "", "error": str(exc)}
    except json.JSONDecodeError as exc:
        return {"configured": False, "provider": provider, "prompt": prompt, "answer": "", "error": f"Invalid model response: {exc}"}
    return {
        "configured": True,
        "provider": provider,
        "model": model,
        "prompt": prompt,
        "answer": _extract_answer(data),
    }


def _extract_answer(data: dict[str, Any]) -> str:
    choices = data.get("choices", [])
    if not choices:
        return ""
    message = choices[0].get("message", {})
    return str(message.get("content", "")).strip()


def _default_model(provider: str, settings: TutorSettings) -> str:
    if provider == "openrouter":
        return settings.openrouter_model
    return settings.local_model


def _parse_history(raw_history: object) -> list[dict[str, str]]:
    if not isinstance(raw_history, list):
        return []
    history: list[dict[str, str]] = []
    for item in raw_history[-12:]:
        if not isinstance(item, dict):
            continue
        role = str(item.get("role", "")).strip()
        content = str(item.get("content", "")).strip()
        if role in {"user", "assistant"} and content:
            history.append({"role": role, "content": content})
    return history


def _settings_path(config: AppConfig) -> Path:
    return config.data_dir / "tutor_settings.json"


def _scan_endpoint(chat_endpoint: str) -> dict[str, object]:
    models_url = _models_url(chat_endpoint)
    result = _scan_models_url(models_url, {}, "local")
    result["chat_endpoint"] = chat_endpoint
    return result


def _scan_models_url(url: str, headers: dict[str, str], provider: str) -> dict[str, object]:
    request = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=2) as response:
            data = json.loads(response.read().decode("utf-8"))
    except Exception as exc:
        return {"provider": provider, "models_url": url, "available": False, "models": [], "error": str(exc)}
    return {"provider": provider, "models_url": url, "available": True, "models": _model_ids(data)}


def _models_url(chat_endpoint: str) -> str:
    endpoint = chat_endpoint.rstrip("/")
    suffix = "/chat/completions"
    if endpoint.endswith(suffix):
        return endpoint[: -len(suffix)] + "/models"
    if endpoint.endswith("/completions"):
        return endpoint.rsplit("/", 1)[0] + "/models"
    return endpoint.rstrip("/") + "/models"


def _model_ids(data: dict[str, Any]) -> list[str]:
    models = data.get("data", data.get("models", []))
    ids: list[str] = []
    if isinstance(models, list):
        for item in models:
            if isinstance(item, dict):
                model_id = item.get("id") or item.get("name") or item.get("model")
            else:
                model_id = item
            if model_id:
                ids.append(str(model_id))
    return sorted(set(ids))


def _unique(values: list[str]) -> list[str]:
    seen: set[str] = set()
    unique_values: list[str] = []
    for value in values:
        if value and value not in seen:
            seen.add(value)
            unique_values.append(value)
    return unique_values
