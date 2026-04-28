from typing import Any


def format_for_layer2(
    validation_results: list[dict[str, Any]],
    user_data_context: dict[str, Any],
) -> dict[str, Any]:
    """Format Layer 1 output for Layer 2 (Planner).

    Args:
        validation_results: List of validation results per claim
        user_data_context: User data inspection results

    Returns:
        Formatted output for Layer 2
    """
    formatted = {
        "user_data_context": user_data_context,
        "validated_claims": [],
    }

    for result in validation_results:
        formatted["validated_claims"].append({
            "claim_id": result.get("claim_id"),
            "updated_confidence": result.get("updated_confidence"),
            "claim_type": result.get("claim_type"),
            "supporting_papers": result.get("supporting_papers", []),
            "contradicting_papers": result.get("contradicting_papers", []),
            "approach_recommendation": result.get("approach_recommendation"),
            "workflow_comparison": result.get("workflow_comparison", []),
            "dataset_specific_notes": result.get("dataset_specific_notes", ""),
            "needs_clarification": result.get("needs_clarification", False),
            "clarification_reason": result.get("clarification_reason"),
        })

    return formatted


def format_claim_validation(
    claim: dict[str, Any],
    validation_result: dict[str, Any],
) -> dict[str, Any]:
    """Format a single claim validation result.

    Args:
        claim: Original claim from Layer 0
        validation_result: Validation result from Layer 1

    Returns:
        Formatted claim validation
    """
    return {
        "id": claim.get("id"),
        "text": claim.get("text"),
        "claim_type": claim.get("claim_type"),
        "initial_confidence": claim.get("initial_confidence"),
        "updated_confidence": validation_result.get("updated_confidence"),
        "confidence_delta": validation_result.get("updated_confidence", 0) - claim.get("initial_confidence", 0.5),
        "supporting_papers_count": len(validation_result.get("supporting_papers", [])),
        "contradicting_papers_count": len(validation_result.get("contradicting_papers", [])),
        "approach_recommendation": validation_result.get("approach_recommendation"),
        "needs_clarification": validation_result.get("needs_clarification", False),
    }


def create_workflow_summary(
    validation_results: list[dict[str, Any]],
) -> dict[str, Any]:
    """Create a summary of all workflows across papers.

    Args:
        validation_results: List of validation results

    Returns:
        Workflow summary
    """
    all_approaches = []
    all_tools = []
    all_parameters = []

    for result in validation_results:
        for paper in result.get("supporting_papers", []):
            workflow = paper.get("workflow", {})
            if workflow.get("tools_used"):
                all_tools.extend(workflow["tools_used"])
            if workflow.get("parameters"):
                all_parameters.append(workflow["parameters"])

        if result.get("approach_recommendation"):
            all_approaches.append(result["approach_recommendation"])

    return {
        "total_claims_validated": len(validation_results),
        "unique_approaches": len(set(all_approaches)),
        "tools_identified": list(set(all_tools)),
        "parameters_aggregated": all_parameters,
    }


def format_error_response(
    error_message: str,
    claim_id: int | None = None,
) -> dict[str, Any]:
    """Format an error response.

    Args:
        error_message: Description of the error
        claim_id: Optional claim ID that caused the error

    Returns:
        Error response dictionary
    """
    return {
        "error": error_message,
        "claim_id": claim_id,
        "status": "failed",
    }


def extract_approach_recommendation(
    supporting_papers: list[dict[str, Any]],
) -> str:
    """Extract an approach recommendation from supporting papers.

    Args:
        supporting_papers: List of supporting paper results

    Returns:
        Recommendation string
    """
    if not supporting_papers:
        return "No supporting papers found"

    if len(supporting_papers) == 1:
        paper = supporting_papers[0]
        workflow = paper.get("workflow", {})
        tools = workflow.get("tools_used", [])
        params = workflow.get("parameters", {})
        if tools and params:
            return f"Use {tools[0]} with parameters: {params}"
        elif tools:
            return f"Use {tools[0]}"
        return "Use approach from supporting paper"

    tools_counts = {}
    for paper in supporting_papers:
        workflow = paper.get("workflow", {})
        for tool in workflow.get("tools_used", []):
            tools_counts[tool] = tools_counts.get(tool, 0) + 1

    if tools_counts:
        top_tool = max(tools_counts.items(), key=lambda x: x[1])
        return f"Use {top_tool[0]} ({top_tool[1]} papers agree)"

    return "Multiple approaches found - review supporting papers"