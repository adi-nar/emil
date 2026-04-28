"""Layer 2 - Approach Selector
Selects best approach from consensus and validated papers.
"""

from typing import Any


def select_best_approach(
    claim: dict[str, Any],
    user_data_context: dict[str, Any],
) -> dict[str, Any]:
    """Select the best approach for a claim based on consensus and user data.

    Args:
        claim: Validated claim from Layer 1
        user_data_context: User's data context

    Returns:
        Selected approach with parameters and source
    """
    workflow_comparison = claim.get("workflow_comparison", {})
    approach_recommendation = claim.get("approach_recommendation", "")
    supporting_papers = claim.get("supporting_papers", [])
    method_consensus = claim.get("method_consensus")
    parameter_consensus = claim.get("parameter_consensus", {})

    if not workflow_comparison:
        return _select_fallback_approach(claim, user_data_context)

    best_approach = _find_consensus_approach(workflow_comparison)

    if not best_approach:
        best_approach = _find_highest_confidence_approach(workflow_comparison)

    approach_type = _determine_approach_type(
        best_approach,
        user_data_context,
        supporting_papers
    )

    return {
        "method": best_approach.get("method", "unknown"),
        "parameters": best_approach.get("parameters", {}),
        "pmids": best_approach.get("pmids", []),
        "confidence": best_approach.get("confidence", 0.5),
        "consensus": best_approach.get("consensus", False),
        "approach_type": approach_type,
        "source": "validator_consensus" if best_approach.get("consensus") else "validator_confidence",
    }


def _find_consensus_approach(workflow_comparison: dict[str, Any]) -> dict[str, Any]:
    """Find approach with consensus (3+ papers agreeing).

    Args:
        workflow_comparison: Workflow comparison from claim

    Returns:
        Approach with consensus or empty dict
    """
    for method, details in workflow_comparison.items():
        if details.get("consensus", False):
            return {
                "method": method,
                "parameters": details.get("parameters", {}),
                "pmids": details.get("pmids", []),
                "confidence": details.get("confidence", 0.5),
                "consensus": True,
            }

    return {}


def _find_highest_confidence_approach(workflow_comparison: dict[str, Any]) -> dict[str, Any]:
    """Find approach with highest confidence when no consensus.

    Args:
        workflow_comparison: Workflow comparison from claim

    Returns:
        Approach with highest confidence
    """
    if not workflow_comparison:
        return {}

    best = max(
        workflow_comparison.items(),
        key=lambda x: x[1].get("confidence", 0)
    )

    return {
        "method": best[0],
        "parameters": best[1].get("parameters", {}),
        "pmids": best[1].get("pmids", []),
        "confidence": best[1].get("confidence", 0),
        "consensus": best[1].get("consensus", False),
    }


def _determine_approach_type(
    approach: dict[str, Any],
    user_data_context: dict[str, Any],
    supporting_papers: list[dict],
) -> str:
    """Determine approach type: tool, code, or hybrid.

    Args:
        approach: Selected approach
        user_data_context: User's data context
        supporting_papers: Supporting papers

    Returns:
        Approach type string
    """
    method = approach.get("method", "").lower()
    matched_tools = user_data_context.get("matched_tools", [])

    if any(tool.lower().replace("_", " ") in method for tool in matched_tools):
        return "tool"

    if len(supporting_papers) >= 3 and approach.get("consensus"):
        return "hybrid"

    return "hybrid"


def _select_fallback_approach(claim: dict[str, Any], user_data_context: dict[str, Any]) -> dict[str, Any]:
    """Select fallback approach when no workflow comparison available.

    Args:
        claim: Validated claim
        user_data_context: User's data context

    Returns:
        Fallback approach
    """
    claim_type = claim.get("claim_type", "finding")
    matched_tools = user_data_context.get("matched_tools", [])

    return {
        "method": "standard_pipeline",
        "parameters": {},
        "pmids": [],
        "confidence": 0.3,
        "consensus": False,
        "approach_type": "hybrid" if matched_tools else "code",
        "source": "fallback",
    }


def rank_approaches(
    workflow_comparison: dict[str, Any],
    user_data_context: dict[str, Any],
) -> list[dict[str, Any]]:
    """Rank all approaches by suitability for user's data.

    Args:
        workflow_comparison: All approaches
        user_data_context: User's data context

    Returns:
        Ranked list of approaches
    """
    approaches = []

    for method, details in workflow_comparison.items():
        score = 0

        if details.get("consensus"):
            score += 3

        score += details.get("confidence", 0) * 2

        user_domain = user_data_context.get("detected_domain", "")

        approaches.append({
            "method": method,
            "parameters": details.get("parameters", {}),
            "pmids": details.get("pmids", []),
            "confidence": details.get("confidence", 0),
            "consensus": details.get("consensus", False),
            "score": score,
        })

    return sorted(approaches, key=lambda x: x["score"], reverse=True)