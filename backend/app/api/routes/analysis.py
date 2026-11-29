from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.core.config import get_settings
from app.providers.base import VisionLanguageProvider
from app.providers.mock import MockVisionLanguageProvider
from app.providers.nvidia import NvidiaNimProvider, NvidiaProviderError
from app.schemas.analysis import AnalysisRequestContext, ObservationAnalysis
from app.services.image_validation import ImageValidationError, validate_image

router = APIRouter(tags=["analysis"])


def get_provider() -> VisionLanguageProvider:
    settings = get_settings()
    if settings.ai_provider == "mock":
        return MockVisionLanguageProvider()
    if settings.ai_provider == "nvidia":
        try:
            return NvidiaNimProvider(settings)
        except NvidiaProviderError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
    else:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unsupported AI provider configuration.",
        )


@router.post("/analyse", response_model=ObservationAnalysis)
async def analyse_observation(
    image: Annotated[UploadFile, File(...)],
    description: Annotated[str, Form(...)],
    property_reference: Annotated[str | None, Form()] = None,
    location: Annotated[str | None, Form()] = None,
    equipment_category: Annotated[str | None, Form()] = None,
    asset_reference: Annotated[str | None, Form()] = None,
    issue_active: Annotated[bool | None, Form()] = None,
) -> ObservationAnalysis:
    settings = get_settings()
    description = description.strip()
    if not description:
        raise HTTPException(status_code=422, detail="description must not be empty")
    if len(description) > settings.max_description_length:
        raise HTTPException(status_code=422, detail="description exceeds the maximum length")

    try:
        image_bytes, detected_mime = await validate_image(
            image,
            allowed_mime_types=settings.allowed_image_type_set,
            max_size_bytes=settings.max_upload_size_bytes,
        )
    except ImageValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    context = AnalysisRequestContext(
        property_reference=property_reference,
        location=location,
        equipment_category=equipment_category,
        asset_reference=asset_reference,
        issue_active=issue_active,
    )
    provider = get_provider()
    try:
        return await provider.analyse_observation(
            image_bytes=image_bytes,
            mime_type=detected_mime,
            description=description,
            context=context,
        )
    except NvidiaProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
