"""Layer 2 - Feasibility Evaluator
Evaluates overall feasibility of the execution plan based on user's data.
"""

from typing import Any


FEASIBILITY_THRESHOLDS = {
    "high": 0.8,
    "medium": 0.5,
    "low": 0.0,
}


DATA_REQUIREMENT_WEIGHTS = {
    "gene_expression_matrix": 3.0,
    "cell_type_annotations": 2.5,
    "sample_metadata": 2.0,
    "parameter_values": 1.5,
    "multiple_datasets": 2.0,
    "input_data_format": 1.0,
    "domain_expertise": 1.5,
}


def evaluate_feasibility(
    steps: list[dict[str, Any]],
    user_data_context: dict[str, Any],
    missing_data: list[str],
) -> dict[str, Any]:
    """Evaluate feasibility of the plan based on user's data.

    Args:
        steps: Execution steps
        user_data_context: User's data context
        missing_data: Missing data items

    Returns:
        Feasibility evaluation
    """
    score = 1.0

    score -= _penalty_for_missing_data(missing_data)

    score -= _penalty_for_no_user_data(user_data_context)

    score -= _penalty_for_uncertain_approaches(steps)

    score -= _penalty_for_data_format_mismatch(steps, user_data_context)

    feasibility = _score_to_feasibility(score)

    return {
        "overall_feasibility": feasibility,
        "feasibility_score": max(0.0, min(1.0, score)),
        "missing_data_impact": _calculate_missing_impact(missing_data),
        "step_feasibility": [_evaluate_step_feasibility(step, user_data_context) for step in steps],
        "recommendations": _generate_recommendations(feasibility, missing_data, steps),
    }


def _penalty_for_missing_data(missing_data: list[str]) -> float:
    """Calculate penalty for missing data.

    Args:
        missing_data: List of missing data items

    Returns:
        Penalty score
    """
    if not missing_data:
        return 0.0

    total_weight = sum(DATA_REQUIREMENT_WEIGHTS.get(item, 1.0) for item in missing_data)

    return min(0.6, total_weight * 0.1)


def _penalty_for_no_user_data(user_data_context: dict[str, Any]) -> float:
    """Calculate penalty when user provides no data.

    Args:
        user_data_context: User's data context

    Returns:
        Penalty score
    """
    if user_data_context.get("detected_format"):
        return 0.0

    return 0.3


def _penalty_for_uncertain_approaches(steps: list[dict[str, Any]]) -> float:
    """Calculate penalty for low-confidence approaches.

    Args:
        steps: Execution steps

    Returns:
        Penalty score
    """
    low_confidence_count = sum(
        1 for step in steps
        if step.get("confidence", 0.5) < 0.5
    )

    if not steps:
        return 0.0

    ratio = low_confidence_count / len(steps)

    return ratio * 0.3


def _penalty_for_data_format_mismatch(
    steps: list[dict[str, Any]],
    user_data_context: dict[str, Any],
) -> float:
    """Calculate penalty for format incompatibility.

    Args:
        steps: Execution steps
        user_data_context: User's data context

    Returns:
        Penalty score
    """
    user_format = user_data_context.get("detected_format", "")
    matched_tools = user_data_context.get("matched_tools", [])

    if not user_format or not matched_tools:
        return 0.2

    incompatible_steps = 0

    for step in steps:
        approach_type = step.get("approach_type", "hybrid")
        method = step.get("method", "")

        if approach_type == "tool":
            tool_match = any(tool.lower().replace("_", " ") in method.lower() for tool in matched_tools)
            if not tool_match:
                incompatible_steps += 1

    if not steps:
        return 0.0

    ratio = incompatible_steps / len(steps)

    return ratio * 0.2


