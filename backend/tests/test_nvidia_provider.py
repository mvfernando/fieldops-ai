import json

import httpx
import pytest
from app.core.config import Settings
from app.providers.nvidia import NvidiaNimProvider, NvidiaProviderError, _normalize_provider_payload
from app.schemas.analysis import AnalysisRequestContext

from .conftest import make_png


def valid_provider_payload() -> dict:
    return {
        "summary": "A reported maintenance observation.",
        "equipment": {
            "category": "boiler",
            "brand": None,
            "model": None,
            "serial_number": None,
            "identification_basis": "user_reported",
        },
        "observation": {
            "user_reported": ["The boiler makes a noise."],
            "visually_observed": ["A wall-mounted appliance is visible."],
            "inferred": [],
            "unknown": ["The exact cause is unknown."],
        },
        "possible_issue_categories": [
            {"category": "unusual_noise", "basis": "user_reported", "certainty": "low"}
        ],
        "priority": {
            "suggested": "medium",
            "rationale": "No immediate hazard is established.",
            "uncertainty": "The operating condition is unverified.",
            "professional_assessment_recommended": True,
        },
        "follow_up_questions": ["Does the noise continue?"],
        "safe_next_step": "Arrange a qualified professional assessment if it persists.",
        "safety_flags": [],
        "limitations": ["This is AI-assisted observation, not diagnosis."],
    }


@pytest.mark.asyncio
async def test_nvidia_provider_sends_multimodal_request_and_validates_response():
    captured: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["request"] = json.loads(request.content)
        captured["authorization"] = request.headers["authorization"]
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": json.dumps(valid_provider_payload())}}]},
        )

    transport = httpx.MockTransport(handler)

    def client_factory(**kwargs):
        return httpx.AsyncClient(transport=transport, **kwargs)

    settings = Settings(
        ai_provider="nvidia",
        nvidia_api_key="test-secret",
        nvidia_base_url="https://example.test",
        nvidia_model="nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
    )
    provider = NvidiaNimProvider(settings, client_factory=client_factory)
    result = await provider.analyse_observation(
        image_bytes=make_png(),
        mime_type="image/png",
        description="The boiler makes a noise.",
        context=AnalysisRequestContext(equipment_category="boiler"),
    )

    assert result.provider == "nvidia"
    assert result.prompt_version == "fieldops-observation-v1"
    assert captured["authorization"] == "Bearer test-secret"
    assert captured["request"]["model"] == "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning"
    assert captured["request"]["messages"][1]["content"][1]["type"] == "image_url"
    assert captured["request"]["chat_template_kwargs"] == {"enable_thinking": False}


@pytest.mark.asyncio
async def test_nvidia_provider_hides_provider_failure_details():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": "secret account detail"})

    def client_factory(**kwargs):
        return httpx.AsyncClient(transport=httpx.MockTransport(handler), **kwargs)

    settings = Settings(
        nvidia_api_key="test-secret",
        nvidia_model="nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
    )
    provider = NvidiaNimProvider(settings, client_factory=client_factory)

    with pytest.raises(NvidiaProviderError, match="provider request failed"):
        await provider.analyse_observation(
            image_bytes=make_png(),
            mime_type="image/png",
            description="A maintenance observation.",
            context=AnalysisRequestContext(),
        )


def test_nvidia_priority_variant_is_normalized():
    payload = {
        **valid_provider_payload(),
        "priority": "medium",
        "priorityAssessment": {
            "rationale": "Intermittent operation was reported.",
            "uncertainty": "Operating conditions are unverified.",
            "professional_assessment_recommended": True,
        },
    }

    normalized = _normalize_provider_payload(payload)

    assert normalized["priority"]["suggested"] == "medium"
    assert "priorityAssessment" not in normalized
