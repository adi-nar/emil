import json
import os
from typing import Any


class Tier3ToolMatcher:
    """Tier 3: Cross-reference with tool registry.

    Based on config/validator/user_data_inspection.md
    Loads tool_description/{domain}.py and checks compatibility.
    """

    def __init__(self, tool_registry_path: str | None = None):
        """Initialize the tool matcher.

        Args:
            tool_registry_path: Path to biomni tool_description folder
        """
        if tool_registry_path is None:
            base_path = os.path.dirname(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            )
            tool_registry_path = os.path.join(base_path, "Biomni", "biomni", "tool", "tool_description")

        self.tool_registry_path = tool_registry_path

    def match(
        self,
        candidate_domains: list[str],
        tier1_output: dict[str, Any],
    ) -> dict[str, Any]:
        """Cross-reference candidate domains with tool registry.

        Args:
            candidate_domains: Domains from Tier 2
            tier1_output: Format info from Tier 1

        Returns:
            Dictionary with matched tools and domain scores
        """
        results = {
            "tier": 3,
            "detected_domain": None,
            "domain_score": 0.0,
            "matched_tools": [],
            "alternative_domains": [],
        }

        domain_scores = []

        for domain in candidate_domains:
            matched_tools = self._load_and_score_tools(domain, tier1_output)
            score = self._calculate_domain_score(matched_tools)
            domain_scores.append({
                "domain": domain,
                "score": score,
                "matched_tools": matched_tools,
            })

        domain_scores.sort(key=lambda x: x["score"], reverse=True)

        if domain_scores:
            results["detected_domain"] = domain_scores[0]["domain"]
            results["domain_score"] = domain_scores[0]["score"]
            results["matched_tools"] = domain_scores[0]["matched_tools"]

            results["alternative_domains"] = [
                {"domain": d["domain"], "score": d["score"], "matched_tools": d["matched_tools"]}
                for d in domain_scores[1:]
            ]

        return results

    def _load_and_score_tools(
        self,
        domain: str,
        tier1_output: dict[str, Any],
    ) -> list[dict[str, Any]]:
        """Load tool description for a domain and score matches.

        Args:
            domain: Domain name
            tier1_output: Format info from Tier 1

        Returns:
            List of matched tools with match type
        """
        domain_file = os.path.join(self.tool_registry_path, f"{domain}.py")

        if not os.path.exists(domain_file):
            return []

        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location(f"tool_{domain}", domain_file)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            tools = getattr(module, "description", [])

            matched = []
            detected_format = tier1_output.get("detected_format", "")

            for tool in tools:
                match_type = self._check_tool_compatibility(tool, tier1_output, detected_format)
                if match_type:
                    matched.append({
                        "tool_name": tool.get("name"),
                        "match_type": match_type,
                        "required_params": self._extract_required_params(tool),
                        "user_data_satisfies": match_type == "exact",
                    })

            return matched

        except Exception:
            return []

    def _check_tool_compatibility(
        self,
        tool: dict[str, Any],
        tier1_output: dict[str, Any],
        detected_format: str,
    ) -> str | None:
        """Check if a tool is compatible with user data.

        Args:
            tool: Tool description
            tier1_output: Tier 1 output
            detected_format: Detected format

        Returns:
            "exact", "partial", or None
        """
        required_params = tool.get("required_parameters", [])
        optional_params = tool.get("optional_parameters", [])

        if not required_params:
            return "partial"

        for param in required_params:
            param_type = param.get("type", "")
            param_name = param.get("name", "")

            if "filename" in param_name or "file" in param_name:
                tool_description = tool.get("description", "").lower()
                if detected_format in tool_description or "adata" in tool_description:
                    return "exact"
                return "partial"

        return "partial"

    def _extract_required_params(self, tool: dict[str, Any]) -> dict[str, str]:
        """Extract required parameters from tool description.

        Args:
            tool: Tool description

        Returns:
            Dictionary of param name: type
        """
        required = {}
        for param in tool.get("required_parameters", []):
            required[param.get("name", "")] = param.get("type", "")

        return required

    def _calculate_domain_score(self, matched_tools: list[dict[str, Any]]) -> float:
        """Calculate domain score based on matched tools.

        Args:
            matched_tools: List of matched tools

        Returns:
            Score (0.0-1.0)
        """
        if not matched_tools:
            return 0.0

        exact_count = sum(1 for t in matched_tools if t.get("match_type") == "exact")
        partial_count = sum(1 for t in matched_tools if t.get("match_type") == "partial")

        score = (exact_count * 2 + partial_count * 1) / (exact_count + partial_count + 1)

        return min(1.0, score)


def match_tools(
    candidate_domains: list[str],
    tier1_output: dict[str, Any],
) -> dict[str, Any]:
    """Convenience function for tool matching.

    Args:
        candidate_domains: List of candidate domains
        tier1_output: Tier 1 detection result

    Returns:
        Matching result
    """
    matcher = Tier3ToolMatcher()
    return matcher.match(candidate_domains, tier1_output)