"""Layer 2 - Output Formatter
Formats the final plan output for Layer 2.
"""

from typing import Any
import json


def format_plan_output(
    plan_id: str,
    user_data_context: dict[str, Any],
    steps: list[dict[str, Any]],
    missing_data: list[str],
    feasibility: dict[str, Any],
) -> dict[str, Any]:
    """Format the final execution plan.

    Args:
        plan_id: Unique plan identifier
        user_data_context: User's data context
        steps: Execution steps
        missing_data: Missing data items
        feasibility: Feasibility evaluation

    Returns:
        Formatted plan dictionary
    """
    return {
        "plan_id": plan_id,
        "user_data_context": _format_user_data_context(user_data_context),
        "steps": _format_steps(steps),
        "missing_data": missing_data,
        "overall_feasibility": feasibility.get("overall_feasibility", "medium"),
        "feasibility_details": _format_feasibility_details(feasibility),
    }


def _format_user_data_context(context: dict[str, Any]) -> dict[str, Any]:
    """Format user data context.

    Args:
        context: Raw user data context

    Returns:
        Formatted context
    """
    return {
        "detected_domain": context.get("detected_domain", "unknown"),
        "detected_format": context.get("detected_format", "unknown"),
        "domain_score": context.get("domain_score", 0.0),
        "matched_tools": context.get("matched_tools", []),
        "sample_columns": context.get("sample_columns", []),
        "shape": context.get("shape", {}),
    }


def _format_steps(steps: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Format execution steps.

    Args:
        steps: Raw steps

    Returns:
        Formatted steps
    """
    formatted = []

    for step in steps:
        formatted.append({
            "step_id": step.get("step_id", 0),
            "claim_id": step.get("claim_id", 0),
            "description": step.get("description", ""),
            "method": step.get("method", "unknown"),
            "parameters": _sanitize_parameters(step.get("parameters", {})),
            "approach_type": step.get("approach_type", "hybrid"),
            "source_papers": step.get("source_papers", []),
            "data_required": step.get("data_required", []),
            "user_data_provided": step.get("user_data_provided", False),
            "relevance_to_user_data": step.get("relevance_to_user_data", ""),
            "confidence": step.get("confidence", 0.5),
        })

    return formatted


def _sanitize_parameters(parameters: dict[str, Any]) -> dict[str, Any]:
    """Sanitize parameters for output.

    Args:
        parameters: Raw parameters

    Returns:
        Sanitized parameters
    """
    sanitized = {}

    for key, value in parameters.items():
        if isinstance(value, (int, float, str, bool)):
            sanitized[key] = value
        elif isinstance(value, list):
            sanitized[key] = [v for v in value if isinstance(v, (int, float, str))]
        elif isinstance(value, dict):
            sanitized[key] = {k: v for k, v in value.items() if isinstance(v, (int, float, str))}

    return sanitized


def _format_feasibility_details(feasibility: dict[str, Any]) -> dict[str, Any]:
    """Format feasibility details.

    Args:
        feasibility: Raw feasibility

    Returns:
        Formatted feasibility
    """
    return {
        "feasibility_score": round(feasibility.get("feasibility_score", 0.5), 3),
        "missing_data_impact": feasibility.get("missing_data_impact", {}),
        "step_feasibility": feasibility.get("step_feasibility", []),
        "recommendations": feasibility.get("recommendations", []),
    }


def plan_to_markdown(plan: dict[str, Any]) -> str:
    """Convert plan to markdown format.

    Args:
        plan: Execution plan

    Returns:
        Markdown string
    """
    lines = []

    lines.append("# Execution Plan")
    lines.append(f"\n**Plan ID:** {plan.get('plan_id', 'unknown')}")
    lines.append(f"**Overall Feasibility:** {plan.get('overall_feasibility', 'unknown').upper()}")

    user_ctx = plan.get("user_data_context", {})
    lines.append("\n## User Data Context")
    lines.append(f"- **Domain:** {user_ctx.get('detected_domain', 'unknown')}")
    lines.append(f"- **Format:** {user_ctx.get('detected_format', 'unknown')}")
    lines.append(f"- **Matched Tools:** {', '.join(user_ctx.get('matched_tools', [])) or 'None'}")

    steps = plan.get("steps", [])
    lines.append(f"\n## Execution Steps ({len(steps)} steps)")

    for step in steps:
        lines.append(f"\n### Step {step.get('step_id', 0)}: {step.get('method', 'unknown')}")
        lines.append(f"**Description:** {step.get('description', '')}")
        lines.append(f"**Approach:** {step.get('approach_type', 'unknown')}")
        lines.append(f"**Confidence:** {step.get('confidence', 0.5):.2f}")

        params = step.get("parameters", {})
        if params:
            lines.append("**Parameters:**")
            for k, v in params.items():
                lines.append(f"  - {k}: {v}")

        data_req = step.get("data_required", [])
        if data_req:
            lines.append(f"**Data Required:** {', '.join(data_req)}")

        relevance = step.get("relevance_to_user_data", "")
        if relevance:
            lines.append(f"**Relevance:** {relevance}")

    missing = plan.get("missing_data", [])
    if missing:
        lines.append("\n## Missing Data")
        for item in missing:
            lines.append(f"- {item}")

    recs = plan.get("feasibility_details", {}).get("recommendations", [])
    if recs:
        lines.append("\n## Recommendations")
        for rec in recs:
            lines.append(f"- {rec}")

    return "\n".join(lines)


def plan_to_json(plan: dict[str, Any], indent: int = 2) -> str:
    """Convert plan to JSON string.

    Args:
        plan: Execution plan
        indent: JSON indentation

    Returns:
        JSON string
    """
    return json.dumps(plan, indent=indent, default=str)


def validate_plan(plan: dict[str, Any]) -> dict[str, Any]:
    """Validate that plan has all required fields.

    Args:
        plan: Execution plan

    Returns:
        Validation result
    """
    required_fields = ["plan_id", "user_data_context", "steps", "overall_feasibility"]
    missing = [f for f in required_fields if f not in plan]

    if missing:
        return {
            "valid": False,
            "errors": [f"Missing required field: {f}" for f in missing],
        }

    if not plan.get("steps"):
        return {
            "valid": False,
            "errors": ["Plan has no execution steps"],
        }

    return {"valid": True, "errors": []}