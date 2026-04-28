from typing import Any


def detect_contradictions(
    supporting_papers: list[dict[str, Any]],
    claim: dict[str, Any],
) -> list[dict[str, Any]]:
    """Detect contradictions between papers and claims.

    Based on config/validator/workflow_extraction.md - Flag Contradictions

    Args:
        supporting_papers: Papers that supposedly support the claim
        claim: Original claim from Layer 0

    Returns:
        List of detected contradictions
    """
    contradictions = []

    claim_type = claim.get("claim_type", "")
    claim_params = claim.get("entities", {}).get("parameters", {})
    claim_methods = claim.get("entities", {}).get("methods", [])

    for paper in supporting_papers:
        workflow = paper.get("workflow", {})
        paper_params = workflow.get("parameters", {})
        paper_tools = workflow.get("tools_used", [])

        if claim_type == "method_param" and claim_methods:
            for method in claim_methods:
                if paper_tools and method.lower() not in [t.lower() for t in paper_tools]:
                    contradictions.append({
                        "type": "method_mismatch",
                        "claim_method": method,
                        "paper_tools": paper_tools,
                        "pmid": paper.get("pmid"),
                        "reason": f"Paper uses different method than claim",
                    })

        if claim_type == "comparison":
            claim_text = claim.get("text", "").lower()
            findings = paper.get("findings", "").lower()

            for method in claim_methods:
                if method in claim_text and method not in findings:
                    contradictions.append({
                        "type": "comparison_not_found",
                        "expected_comparison": claim_text,
                        "paper_findings": findings,
                        "pmid": paper.get("pmid"),
                        "reason": "Paper does not show this comparison",
                    })

    return contradictions


def assess_contradiction_strength(
    contradiction: dict[str, Any],
) -> str:
    """Assess the strength of a contradiction.

    Args:
        contradiction: Contradiction details

    Returns:
        "strong" or "partial"
    """
    contradiction_type = contradiction.get("type", "")

    if contradiction_type in ["method_mismatch", "comparison_not_found"]:
        return "strong"

    return "partial"


def create_contradiction_report(
    contradictions: list[dict[str, Any]],
) -> dict[str, Any]:
    """Create a summary report of contradictions.

    Args:
        contradictions: List of contradictions

    Returns:
        Summary report
    """
    if not contradictions:
        return {
            "has_contradictions": False,
            "count": 0,
            "report": "No contradictions detected",
        }

    strong_count = sum(
        1 for c in contradictions if assess_contradiction_strength(c) == "strong"
    )

    return {
        "has_contradictions": True,
        "count": len(contradictions),
        "strong_count": strong_count,
        "partial_count": len(contradictions) - strong_count,
        "report": f"Found {len(contradictions)} contradictions ({strong_count} strong)",
    }