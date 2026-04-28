"""Layer 2 - Input Parser
Parses output from Layer 1 (Validator) for Planner.
"""

from typing import Any


def parse_validator_output(validator_output: dict[str, Any]) -> dict[str, Any]:
    """Parse and validate output from Layer 1 Validator.

    Args:
        validator_output: Raw output from Layer 1

    Returns:
        Parsed input for Planner
    """
    validated_claims = validator_output.get("validated_claims", [])

    if not validated_claims:
        return {
            "validated_claims": [],
            "user_data_context": {},
            "workflow_comparisons": {},
        }

    user_data_context = _extract_user_data_context(validator_output)

    return {
        "validated_claims": _parse_validated_claims(validated_claims),
        "user_data_context": user_data_context,
        "workflow_comparisons": _extract_workflow_comparisons(validated_claims),
    }


def _parse_validated_claims(claims: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Parse validated claims from Layer 1.

    Args:
        claims: List of validated claims

    Returns:
        Parsed claims
    """
    parsed_claims = []

    for claim in claims:
        parsed_claim = {
            "claim_id": claim.get("claim_id", 0),
            "text": claim.get("text", ""),
            "claim_type": claim.get("claim_type", "finding"),
            "updated_confidence": claim.get("updated_confidence", 0.5),
            "approach_recommendation": claim.get("approach_recommendation", ""),
            "workflow_comparison": claim.get("workflow_comparison", {}),
            "supporting_papers": claim.get("supporting_papers", []),
            "contradicting_papers": claim.get("contradicting_papers", []),
            "parameter_consensus": claim.get("parameter_consensus", {}),
            "method_consensus": claim.get("method_consensus", None),
            "dataset_specific_notes": claim.get("dataset_specific_notes", ""),
        }
        parsed_claims.append(parsed_claim)

    return parsed_claims


def _extract_user_data_context(validator_output: dict[str, Any]) -> dict[str, Any]:
    """Extract user data context from validator output.

    Args:
        validator_output: Layer 1 output

    Returns:
        User data context
    """
    return validator_output.get("user_data_context", {})


def _extract_workflow_comparisons(claims: list[dict[str, Any]]) -> dict[str, Any]:
    """Extract workflow comparisons from all claims.

    Args:
        claims: List of validated claims

    Returns:
        Combined workflow comparisons
    """
    comparisons = {}

    for claim in claims:
        claim_id = claim.get("claim_id", 0)
        workflow_comp = claim.get("workflow_comparison", {})

        if workflow_comp:
            comparisons[f"claim_{claim_id}"] = workflow_comp

    return comparisons


def get_claim_with_highest_confidence(claims: list[dict[str, Any]]) -> dict[str, Any]:
    """Get the claim with highest confidence score.

    Args:
        claims: List of validated claims

    Returns:
        Claim with highest confidence
    """
    if not claims:
        return {}

    return max(claims, key=lambda c: c.get("updated_confidence", 0))


def get_claims_by_type(claims: list[dict[str, Any]], claim_type: str) -> list[dict[str, Any]]:
    """Filter claims by type.

    Args:
        claims: List of validated claims
        claim_type: Type to filter by

    Returns:
        Filtered claims
    """
    return [c for c in claims if c.get("claim_type") == claim_type]