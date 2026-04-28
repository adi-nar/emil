"""Layer 2 - Step Builder
Builds execution steps from selected approaches.
"""

from typing import Any


def build_execution_steps(
    claims: list[dict[str, Any]],
    selected_approaches: list[dict[str, Any]],
    user_data_context: dict[str, Any],
) -> list[dict[str, Any]]:
    """Build ordered execution steps from validated claims and approaches.

    Args:
        claims: Validated claims from Layer 1
        selected_approaches: Selected approaches for each claim
        user_data_context: User's data context

    Returns:
        Ordered list of execution steps
    """
    steps = []

    for i, (claim, approach) in enumerate(zip(claims, selected_approaches)):
        step = _build_single_step(
            claim=claim,
            approach=approach,
            user_data_context=user_data_context,
            step_index=i + 1
        )
        steps.append(step)

    steps = _order_steps_by_dependencies(steps)

    return steps


def _build_single_step(
    claim: dict[str, Any],
    approach: dict[str, Any],
    user_data_context: dict[str, Any],
    step_index: int,
) -> dict[str, Any]:
    """Build a single execution step.

    Args:
        claim: Validated claim
        approach: Selected approach
        user_data_context: User's data context
        step_index: Step number

    Returns:
        Step dictionary
    """
    claim_type = claim.get("claim_type", "finding")
    method = approach.get("method", "unknown")

    description = _generate_description(claim_type, method, claim)

    data_required = _identify_data_requirements(claim_type, user_data_context)

    relevance = _evaluate_relevance(claim, user_data_context)

    user_provided = _check_user_data_provided(data_required, user_data_context)

    return {
        "step_id": step_index,
        "claim_id": claim.get("claim_id", 0),
        "description": description,
        "parameters": approach.get("parameters", {}),
        "approach_type": approach.get("approach_type", "hybrid"),
        "source_papers": approach.get("pmids", []),
        "data_required": data_required,
        "user_data_provided": user_provided,
        "relevance_to_user_data": relevance,
        "method": method,
        "confidence": claim.get("updated_confidence", 0.5),
    }


def _generate_description(claim_type: str, method: str, claim: dict[str, Any]) -> str:
    """Generate human-readable step description.

    Args:
        claim_type: Type of claim
        method: Method name
        claim: Claim details

    Returns:
        Step description
    """
    claim_text = claim.get("text", "")

    descriptions = {
        "method_param": f"Execute {method} with parameters",
        "finding": f"Analyze {method} results",
        "comparison": f"Compare {method} approaches",
        "protocol_step": f"Add {method} step to pipeline",
    }

    base = descriptions.get(claim_type, f"Process with {method}")

    parameters = claim.get("parameter_consensus", {})
    if parameters:
        param_str = ", ".join(f"{k}={v.get('value', v)}" for k, v in list(parameters.items())[:2])
        return f"{base}: {param_str}"

    return base


def _identify_data_requirements(claim_type: str, user_data_context: dict[str, Any]) -> list[str]:
    """Identify what data is needed for this step.

    Args:
        claim_type: Type of claim
        user_data_context: User's data context

    Returns:
        List of required data
    """
    requirements = []
    user_format = user_data_context.get("detected_format", "")

    if claim_type == "method_param":
        requirements.append("parameter_values")
        if user_format not in ["anndata", "loom", "mu_data"]:
            requirements.append("gene_expression_matrix")

    elif claim_type == "finding":
        requirements.append("gene_expression_matrix")
        requirements.append("sample_metadata")

    elif claim_type == "comparison":
        requirements.append("multiple_datasets")

    elif claim_type == "protocol_step":
        if not user_format:
            requirements.append("input_data_format")
        requirements.append("sample_metadata")

    if "cell_type" not in user_data_context.get("sample_columns", []):
        requirements.append("cell_type_annotations")

    return list(set(requirements))


def _evaluate_relevance(claim: dict[str, Any], user_data_context: dict[str, Any]) -> str:
    """Evaluate relevance of this step to user's data.

    Args:
        claim: Validated claim
        user_data_context: User's data context

    Returns:
        Relevance description
    """
    claim_domain = claim.get("domain", "")
    user_domain = user_data_context.get("detected_domain", "")

    if claim_domain and user_domain and claim_domain.lower() == user_domain.lower():
        return f"High relevance - validated in {user_domain} domain"

    confidence = claim.get("updated_confidence", 0.5)
    if confidence >= 0.8:
        return "High confidence - validated by multiple papers"
    elif confidence >= 0.5:
        return "Medium confidence - limited validation"
    else:
        return "Low confidence - requires verification"


def _check_user_data_provided(requirements: list[str], user_data_context: dict[str, Any]) -> bool:
    """Check if user has provided required data.

    Args:
        requirements: Data requirements
        user_data_context: User's data context

    Returns:
        True if user has provided required data
    """
    user_format = user_data_context.get("detected_format")
    user_columns = user_data_context.get("sample_columns", [])

    for req in requirements:
        if req == "cell_type_annotations" and "cell_type" not in user_columns:
            return False
        if req == "gene_expression_matrix" and not user_format:
            return False

    return True


def _order_steps_by_dependencies(steps: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Order steps based on dependencies.

    Args:
        steps: Unsorted steps

    Returns:
        Ordered steps
    """
    step_order = {
        "normalization": 1,
        "batch_correct": 2,
        "feature_selection": 3,
        "dimensionality_reduction": 4,
        "clustering": 5,
        "annotation": 6,
        "marker_finding": 7,
        "visualization": 8,
    }

    def get_order(step):
        method = step.get("method", "").lower()
        for key, order in step_order.items():
            if key in method:
                return order
        return 99

    return sorted(steps, key=get_order)