"""
Conflict detection and resolution engine.
"""

from typing import List, Optional
from models.research_result import ConflictCandidate, ConflictRecord, FieldResult, FieldStatus, SourceType


class ConflictDetector:
    """
    Detects and resolves disagreements across multiple sources for the same field.
    """

    AUTHORITY_WEIGHTS = {
        SourceType.USER_PROVIDED: 1.0,
        SourceType.OFFICIAL: 0.95,
        SourceType.GOVERNMENT: 0.90,
        SourceType.RANKING_SOURCE: 0.85,
        SourceType.REPUTABLE_SECONDARY: 0.70,
        SourceType.WEB_SEARCH: 0.50,
        SourceType.OTHER: 0.30,
    }

    @classmethod
    def resolve_candidates(
        cls,
        field_name: str,
        candidates: List[ConflictCandidate],
    ) -> ConflictRecord:
        """
        Evaluate candidate values from multiple sources.
        """
        if not candidates:
            return ConflictRecord(
                field_name=field_name,
                candidates=[],
                resolved_value=None,
                resolution_reason="No candidates available",
                requires_review=False,
            )

        if len(candidates) == 1:
            return ConflictRecord(
                field_name=field_name,
                candidates=candidates,
                resolved_value=candidates[0].value,
                resolution_reason="Single source available",
                requires_review=False,
            )

        # Check if all candidate values are identical
        first_val = str(candidates[0].value).strip().lower()
        if all(str(c.value).strip().lower() == first_val for c in candidates):
            return ConflictRecord(
                field_name=field_name,
                candidates=candidates,
                resolved_value=candidates[0].value,
                resolution_reason="All sources agree",
                requires_review=False,
            )

        # Score candidates by authority + confidence
        scored = []
        for c in candidates:
            weight = cls.AUTHORITY_WEIGHTS.get(c.source_type, 0.3)
            score = (weight * 0.6) + (c.confidence * 0.4)
            scored.append((score, c))

        scored.sort(key=lambda x: x[0], reverse=True)
        top_score, top_candidate = scored[0]
        second_score, second_candidate = scored[1]

        # If top source is authoritative and has clear margin
        if top_score - second_score >= 0.25 and top_candidate.source_type in (
            SourceType.USER_PROVIDED,
            SourceType.OFFICIAL,
        ):
            return ConflictRecord(
                field_name=field_name,
                candidates=candidates,
                resolved_value=top_candidate.value,
                resolution_reason=f"Resolved by primary authority ({top_candidate.source_type.value})",
                requires_review=False,
            )

        # Otherwise mark for review
        return ConflictRecord(
            field_name=field_name,
            candidates=candidates,
            resolved_value=top_candidate.value,
            resolution_reason=f"Conflict detected between {len(candidates)} sources. Review required.",
            requires_review=True,
        )
