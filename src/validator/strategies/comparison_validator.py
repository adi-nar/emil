from typing import Any


def validate_comparison(
    claim: dict[str, Any],
    supporting_papers: list[dict[str, Any]],
    contradicting_papers: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Validate a comparison claim.

    Based on config/validator/strategies/validation_matrix.md

    Args:
        claim: comparison claim from Layer 0
        supporting_papers: Papers that support this claim
        contradicting_papers: Papers that contradict this claim

    Returns:
        Validation result
    """
    if contradicting_papers is None:
        contradicting_papers = []

    claim_text = claim.get("text", "").lower()
    methods = _extract_methods_from_claim(claim_text)

    verifying_papers = []
    for paper in supporting_papers:
        findings = paper.get("findings", "").lower()
        paper_tools = paper.get("workflow", {}).get("tools_used", [])

        has_comparison = _check_comparison(methods, findings, paper_tools)

        if has_comparison:
            verifying_papers.append(paper)

    comparison_count = len(verifying_papers)

    confidence_impact = 0.0
    if comparison_count >= 3:
        confidence_impact = 0.3
    elif comparison_count == 2:
        confidence_impact = 0.25
    elif comparison_count == 1:
        confidence_impact = 0.15
    elif len(supporting_papers) > 0:
        confidence_impact = -0.2
    else:
        confidence_impact = -0.4

    return {
        "claim_id": claim.get("id"),
        "validation_type": "comparison",
        "claim_type": "comparison",
        "methods_compared": methods,
        "comparison_found": comparison_count > 0,
        "supporting_papers": verifying_papers,
        "contradicting_papers": contradicting_papers,
        "comparison_count": comparison_count,
        "confidence_impact": confidence_impact,
        "recommendation": _generate_recommendation(methods, comparison_count),
    }


def _extract_methods_from_claim(claim_text: str) -> list[str]:
    """Extract methods being compared from claim text."""
    method_keywords = ["bbknn", "harmony", "seurat", "scanpy", "cca", "rpca", "combat", "limma"]

    methods = []
    for keyword in method_keywords:
        if keyword in claim_text:
            methods.append(keyword)

    return methods


def _check_comparison(methods: list[str], findings: str, paper_tools: list[str]) -> bool:
    """Check if paper provides the comparison."""
    if not methods:
        return False

    tools_lower = [t.lower() for t in paper_tools]

    for method in methods:
        if method in tools_lower:
            return True

    return False


def _generate_recommendation(methods: list[str], comparison_count: int) -> str:
    """Generate approach recommendation."""
    if not methods:
        return "Multiple approaches may be needed"

    method_str = " vs ".join(methods[:2]) if methods else "methods"

    if comparison_count >= 2:
        return f"Use {method_str} - comparison validated by papers"
    elif comparison_count == 1:
        return f"Use {method_str} - comparison found in one paper"
    else:
        return f"Compare {method_str} - validation needed"