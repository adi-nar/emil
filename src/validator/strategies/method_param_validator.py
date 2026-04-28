from typing import Any


def _coerce_compare(value1: Any, value2: Any) -> bool:
    """Compare two values with type coercion.
    
    Handles cases where paper_params might have int (20) but claim has string ("20").
    """
    if value1 == value2:
        return True
    
    try:
        if isinstance(value1, (int, float)) and isinstance(value2, str):
            return float(value1) == float(value2)
        if isinstance(value2, (int, float)) and isinstance(value1, str):
            return float(value1) == float(value2)
    except (ValueError, TypeError):
        pass
    
    try:
        return str(value1).strip().lower() == str(value2).strip().lower()
    except:
        pass
    
    return False


def validate_method_param(
    claim: dict[str, Any],
    supporting_papers: list[dict[str, Any]],
    contradicting_papers: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Validate a method_param claim.

    Based on config/validator/strategies/validation_matrix.md

    Args:
        claim: method_param claim from Layer 0
        supporting_papers: Papers that support this claim
        contradicting_papers: Papers that contradict this claim

    Returns:
        Validation result
    """
    if contradicting_papers is None:
        contradicting_papers = []

    claim_params = claim.get("entities", {}).get("parameters", {})
    claim_methods = claim.get("entities", {}).get("methods", [])

    matched_papers = []
    parameter_matches = []

    for paper in supporting_papers:
        workflow = paper.get("workflow", {})
        paper_params = workflow.get("parameters", {})
        paper_tools = workflow.get("tools_used", [])

        has_method_match = any(tool in paper_tools for tool in claim_methods)

        if has_method_match:
            param_match = {}
            for param, value in claim_params.items():
                if param in paper_params and _coerce_compare(paper_params[param], value):
                    param_match[param] = {"expected": value, "found": value, "exact": True}
                elif param in paper_params:
                    param_match[param] = {"expected": value, "found": paper_params[param], "exact": False}

            matched_papers.append(paper)
            parameter_matches.append(param_match)

    exact_matches = sum(1 for m in parameter_matches if any(v.get("exact") for v in m.values()))
    similar_matches = len(parameter_matches) - exact_matches

    confidence_impact = 0.0
    if exact_matches >= 3:
        confidence_impact = 0.3
    elif exact_matches >= 2:
        confidence_impact = 0.25
    elif exact_matches == 1:
        confidence_impact = 0.2
    elif similar_matches >= 2:
        confidence_impact = 0.15
    elif similar_matches == 1:
        confidence_impact = 0.1
    else:
        confidence_impact = -0.1

    return {
        "claim_id": claim.get("id"),
        "validation_type": "method_param",
        "claim_type": "method_param",
        "parameter_match": "exact" if exact_matches > 0 else ("similar" if similar_matches > 0 else "none"),
        "supporting_papers": matched_papers,
        "contradicting_papers": contradicting_papers,
        "parameter_matches": parameter_matches,
        "confidence_impact": confidence_impact,
        "recommendation": _generate_recommendation(claim_methods, exact_matches, similar_matches),
    }


def _generate_recommendation(methods: list, exact: int, similar: int) -> str:
    """Generate approach recommendation."""
    if not methods:
        return "Use method from supporting papers"

    method = methods[0]

    if exact >= 2:
        return f"Use {method} with parameters from {exact} papers"
    elif exact == 1:
        return f"Use {method} with parameters from supporting paper"
    elif similar >= 1:
        return f"Use {method} with tuning needed (similar params found)"
    else:
        return f"Use {method} (no specific parameters found)"