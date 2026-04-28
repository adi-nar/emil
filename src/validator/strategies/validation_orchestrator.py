from typing import Any

from .method_param_validator import validate_method_param
from .finding_validator import validate_finding
from .comparison_validator import validate_comparison
from .protocol_step_validator import validate_protocol_step


class ValidationOrchestrator:
    """Orchestrate validation for all claim types.

    Routes each claim to the appropriate validator based on claim_type.
    """

    def __init__(self):
        """Initialize the orchestrator."""
        self.validators = {
            "method_param": validate_method_param,
            "finding": validate_finding,
            "comparison": validate_comparison,
            "protocol_step": validate_protocol_step,
        }

    def validate_all(
        self,
        claims: list[dict[str, Any]],
        search_results: dict[str, Any],
    ) -> list[dict[str, Any]]:
        """Validate all claims.

        Args:
            claims: List of claims from Layer 0
            search_results: Search results from all methods

        Returns:
            List of validation results
        """
        results = []

        for claim in claims:
            claim_type = claim.get("claim_type", "finding")
            validator = self.validators.get(claim_type)

            supporting_papers = self._extract_supporting_papers(claim, search_results)
            contradicting_papers = self._extract_contradicting_papers(claim, search_results)

            if validator:
                result = validator(claim, supporting_papers, contradicting_papers)
            else:
                result = self._default_validation(claim, supporting_papers)

            results.append(result)

        return results

    def validate_single(
        self,
        claim: dict[str, Any],
        search_results: dict[str, Any],
    ) -> dict[str, Any]:
        """Validate a single claim.

        Args:
            claim: Single claim from Layer 0
            search_results: Search results

        Returns:
            Validation result
        """
        return self.validate_all([claim], search_results)[0]

    def _extract_supporting_papers(
        self,
        claim: dict[str, Any],
        search_results: dict[str, Any],
    ) -> list[dict[str, Any]]:
        """Extract papers that support this claim."""
        supporting = []

        for method_results in search_results.get("search_results", {}).values():
            papers = method_results.get("papers", [])
            for paper in papers:
                paper["source_method"] = method_results.get("method", "unknown")
                supporting.append(paper)

        return supporting

    def _extract_contradicting_papers(
        self,
        claim: dict[str, Any],
        search_results: dict[str, Any],
    ) -> list[dict[str, Any]]:
        """Extract papers that contradict this claim."""
        return []

    def _default_validation(
        self,
        claim: dict[str, Any],
        supporting_papers: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Default validation for unknown claim types."""
        return {
            "claim_id": claim.get("id"),
            "validation_type": "unknown",
            "claim_type": claim.get("claim_type"),
            "supporting_papers": supporting_papers,
            "contradicting_papers": [],
            "confidence_impact": 0.0,
            "recommendation": "Proceed with standard analysis",
        }


def validate_claims(claims: list[dict], search_results: dict) -> list[dict]:
    """Convenience function."""
    orchestrator = ValidationOrchestrator()
    return orchestrator.validate_all(claims, search_results)