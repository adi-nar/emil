from typing import Any

from .input_parser import parse_layer0_output
from .user_data.user_data_context_builder import UserDataContextBuilder
from .search.orchestrator import SearchOrchestrator
from .strategies.validation_orchestrator import ValidationOrchestrator
from .confidence_calculator import calculate_confidence_update, check_clarification_needed
from .consensus_finder import find_consensus, find_approach_recommendation
from .contradiction_detector import detect_contradictions, create_contradiction_report
from .output_formatter import format_for_layer2


class Layer1Validator:
    """Main orchestrator for Layer 1 (Validator).

    Based on ARCHITECTURE.md - Layer 1: VALIDATOR (Meta-Analysis Engine)
    """

    def __init__(self, llm=None, tool_registry_path: str | None = None):
        """Initialize the validator.

        Args:
            llm: LLM model for processing
            tool_registry_path: Path to tool registry
        """
        self.llm = llm
        self.user_data_builder = UserDataContextBuilder(llm, tool_registry_path)
        self.search_orchestrator = SearchOrchestrator()
        self.validation_orchestrator = ValidationOrchestrator()

    def run(
        self,
        layer0_output: dict[str, Any],
        user_file_path: str | None = None,
        user_specified_domain: str | None = None,
    ) -> dict[str, Any]:
        """Run complete Layer 1 validation.

        Args:
            layer0_output: Output from Layer 0 (Preprocessor)
            user_file_path: Optional path to user data file
            user_specified_domain: Optional user-specified domain

        Returns:
            Validated output for Layer 2 (Planner)
        """
        parsed_input = parse_layer0_output(layer0_output)
        claims = parsed_input.get("claims", [])

        user_context = self.user_data_builder.build_context(
            file_path=user_file_path,
            user_specified_domain=user_specified_domain,
        )

        search_results = []
        for claim in claims:
            result = self.search_orchestrator.search_all(claim, user_context)
            search_results.append(result)

        validation_results = []
        for i, claim in enumerate(claims):
            search_result = search_results[i] if i < len(search_results) else {}

            supporting_papers = self._extract_papers(search_result, "supporting")
            contradicting_papers = self._extract_papers(search_result, "contradicting")

            supporting_papers = self._enrich_with_workflow(supporting_papers)

            consensus = find_consensus(supporting_papers)

            validation_result = self.validation_orchestrator.validate_single(
                claim, search_result.get("search_results", {})
            )

            confidence_result = calculate_confidence_update(
                claim.get("initial_confidence", 0.5),
                supporting_papers,
                contradicting_papers,
            )

            needs_clarification, clarification_reason = check_clarification_needed(
                confidence_result["updated_confidence"],
                len(supporting_papers),
                len(contradicting_papers),
            )

            approach_recommendation = find_approach_recommendation(consensus)

            validation_result["updated_confidence"] = confidence_result["updated_confidence"]
            validation_result["confidence_delta"] = confidence_result["confidence_delta"]
            validation_result["approach_recommendation"] = approach_recommendation
            validation_result["workflow_comparison"] = [consensus]
            validation_result["dataset_specific_notes"] = ""
            validation_result["needs_clarification"] = needs_clarification
            validation_result["clarification_reason"] = clarification_reason

            validation_results.append(validation_result)

        output = format_for_layer2(validation_results, user_context)

        return output

    def _extract_papers(self, search_result: dict[str, Any], ptype: str) -> list[dict[str, Any]]:
        """Extract papers from search results."""
        papers = []
        search_results = search_result.get("search_results", {})

        for method, result in search_results.items():
            for paper in result.get("papers", []):
                paper["source_method"] = method
                papers.append(paper)

        return papers

    def _enrich_with_workflow(self, papers: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Enrich papers with workflow extraction."""
        return papers


def run_validator(layer0_output: dict, user_data: dict | None = None) -> dict:
    """Convenience function to run validator."""
    validator = Layer1Validator()

    file_path = user_data.get("file_path") if user_data else None
    domain = user_data.get("domain") if user_data else None

    return validator.run(layer0_output, file_path, domain)


if __name__ == "__main__":
    import json

    test_layer0 = {
        "query": "Test query",
        "claims": [
            {
                "id": 0,
                "text": "Use BBKNN with n_pcs=20",
                "claim_type": "method_param",
                "entities": {"methods": ["BBKNN"], "parameters": {"n_pcs": 20}},
                "initial_confidence": 0.7,
                "pmids": ["12345"]
            }
        ],
        "images": [],
        "hardware_context": {}
    }

    result = run_validator(test_layer0, {"domain": "genomics"})
    print(json.dumps(result, indent=2))