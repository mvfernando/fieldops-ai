from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.analysis import AnalysisRequestContext, ObservationAnalysis


class ObservationCreate(BaseModel):
    description: str = Field(min_length=1, max_length=2000)
    context: AnalysisRequestContext = Field(default_factory=AnalysisRequestContext)
    original_analysis: ObservationAnalysis
    final_analysis: ObservationAnalysis
    image_reference: str | None = None


class ObservationSummary(BaseModel):
    id: int
    summary: str
    location: str | None
    priority: str
    confirmed_at: datetime
    status: str


class ObservationResponse(BaseModel):
    id: int
    created_at: datetime
    confirmed_at: datetime
    status: str
    description: str
    context: AnalysisRequestContext
    image_reference: str | None
    original_analysis: ObservationAnalysis
    final_analysis: ObservationAnalysis
    provider: str
    prompt_version: str
