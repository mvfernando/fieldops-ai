from typing import Protocol

from app.schemas.analysis import AnalysisRequestContext, ObservationAnalysis


class VisionLanguageProvider(Protocol):
    async def analyse_observation(
        self,
        *,
        image_bytes: bytes,
        mime_type: str,
        description: str,
        context: AnalysisRequestContext,
    ) -> ObservationAnalysis:
        """Return a validated, human-reviewable observation draft."""
