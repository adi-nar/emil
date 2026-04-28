"""Layer 3 - Decision Engine
Uses LLM to decide approach type (tool/hybrid/code) for each step.
"""

from typing import Any
import json

from src.model_client import get_client

from .tool_matcher import ToolMatcher


class DecisionEngine:
    """Decides approach type for each step using LLM."""

    def __init__(self):
        """Initialize decision engine."""
        self.llm = get_client(layer='auditor')
        self.tool_matcher = ToolMatcher()

    def decide_approach(
        self,
        step_method: str,
        step_description: str,
        parameters: dict[str, Any],
        tool_match: dict[str, Any],
        user_data_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Decide the approach type for a step.

        Args:
            step_method: Method name from Planner
            step_description: Step description
            parameters: Parameters from Planner
            tool_match: Tool match result from tool_matcher
            user_data_context: User data context

        Returns:
            Decision result with approach_type, reason, fallback
        """
        if not tool_match.get("tool_name"):
            return {
                "approach_type": "code",
                "reason": "No tool match found",
                "fallback": None,
            }

        match_type = tool_match.get("match_type", "none")
        confidence = tool_match.get("confidence", 0.0)

        if match_type == "exact" and confidence >= 0.9:
            return {
                "approach_type": "tool",
                "reason": f"Exact tool match: {tool_match['tool_name']}",
                "fallback": None,
            }

        return self._llm_decide(
            step_method,
            step_description,
            parameters,
            tool_match,
            user_data_context
        )

    def _llm_decide(
        self,
        method: str,
        description: str,
        parameters: dict[str, Any],
        tool_match: dict[str, Any],
        user_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Use LLM to decide approach type.

        Args:
            method: Method name
            description: Step description
            parameters: Parameters
            tool_match: Tool match result
            user_context: User data context

        Returns:
            LLM decision result
        """
        tool_name = tool_match.get("tool_name", "none")
        match_type = tool_match.get("match_type", "none")
        match_confidence = tool_match.get("confidence", 0.0)

        prompt = f"""You are the Emil Auditor (Layer 3). Decide the approach type for this step.

Step Information:
- Method: {method}
- Description: {description}
- Parameters: {json.dumps(parameters)}

Tool Match:
- Tool: {tool_name}
- Match Type: {match_type}
- Confidence: {match_confidence}

User Data:
- Domain: {user_context.get('detected_domain', 'unknown')}
- Format: {user_context.get('detected_format', 'unknown')}
- Matched Tools: {user_context.get('matched_tools', [])}

Decision Matrix:
- exact match → tool
- partial match → hybrid
- related tool exists → hybrid
- tool exists but params differ → hybrid
- no tool exists → code

Return a JSON object with:
{{
  "approach_type": "tool" | "code" | "hybrid",
  "reason": "brief explanation",
  "fallback": "fallback_tool_name or null"
}}

Return ONLY valid JSON."""

        try:
            response = self.llm.complete_json(prompt=prompt)
            result = json.loads(response)

            return {
                "approach_type": result.get("approach_type", "hybrid"),
                "reason": result.get("reason", ""),
                "fallback": result.get("fallback"),
            }
        except Exception as e:
            return {
                "approach_type": "hybrid" if match_type in ["partial", "related"] else "code",
                "reason": f"LLM failed: {str(e)}, using heuristic fallback",
                "fallback": None,
            }

    def decide_batch(
        self,
        steps: list[dict[str, Any]],
        user_data_context: dict[str, Any],
    ) -> list[dict[str, Any]]:
        """Decide approach for multiple steps.

        Args:
            steps: List of steps
            user_data_context: User data context

        Returns:
            List of decision results
        """
        decisions = []

        for step in steps:
            tool_match = self.tool_matcher.find_tool_match(
                step.get("method", ""),
                step.get("description", ""),
                step.get("parameters", {}),
                user_data_context
            )

            decision = self.decide_approach(
                step.get("method", ""),
                step.get("description", ""),
                step.get("parameters", {}),
                tool_match,
                user_data_context
            )

            decision["step_id"] = step.get("step_id")
            decision["tool_match"] = tool_match

            decisions.append(decision)

        return decisions


def decide_step_approach(
    step_method: str,
    step_description: str,
    parameters: dict[str, Any],
    tool_match: dict[str, Any],
    user_data_context: dict[str, Any],
) -> dict[str, Any]:
    """Convenience function to decide approach for a step.

    Args:
        step_method: Method name
        step_description: Step description
        parameters: Parameters
        tool_match: Tool match result
        user_data_context: User data context

    Returns:
        Decision result
    """
    engine = DecisionEngine()
    return engine.decide_approach(
        step_method,
        step_description,
        parameters,
        tool_match,
        user_data_context
    )