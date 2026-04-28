from typing import Any


def validate_finding(
    claim: dict[str, Any],
    supporting_papers: list[dict[str, Any]],
    contradicting_papers: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Validate a finding claim.

    Based on config/validator/strategies/validation_matrix.md

    Args:
        claim: finding claim from Layer 0
        supporting_papers: Papers that support this claim
        contradicting_papers: Papers that contradict this claim

    Returns:
        Validation result
    """
    if contradicting_papers is None:
        contradicting_papers = []

    claim_text = claim.get("text", "").lower()
    claim_entities = claim.get("entities", {})

    corroborating_papers = []
    for paper in supporting_papers:
        findings = paper.get("findings", "").lower()
        paper_entities = paper.get("workflow", {}).get("dataset_info", {})

        has_corroboration = _check_corroboration(claim_text, findings, claim_entities, paper_entities)

        if has_corroboration:
            corroborating_papers.append(paper)

    corroboration_count = len(corroborating_papers)

    confidence_impact = 0.0
    if corroboration_count >= 3:
        confidence_impact = 0.3
    elif corroboration_count == 2:
        confidence_impact = 0.25
    elif corroboration_count == 1:
        confidence_impact = 0.15
    elif len(supporting_papers) > 0:
        confidence_impact = -0.1
    else:
        confidence_impact = -0.3

    return {
        "claim_id": claim.get("id"),
        "validation_type": "finding",
        "claim_type": "finding",
        "finding_corroborated": corroboration_count > 0,
        "supporting_papers": corroborating_papers,
        "contradicting_papers": contradicting_papers,
        "corroboration_count": corroboration_count,
        "confidence_impact": confidence_impact,
        "recommendation": _generate_recommendation(corroboration_count),
    }


def _check_corroboration(
    claim_text: str,
    findings: str,
    claim_entities: dict,
    paper_entities: dict,
) -> bool:
    """Check if a paper corroborates the finding."""
    keywords = claim_text.split()

    for keyword in keywords:
        if len(keyword) > 3 and keyword in findings:
            return True

    return False


def _generate_recommendation(corroboration_count: int) -> str:
    """Generate approach recommendation."""
    if corroboration_count >= 3:
        return "Strong finding - corroborated by multiple papers"
    elif corroboration_count >= 1:
        return "Finding supported - use tool-based analysis"
    else:
        return "Finding needs verification - proceed with caution"