def _score_to_feasibility(score: float) -> str:
    """Convert score to feasibility level.

    Args:
        score: Feasibility score

    Returns:
        Feasibility level
    """
    if score >= FEASIBILITY_THRESHOLDS["high"]:
        return "high"
    elif score >= FEASIBILITY_THRESHOLDS["medium"]:
        return "medium"
    else:
        return "low"


def _calculate_missing_impact(missing_data: list[str]) -> dict[str, Any]:
    """Calculate impact of missing data.

    Args:
        missing_data: Missing data items

    Returns:
        Impact dictionary
    """
    if not missing_data:
        return {"level": "none", "blocked_steps": 0}

    total_weight = sum(DATA_REQUIREMENT_WEIGHTS.get(item, 1.0) for item in missing_data)

    if total_weight >= 5.0:
        level = "critical"
    elif total_weight >= 3.0:
        level = "moderate"
    else:
        level = "minor"

    return {
        "level": level,
        "total_weight": total_weight,
        "items": missing_data,
    }


def _evaluate_step_feasibility(step: dict[str, Any], user_data_context: dict[str, Any]) -> dict[str, Any]:
    """Evaluate feasibility of individual step.

    Args:
        step: Execution step
        user_data_context: User's data context

    Returns:
        Step feasibility
    """
    data_required = step.get("data_required", [])
    user_provided = step.get("user_data_provided", False)
    confidence = step.get("confidence", 0.5)

    has_required = all(
        _check_data_available(req, user_data_context)
        for req in data_required
    )

    if has_required and confidence >= 0.7:
        feasibility = "high"
    elif has_required or user_provided:
        feasibility = "medium"
    else:
        feasibility = "low"

    return {
        "step_id": step.get("step_id"),
        "method": step.get("method"),
        "feasibility": feasibility,
        "blockers": _identify_blockers(step, user_data_context),
    }


def _check_data_available(requirement: str, user_data_context: dict[str, Any]) -> bool:
    """Check if a data requirement is available.

    Args:
        requirement: Data requirement
        user_data_context: User's data context

    Returns:
        True if available
    """
    user_format = user_data_context.get("detected_format")
    user_columns = user_data_context.get("sample_columns", [])

    mapping = {
        "gene_expression_matrix": bool(user_format),
        "cell_type_annotations": "cell_type" in user_columns,
        "sample_metadata": bool(user_columns),
        "parameter_values": True,
        "multiple_datasets": user_data_context.get("has_multiple_datasets", False),
        "input_data_format": bool(user_format),
    }

    return mapping.get(requirement, False)


def _identify_blockers(step: dict[str, Any], user_data_context: dict[str, Any]) -> list[str]:
    """Identify what blocks this step.

    Args:
        step: Execution step
        user_data_context: User's data context

    Returns:
        List of blockers
    """
    blockers = []

    data_required = step.get("data_required", [])

    for req in data_required:
        if not _check_data_available(req, user_data_context):
            blockers.append(req)

    if step.get("confidence", 0.5) < 0.4:
        blockers.append("low_confidence")

    return blockers


def _generate_recommendations(feasibility: str, missing_data: list[str], steps: list[dict[str, Any]]) -> list[str]:
    """Generate recommendations based on feasibility evaluation.

    Args:
        feasibility: Feasibility level
        missing_data: Missing data items
        steps: Execution steps

    Returns:
        List of recommendations
    """
    recommendations = []

    if feasibility == "low":
        recommendations.append("Consider providing sample metadata to improve feasibility")

    if "cell_type_annotations" in missing_data:
        recommendations.append("Cell type annotations required for accurate clustering")

    if "gene_expression_matrix" in missing_data:
        recommendations.append("Gene expression matrix needed - current format may not be compatible")

    low_conf_steps = [s for s in steps if s.get("confidence", 0.5) < 0.5]
    if low_conf_steps:
        recommendations.append(f"{len(low_conf_steps)} steps have low confidence - consider manual review")

    if not recommendations:
        recommendations.append("Plan is ready for execution with available data")

    return recommendations