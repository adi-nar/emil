"""Layer 3 - Input Parser
Parses output from Layer 2 (Planner) for the Auditor.
"""

from typing import Any

from .models import PlanInput, PlanStepInput


def parse_layer2_output(plan_output: dict[str, Any]) -> PlanInput:
    """Parse and validate output from Layer 2 Planner.

    Args:
        plan_output: Raw output from Layer 2

    Returns:
        Validated PlanInput

    Raises:
        ValueError: If required fields are missing
    """
    required_fields = ["plan_id", "steps"]
    for field in required_fields:
        if field not in plan_output:
            raise ValueError(f"Missing required field: {field}")

    steps = _parse_steps(plan_output.get("steps", []))

    return PlanInput(
        plan_id=plan_output.get("plan_id", ""),
        user_data_context=plan_output.get("user_data_context", {}),
        steps=steps,
        overall_feasibility=plan_output.get("overall_feasibility", "medium"),
        feasibility_details=plan_output.get("feasibility_details", {}),
    )


def _parse_steps(steps: list[dict[str, Any]]) -> list[PlanStepInput]:
    """Parse individual steps from Layer 2 output.

    Args:
        steps: List of step dictionaries

    Returns:
        List of PlanStepInput
    """
    parsed_steps = []

    for step in steps:
        source_papers = step.get("source_papers", [])
        if isinstance(source_papers, str):
            source_papers = [source_papers]

        parsed_step = PlanStepInput(
            step_id=step.get("step_id", 0),
            description=step.get("description", ""),
            method=step.get("method", ""),
            parameters=step.get("parameters", {}),
            approach_type=step.get("approach_type", "hybrid"),
            source_papers=source_papers,
            data_required=step.get("data_required", []),
            relevance_to_user_data=step.get("relevance_to_user_data", ""),
        )
        parsed_steps.append(parsed_step)

    return parsed_steps


def extract_step_context(step: PlanStepInput) -> dict[str, Any]:
    """Extract context information from a step for tool matching.

    Args:
        step: PlanStepInput

    Returns:
        Context dictionary
    """
    return {
        "method": step.method,
        "description": step.description,
        "parameters": step.parameters,
        "data_required": step.data_required,
        "relevance": step.relevance_to_user_data,
    }


def get_all_source_papers(plan: PlanInput) -> list[str]:
    """Extract all unique PMIDs from all steps.

    Args:
        plan: PlanInput

    Returns:
        List of unique PMIDs
    """
    pmids = set()

    for step in plan.steps:
        for pmid in step.source_papers:
            pmids.add(pmid)

    return list(pmids)