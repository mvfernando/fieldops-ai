from enum import StrEnum

from pydantic import BaseModel, Field, field_validator


class Provenance(StrEnum):
    USER_REPORTED = "user_reported"
    VISUALLY_OBSERVED = "visually_observed"
    INFERRED = "inferred"
    UNKNOWN = "unknown"


class Certainty(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Priority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT_REVIEW = "urgent_review"


class AnalysisRequestContext(BaseModel):
    property_reference: str | None = Field(default=None, max_length=200)
    location: str | None = Field(default=None, max_length=200)
    equipment_category: str | None = Field(default=None, max_length=100)
    asset_reference: str | None = Field(default=None, max_length=200)
    issue_active: bool | None = None

    @field_validator("property_reference", "location", "equipment_category", "asset_reference")
    @classmethod
    def blank_strings_become_none(cls, value: str | None) -> str | None:
        return value.strip() or None if value is not None else None


class EquipmentIdentification(BaseModel):
    category: str | None = None
    brand: str | None = None
    model: str | None = None
    serial_number: str | None = None
    identification_basis: Provenance


class ObservationEvidence(BaseModel):
    user_reported: list[str] = Field(default_factory=list)
    visually_observed: list[str] = Field(default_factory=list)
    inferred: list[str] = Field(default_factory=list)
    unknown: list[str] = Field(default_factory=list)


class PossibleIssueCategory(BaseModel):
    category: str
    basis: Provenance
    certainty: Certainty


class PriorityAssessment(BaseModel):
    suggested: Priority
    rationale: str
    uncertainty: str
    professional_assessment_recommended: bool


class ObservationAnalysis(BaseModel):
    summary: str
    equipment: EquipmentIdentification
    observation: ObservationEvidence
    possible_issue_categories: list[PossibleIssueCategory] = Field(default_factory=list)
    priority: PriorityAssessment
    follow_up_questions: list[str] = Field(default_factory=list, max_length=3)
    safe_next_step: str
    safety_flags: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    provider: str = "mock"
    prompt_version: str = "mock-v1"
