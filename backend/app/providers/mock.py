from app.schemas.analysis import (
    AnalysisRequestContext,
    Certainty,
    EquipmentIdentification,
    ObservationAnalysis,
    ObservationEvidence,
    PossibleIssueCategory,
    Priority,
    PriorityAssessment,
    Provenance,
)


class MockVisionLanguageProvider:
    """Deterministic provider for local development and tests."""

    async def analyse_observation(
        self,
        *,
        image_bytes: bytes,
        mime_type: str,
        description: str,
        context: AnalysisRequestContext,
    ) -> ObservationAnalysis:
        del image_bytes  # The mock deliberately does not pretend to interpret pixels.
        normalized = description.strip()
        lower_description = normalized.casefold()
        safety_keywords = ("fire", "smoke", "gas", "flood", "exposed wire", "electric")
        has_safety_signal = any(keyword in lower_description for keyword in safety_keywords)
        priority = Priority.URGENT_REVIEW if has_safety_signal else Priority.MEDIUM
        issue_category = "safety_concern" if has_safety_signal else "maintenance_observation"
        category = context.equipment_category
        visible = [
            f"An image was supplied ({mime_type}); "
            "visual interpretation is unavailable in mock mode."
        ]
        unknown = [
            "Detailed visual evidence, model, serial number, and cause are not "
            "established in mock mode."
        ]

        return ObservationAnalysis(
            summary=f"Maintenance observation reported by the user: {normalized}",
            equipment=EquipmentIdentification(
                category=category,
                brand=None,
                model=None,
                serial_number=None,
                identification_basis=Provenance.USER_REPORTED if category else Provenance.UNKNOWN,
            ),
            observation=ObservationEvidence(
                user_reported=[normalized],
                visually_observed=visible,
                inferred=[],
                unknown=unknown,
            ),
            possible_issue_categories=[
                PossibleIssueCategory(
                    category=issue_category,
                    basis=Provenance.USER_REPORTED,
                    certainty=Certainty.LOW,
                )
            ],
            priority=PriorityAssessment(
                suggested=priority,
                rationale=(
                    "The description contains a potential safety signal; "
                    "prompt professional review."
                    if has_safety_signal
                    else "A maintenance issue was reported, but its cause and "
                    "immediate risk are not verified."
                ),
                uncertainty=(
                    "The mock provider does not interpret the image or verify operating conditions."
                ),
                professional_assessment_recommended=True,
            ),
            follow_up_questions=[
                "Does the issue continue to occur?",
                "Is there visible damage, smoke, gas smell, or water near electrical equipment?",
            ],
            safe_next_step=(
                "Move away from the area and contact emergency services or a "
                "qualified professional as appropriate."
                if has_safety_signal
                else "Arrange an assessment by a qualified maintenance "
                "professional if the issue persists."
            ),
            safety_flags=["potential_safety_signal"] if has_safety_signal else [],
            limitations=[
                "This is a deterministic mock result, not NVIDIA inference or "
                "a technical diagnosis.",
                "A photograph cannot establish complete operational safety.",
            ],
        )
