from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db import get_db
from app.models import ObservationRecord
from app.schemas.observation import ObservationCreate, ObservationResponse, ObservationSummary
from app.services.storage import PrivateImageStorage

router = APIRouter(tags=["observations"])


def to_response(record: ObservationRecord) -> ObservationResponse:
    return ObservationResponse(
        id=record.id,
        created_at=record.created_at,
        confirmed_at=record.confirmed_at,
        status=record.status,
        description=record.description,
        context=record.context,
        image_reference=record.image_reference,
        original_analysis=record.original_analysis,
        final_analysis=record.final_analysis,
        provider=record.provider,
        prompt_version=record.prompt_version,
    )


@router.post(
    "/observations", response_model=ObservationResponse, status_code=status.HTTP_201_CREATED
)
def create_observation(  # noqa: B008
    payload: ObservationCreate,
    db: Session = Depends(get_db),  # noqa: B008
) -> ObservationResponse:
    now = datetime.now(UTC).replace(tzinfo=None)
    record = ObservationRecord(
        created_at=now,
        confirmed_at=now,
        status="confirmed",
        description=payload.description.strip(),
        context=payload.context.model_dump(),
        image_reference=payload.image_reference,
        original_analysis=payload.original_analysis.model_dump(mode="json"),
        final_analysis=payload.final_analysis.model_dump(mode="json"),
        provider=payload.original_analysis.provider,
        prompt_version=payload.original_analysis.prompt_version,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return to_response(record)


@router.get("/observations", response_model=list[ObservationSummary])
def list_observations(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),  # noqa: B008
) -> list[ObservationSummary]:
    records = db.scalars(
        select(ObservationRecord)
        .order_by(ObservationRecord.confirmed_at.desc())
        .offset(offset)
        .limit(limit)
    ).all()
    return [
        ObservationSummary(
            id=record.id,
            summary=record.final_analysis["summary"],
            location=record.context.get("location"),
            priority=record.final_analysis["priority"]["suggested"],
            confirmed_at=record.confirmed_at,
            status=record.status,
        )
        for record in records
    ]


@router.get("/observations/{observation_id}", response_model=ObservationResponse)
def get_observation(  # noqa: B008
    observation_id: int,
    db: Session = Depends(get_db),  # noqa: B008
) -> ObservationResponse:
    record = db.get(ObservationRecord, observation_id)
    if record is None:
        raise HTTPException(status_code=404, detail="observation not found")
    return to_response(record)


@router.delete("/observations/{observation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_observation(  # noqa: B008
    observation_id: int,
    db: Session = Depends(get_db),  # noqa: B008
) -> None:
    record = db.get(ObservationRecord, observation_id)
    if record is None:
        raise HTTPException(status_code=404, detail="observation not found")
    PrivateImageStorage(get_settings().upload_dir).delete(record.image_reference)
    db.delete(record)
    db.commit()
