"""Layer 3 - Tool Matcher
Searches Biomni tool registry and uses LLM for context-aware tool matching.
"""

from typing import Any
import json
from pathlib import Path

from src.model_client import get_client


class ToolMatcher:
    """Matches steps to Biomni tools using registry search and LLM."""

    def __init__(self):
        """Initialize tool matcher."""
        self.llm = get_client(layer='auditor')
        self.tool_registry = self._load_tool_registry()

    def _load_tool_registry(self) -> dict[str, Any]:
        """Load Biomni tool registry from config files."""
        registry = {}
        config_dir = Path("config/tool_description")
        if not config_dir.exists():
            return registry

        for domain_dir in config_dir.iterdir():
            if domain_dir.is_dir():
                domain = domain_dir.name
                registry[domain] = {}
                for tool_file in domain_dir.glob("*.json"):
                    try:
                        with open(tool_file, 'r') as f:
                            registry[domain][tool_file.stem] = json.load(f)
                    except Exception:
                        continue
        return registry

    def find_tool_match(
        self,
        step_method: str,
        step_description: str,
        parameters: dict[str, Any],
        user_data_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Find best tool match for a step."""
        registry_match = self._search_registry(step_method, step_description, user_data_context)

        if registry_match and registry_match.get("confidence", 0) >= 0.8:
            return registry_match

        return self._llm_find_tool(step_method, step_description, parameters, user_data_context, registry_match)

    def _search_registry(self, method: str, description: str, user_context: dict[str, Any]) -> dict[str, Any]:
        """Search tool registry for matches."""
        method_lower = method.lower()
        user_domain = user_context.get("detected_domain", "").lower()
        candidates = []

        for domain, tools in self.tool_registry.items():
            if user_domain and domain.lower() != user_domain:
                continue
            for tool_name in tools:
                tool_name_lower = tool_name.lower()
                if tool_name_lower in method_lower or method_lower in tool_name_lower:
                    candidates.append({"tool_name": tool_name, "domain": domain, "match_type": "exact", "confidence": 0.9})
                elif any(k in tool_name_lower for k in method_lower.replace("_", " ").split()):
                    candidates.append({"tool_name": tool_name, "domain": domain, "match_type": "partial", "confidence": 0.6})

        if candidates:
            return max(candidates, key=lambda x: x["confidence"])
        return {"confidence": 0.0}

    def _llm_find_tool(self, method: str, description: str, parameters: dict, user_context: dict, registry_match: dict) -> dict[str, Any]:
        """Use LLM to find best tool match."""
        prompt = f"""Find the best Biomni tool for this step.

Step: {method}
Description: {description}
Parameters: {json.dumps(parameters)}
Domain: {user_context.get("detected_domain", "unknown")}

Return JSON: {{"tool_name": "name", "match_type": "exact|partial|related|none", "confidence": 0.0-1.0, "reason": "..."}}"""

        try:
            response = self.llm.complete_json(prompt=prompt)
            return json.loads(response)
        except:
            return {"tool_name": registry_match.get("tool_name"), "match_type": registry_match.get("match_type", "none"), "confidence": registry_match.get("confidence", 0.3)}