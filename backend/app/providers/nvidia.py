import base64
import json
from collections.abc import Callable
from typing import Any

import httpx
from pydantic import ValidationError

from app.core.config import Settings
from app.providers.prompt import PROMPT_VERSION, SYSTEM_PROMPT
from app.schemas.analysis import AnalysisRequestContext, ObservationAnalysis


class NvidiaProviderError(RuntimeError):
    """A safe, user-facing provider failure without secret response content."""


HttpClientFactory = Callable[..., httpx.AsyncClient]


class NvidiaNimProvider:
    def __init__(self, settings: Settings, client_factory: HttpClientFactory = httpx.AsyncClient):
        if not settings.nvidia_api_key:
            raise NvidiaProviderError("NVIDIA provider is not configured")
        if not settings.nvidia_model:
            raise NvidiaProviderError("NVIDIA model is not configured")
        self._api_key = settings.nvidia_api_key
        self._base_url = settings.nvidia_base_url or "https://integrate.api.nvidia.com"
        self._model = settings.nvidia_model
        self._timeout = settings.nvidia_timeout_seconds
        self._client_factory = client_factory

    async def analyse_observation(
        self,
        *,
        image_bytes: bytes,
        mime_type: str,
        description: str,
        context: AnalysisRequestContext,
    ) -> ObservationAnalysis:
        image_data = base64.b64encode(image_bytes).decode("ascii")
        request_body = self._build_request_body(
            image_data=image_data,
            mime_type=mime_type,
            description=description,
            context=context,
        )
        url = self._completion_url()
        headers = {"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json"}

        try:
            async with self._client_factory(timeout=self._timeout) as client:
                response = await client.post(url, headers=headers, json=request_body)
                response.raise_for_status()
                response_body = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise NvidiaProviderError("NVIDIA provider request failed") from exc

        try:
            content = response_body["choices"][0]["message"]["content"]
            payload = _parse_json_content(content)
            payload = _normalize_provider_payload(payload)
            analysis = ObservationAnalysis.model_validate(payload)
        except (KeyError, IndexError, TypeError, ValidationError, json.JSONDecodeError) as exc:
            raise NvidiaProviderError("NVIDIA provider returned an invalid analysis") from exc

        return analysis.model_copy(update={"provider": "nvidia", "prompt_version": PROMPT_VERSION})

    def _completion_url(self) -> str:
        base_url = self._base_url.rstrip("/")
        return (
            f"{base_url}/chat/completions"
            if base_url.endswith("/v1")
            else f"{base_url}/v1/chat/completions"
        )

    def _build_request_body(
        self,
        *,
        image_data: str,
        mime_type: str,
        description: str,
        context: AnalysisRequestContext,
    ) -> dict[str, Any]:
        schema_hint = ObservationAnalysis.model_json_schema()
        context_json = context.model_dump(exclude_none=True)
        user_text = (
            "Return a JSON object matching this schema exactly:\n"
            f"{json.dumps(schema_hint, ensure_ascii=True)}\n\n"
            f"User description:\n{description}\n\n"
            f"Optional context:\n{json.dumps(context_json, ensure_ascii=True)}"
        )
        return {
            "model": self._model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": user_text},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:{mime_type};base64,{image_data}"},
                        },
                    ],
                },
            ],
            "temperature": 0.2,
            "max_tokens": 2048,
            "response_format": {"type": "json_object"},
            "chat_template_kwargs": {"enable_thinking": False},
        }


def _parse_json_content(content: Any) -> dict[str, Any]:
    if not isinstance(content, str):
        raise TypeError("provider content is not text")
    cleaned = content.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.removeprefix("```").strip()
        if cleaned.startswith("json"):
            cleaned = cleaned[4:].strip()
        cleaned = cleaned.removesuffix("```").strip()
    parsed = json.loads(cleaned)
    if not isinstance(parsed, dict):
        raise TypeError("provider content is not an object")
    return parsed


def _normalize_provider_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Normalize documented model variants into the FieldOps response contract."""
    priority_assessment = payload.get("priorityAssessment")
    if isinstance(payload.get("priority"), str) and isinstance(priority_assessment, dict):
        normalized = dict(payload)
        normalized["priority"] = {
            "suggested": payload["priority"],
            "rationale": priority_assessment.get("rationale", ""),
            "uncertainty": priority_assessment.get("uncertainty", ""),
            "professional_assessment_recommended": priority_assessment.get(
                "professional_assessment_recommended", True
            ),
        }
        normalized.pop("priorityAssessment", None)
        return normalized
    return payload
