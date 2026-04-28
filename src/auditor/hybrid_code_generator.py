"""Layer 3 - Hybrid Code Generator
Generates Python code that combines Biomni tools + custom code for complex workflows.
"""

from typing import Any
import json
import uuid

from src.model_client import get_client


class HybridCodeGenerator:
    """Generates Python code combining Biomni tools + custom logic."""

    def __init__(self):
        """Initialize hybrid code generator."""
        self.llm = get_client(layer='auditor')

    def generate_code(
        self,
        step: dict[str, Any],
        tool_match: dict[str, Any],
        user_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Generate hybrid Python code for a step.

        Args:
            step: Step from Planner
            tool_match: Tool match from ToolMatcher
            user_context: User data context

        Returns:
            Code generation result with code, imports, etc.
        """
        if tool_match.get("match_type") == "exact":
            return self._generate_tool_code(step, tool_match, user_context)

        return self._generate_hybrid_code(step, tool_match, user_context)

    def _generate_tool_code(
        self,
        step: dict[str, Any],
        tool_match: dict[str, Any],
        user_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Generate code using Biomni tool directly."""
        tool_name = tool_match.get("tool_name", "")
        step_method = step.get("method", "")
        parameters = step.get("parameters", {})

        imports = [
            "from biomni import tools",
            "import json"
        ]

        code = f"""# Biomni tool execution: {tool_name}
result = tools.{tool_name}(
    query={json.dumps(parameters.get("query", ""))},
    max_results={parameters.get("max_results", 10)}
)
"""
        return {
            "code": code,
            "imports": imports,
            "code_type": "tool",
            "tool_name": tool_name,
            "execution_mode": "direct"
        }

    def _generate_hybrid_code(
        self,
        step: dict[str, Any],
        tool_match: dict[str, Any],
        user_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Generate hybrid code combining tools + custom logic."""
        step_method = step.get("method", "")
        step_description = step.get("description", "")
        parameters = step.get("parameters", {})
        user_domain = user_context.get("detected_domain", "unknown")
        user_format = user_context.get("detected_format", "unknown")

        prompt = f"""You are the Emil Auditor (Layer 3). Generate Python code for this workflow step.

Step:
- Method: {step_method}
- Description: {step_description}
- Parameters: {json.dumps(parameters)}

User Context:
- Domain: {user_domain}
- Format: {user_format}

Tool Match:
- Match Type: {tool_match.get("match_type", "none")}
- Tool: {tool_match.get("tool_name", "none")}

Generate Python code that:
1. Imports necessary modules (biomni.tools, json, etc.)
2. Uses appropriate biomni tools if applicable
3. Adds custom processing logic where needed
4. Returns structured results

Return ONLY valid JSON:
{{
  "imports": ["import module1", "from package import thing"],
  "code": "python code here...",
  "execution_mode": "tool" | "hybrid" | "custom",
  "requires_gpu": true | false,
  "environment_setup": {{"packages": ["package1"], "system_deps": []}}
}}"""

        try:
            response = self.llm.complete_json(prompt=prompt)
            result = json.loads(response)

            return {
                "code": result.get("code", "# No code generated"),
                "imports": result.get("imports", []),
                "code_type": "hybrid",
                "tool_name": tool_match.get("tool_name"),
                "execution_mode": result.get("execution_mode", "hybrid"),
                "requires_gpu": result.get("requires_gpu", False),
                "environment_setup": result.get("environment_setup", {})
            }
        except Exception as e:
            return self._fallback_hybrid_code(step, tool_match, user_context, str(e))

    def _fallback_hybrid_code(
        self,
        step: dict[str, Any],
        tool_match: dict[str, Any],
        user_context: dict[str, Any],
        error: str,
    ) -> dict[str, Any]:
        """Fallback code generation when LLM fails."""
        imports = [
            "from biomni import tools",
            "import json"
        ]

        code = f"""# Fallback hybrid code
# Method: {step.get("method", "unknown")}
# Tool: {tool_match.get("tool_name", "none")}

results = []

# Step 1: Query literature
search_result = tools.query_pubmed(
    query=\"{step.get('parameters', {}).get('query', '')}\",
    max_results={step.get('parameters', {}).get('max_results', 10)}
)
results.append({{"source": "pubmed", "data": search_result}})

# Step 2: Process results (custom logic would go here)
processed = [r for r in results if r.get('data')]
"""
        return {
            "code": code,
            "imports": imports,
            "code_type": "hybrid_fallback",
            "tool_name": tool_match.get("tool_name"),
            "execution_mode": "hybrid",
            "requires_gpu": False,
            "environment_setup": {"packages": ["biomni", "requests"], "system_deps": []},
            "error": f"LLM failed: {error}, using fallback"
        }

    def validate_code(self, code: str, imports: list[str]) -> dict[str, Any]:
        """Validate generated code for syntax and safety.

        Args:
            code: Python code
            imports: Required imports

        Returns:
            Validation result
        """
        try:
            compile(code, "<string>", "exec")

            dangerous_patterns = ["eval(", "exec(", "import os", "import sys"]
            for pattern in dangerous_patterns:
                if pattern in code:
                    return {
                        "valid": False,
                        "warnings": [f"Potentially dangerous pattern: {pattern}"]
                    }

            return {
                "valid": True,
                "warnings": []
            }
        except SyntaxError as e:
            return {
                "valid": False,
                "errors": [str(e)],
                "warnings": []
            }


def generate_hybrid_code(
    step: dict[str, Any],
    tool_match: dict[str, Any],
    user_context: dict[str, Any],
) -> dict[str, Any]:
    """Convenience function to generate hybrid code."""
    generator = HybridCodeGenerator()
    return generator.generate_code(step, tool_match, user_context)