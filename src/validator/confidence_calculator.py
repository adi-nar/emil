from typing import Any


def calculate_confidence_update(
    prior: float,
    supporting_papers: list[dict[str, Any]],
    contradicting_papers: list[dict[str, Any]],
) -> dict[str, Any]:
    """Calculate Bayesian confidence update.

    Based on config/validator/confidence_bayesian.md

    Args:
        prior: Prior confidence from Layer 0
        supporting_papers: Papers supporting the claim
        contradicting_papers: Papers contradicting the claim

    Returns:
        Updated confidence calculation
    """
    if not supporting_papers and not contradicting_papers:
        return {
            "prior": prior,
            "updated_confidence": prior * 0.9,
            "confidence_delta": -prior * 0.1,
            "evidence_collected": {"supporting": 0, "contradicting": 0},
        }

    supporting_multipliers = [
        p.get("confidence_weight", 1.0) for p in supporting_papers
    ]

    contradicting_multipliers = [
        0.3 if p.get("evidence_strength", "moderate") == "strong" else 0.5
        for p in contradicting_papers
    ]

    avg_supporting = sum(supporting_multipliers) / len(supporting_multipliers) if supporting_multipliers else 1.0

    avg_contradicting = sum(contradicting_multipliers) / len(contradicting_multipliers) if contradicting_multipliers else 1.0

    posterior = prior * avg_supporting

    if contradicting_papers:
        posterior = posterior * avg_contradicting

    updated_confidence = clamp_confidence(posterior)
    confidence_delta = updated_confidence - prior

    return {
        "prior": prior,
        "updated_confidence": updated_confidence,
        "confidence_delta": confidence_delta,
        "evidence_collected": {
            "supporting": len(supporting_papers),
            "contradicting": len(contradicting_papers),
        },
        "avg_supporting_multiplier": avg_supporting,
        "avg_contradicting_multiplier": avg_contradicting,
    }


def clamp_confidence(value: float) -> float:
    """Clamp confidence to valid range [0.0, 1.0].

    Args:
        value: Raw confidence value

    Returns:
        Clamped value
    """
    return max(0.0, min(1.0, value))


def apply_quality_adjustments(
    base_multiplier: float,
    paper: dict[str, Any],
) -> float:
    """Apply paper quality adjustments to multiplier.

    Based on confidence_bayesian.md quality factors.

    Args:
        base_multiplier: Base likelihood multiplier
        paper: Paper metadata

    Returns:
        Adjusted multiplier
    """
    adjustments = 0.0

    year = paper.get("year")
    if year and (2024 - year) <= 2:
        adjustments += 0.1

    journal = paper.get("journal", "").lower()
    if any(j in journal for j in ["nature", "science", "cell"]):
        adjustments += 0.05

    return base_multiplier * (1 + adjustments)


def check_clarification_needed(
    updated_confidence: float,
    supporting_count: int,
    contradicting_count: int,
) -> tuple[bool, str]:
    """Check if claim needs user clarification.

    Based on confidence_bayesian.md thresholds.

    Args:
        updated_confidence: Calculated confidence
        supporting_count: Number of supporting papers
        contradicting_count: Number of contradicting papers

    Returns:
        (needs_clarification, reason)
    """
    if updated_confidence < 0.5 and contradicting_count > 0:
        return True, "Low confidence with contradicting evidence"

    if updated_confidence < 0.4 and supporting_count == 0:
        return True, "Very low confidence with no supporting evidence"

    return False, ""