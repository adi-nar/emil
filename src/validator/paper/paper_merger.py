from typing import Any


class PaperMerger:
    """Merge outputs from PaperTaskExtractor and AdditionalInfoExtractor.

    Combines:
    - PaperTaskExtractor: tasks, databases, software
    - AdditionalInfoExtractor: metadata, methodology, parameters, workflow_steps, dataset_info, findings, relevance
    """

    def merge(
        self,
        original_output: dict[str, list[dict[str, Any]]],
        additional_output: dict[str, Any],
    ) -> dict[str, Any]:
        """Merge both extraction outputs into a single comprehensive result.

        Args:
            original_output: Output from PaperTaskExtractor
                {
                    "tasks": [...],
                    "databases": [...],
                    "software": [...]
                }
            additional_output: Output from AdditionalInfoExtractor
                {
                    "metadata": {...},
                    "methodology": "...",
                    "methodology_type": "...",
                    "methodology_steps": [...],
                    "parameters": {...},
                    "tools_used": [...],
                    "workflow_steps": {...},
                    "dataset_info": {...},
                    "findings": "...",
                    "relevance_to_user_data": "..."
                }

        Returns:
            Merged dictionary containing all fields
        """
        merged = {
            "original": {
                "tasks": original_output.get("tasks", []),
                "databases": original_output.get("databases", []),
                "software": original_output.get("software", []),
            },
            "metadata": additional_output.get("metadata", {}),
            "methodology": additional_output.get("methodology"),
            "methodology_type": additional_output.get("methodology_type"),
            "methodology_steps": additional_output.get("methodology_steps", []),
            "parameters": additional_output.get("parameters", {}),
            "tools_used": additional_output.get("tools_used", []),
            "workflow_steps": additional_output.get("workflow_steps", {}),
            "dataset_info": additional_output.get("dataset_info", {}),
            "findings": additional_output.get("findings"),
            "relevance_to_user_data": additional_output.get("relevance_to_user_data"),
        }

        if additional_output.get("tools_used"):
            merged["tools"] = list(set(
                additional_output["tools_used"] +
                [sw.get("name") for sw in original_output.get("software", [])]
            ))
        else:
            merged["tools"] = [sw.get("name") for sw in original_output.get("software", [])]

        return merged

    def merge_for_claim(
        self,
        original_output: dict[str, list[dict[str, Any]]],
        additional_output: dict[str, Any],
        claim_id: int,
    ) -> dict[str, Any]:
        """Merge outputs formatted for a specific claim validation.

        Args:
            original_output: Output from PaperTaskExtractor
            additional_output: Output from AdditionalInfoExtractor
            claim_id: The claim this paper is being used to validate

        Returns:
            Merged result formatted for claim validation
        """
        merged = self.merge(original_output, additional_output)

        return {
            "claim_id": claim_id,
            "pmid": merged["metadata"].get("pmid"),
            "year": merged["metadata"].get("year"),
            "title": merged["metadata"].get("title"),
            "workflow": {
                "methodology": merged.get("methodology"),
                "methodology_type": merged.get("methodology_type"),
                "parameters": merged.get("parameters"),
                "tools_used": merged.get("tools_used", []),
                "workflow_steps": merged.get("workflow_steps"),
                "dataset_info": merged.get("dataset_info"),
            },
            "findings": merged.get("findings"),
            "relevance_to_user_data": merged.get("relevance_to_user_data"),
            "confidence_weight": 0.0,
            "source": "search",
        }

    def merge_batch(
        self,
        papers: list[tuple[dict[str, list], dict[str, Any]]],
    ) -> list[dict[str, Any]]:
        """Merge multiple papers' outputs.

        Args:
            papers: List of (original_output, additional_output) tuples

        Returns:
            List of merged results
        """
        results = []
        for i, (original, additional) in enumerate(papers):
            merged = self.merge(original, additional)
            merged["paper_index"] = i
            results.append(merged)

        return results


def aggregate_parameters(papers: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate parameters across multiple papers.

    Args:
        papers: List of merged paper results

    Returns:
        Aggregated parameters with frequency counts
    """
    param_counts = {}

    for paper in papers:
        params = paper.get("parameters", {})
        for key, value in params.items():
            param_key = f"{key}={value}"
            param_counts[param_key] = param_counts.get(param_key, 0) + 1

    return param_counts


def find_common_tools(papers: list[dict[str, Any]]) -> list[str]:
    """Find tools used across multiple papers.

    Args:
        papers: List of merged paper results

    Returns:
        List of tools that appear in multiple papers
    """
    tool_counts = {}

    for paper in papers:
        tools = paper.get("tools_used", [])
        for tool in tools:
            tool_counts[tool] = tool_counts.get(tool, 0) + 1

    return [tool for tool, count in tool_counts.items() if count > 1]