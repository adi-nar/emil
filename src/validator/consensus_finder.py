from typing import Any

# Default consensus threshold - configurable
# Requires at least this many papers agreeing to establish consensus
DEFAULT_CONSENSUS_THRESHOLD = 2


def find_consensus(
    supporting_papers: list[dict[str, Any]],
    threshold: int = DEFAULT_CONSENSUS_THRESHOLD,
) -> dict[str, Any]:
    """Find consensus across multiple supporting papers.

    Based on config/validator/workflow_extraction.md - Cross-Reference section

    Args:
        supporting_papers: List of papers supporting claims

    Returns:
        Consensus findings
    """
    if not supporting_papers:
        return {
            "consensus_found": False,
            "consensus_summary": "No supporting papers",
            "method_consensus": None,
            "parameter_consensus": {},
        }

    tools_used = []
    parameters = {}
    methodologies = []

    for paper in supporting_papers:
        workflow = paper.get("workflow", {})

        tools = workflow.get("tools_used", [])
        if tools:
            tools_used.extend(tools)

        params = workflow.get("parameters", {})
        for key, value in params.items():
            if key not in parameters:
                parameters[key] = []
            parameters[key].append(value)

        methodology = workflow.get("methodology")
        if methodology:
            methodologies.append(methodology)

    tool_counts = {}
    for tool in tools_used:
        tool_counts[tool] = tool_counts.get(tool, 0) + 1

    method_counts = {}
    for method in methodologies:
        method_counts[method] = method_counts.get(method, 0) + 1

    consensus_tools = [
        tool for tool, count in tool_counts.items() if count >= threshold
    ]

    consensus_methods = [
        method for method, count in method_counts.items() if count >= threshold
    ]

    param_consensus = {}
    for param, values in parameters.items():
        unique_values = list(set(values))
        if len(unique_values) == 1:
            param_consensus[param] = {"value": unique_values[0], "agreement": "exact"}
        elif len(unique_values) == 2:
            param_consensus[param] = {"values": unique_values, "agreement": "variation"}

    consensus_summary = _generate_consensus_summary(
        consensus_tools, consensus_methods, param_consensus
    )

    return {
        "consensus_found": len(consensus_tools) > 0 or len(consensus_methods) > 0,
        "consensus_summary": consensus_summary,
        "method_consensus": consensus_methods[0] if consensus_methods else None,
        "parameter_consensus": param_consensus,
        "tools_agreed": consensus_tools,
        "papers_count": len(supporting_papers),
        "threshold_used": threshold,
    }


def _generate_consensus_summary(
    tools: list[str],
    methods: list[str],
    params: dict,
) -> str:
    """Generate human-readable consensus summary."""
    parts = []

    if tools:
        tool_str = ", ".join(tools[:2])
        parts.append(f"Tools: {tool_str}")

    if methods:
        method_str = methods[0]
        parts.append(f"Method: {method_str}")

    if params:
        exact_params = [k for k, v in params.items() if v.get("agreement") == "exact"]
        if exact_params:
            parts.append(f"Parameters: {', '.join(exact_params)}")

    if not parts:
        return "No clear consensus found"

    return "; ".join(parts)


def find_approach_recommendation(
    consensus: dict[str, Any],
) -> str:
    """Generate approach recommendation based on consensus.

    Args:
        consensus: Consensus findings

    Returns:
        Recommendation string
    """
    if not consensus.get("consensus_found"):
        return "Multiple approaches possible - review papers"

    tools = consensus.get("tools_agreed", [])
    method = consensus.get("method_consensus")
    params = consensus.get("parameter_consensus", {})

    if tools and params:
        exact_params = [k for k, v in params.items() if v.get("agreement") == "exact"]
        if exact_params:
            return f"Use {tools[0]} with {exact_params[0]}={params[exact_params[0]]['value']}"
        return f"Use {tools[0]}"

    if method:
        return f"Use {method}"

    return "Use approach from consensus papers"