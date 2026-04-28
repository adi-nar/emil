"""Layer 2 - Planner
Generates executable analysis plan based on validated claims from Layer 1.
"""

from typing import Any
import uuid

from src.model_client import get_client

from .input_parser import parse_validator_output
from .approach_selector import select_best_approach
from .step_builder import build_execution_steps
from .feasibility_evaluator import evaluate_feasibility
from .output_formatter import format_plan_output


def run_planner(input_data: dict[str, Any]) -> dict[str, Any]:
    """
    Main entry point for Layer 2 Planner.

    Args:
        input_data: Output from Layer 1 Validator containing:
            - validated_claims: List of validated claims
            - user_data_context: User data inspection results
            - workflow_comparisons: Per-claim workflow comparisons

    Returns:
        Execution plan dictionary
    """
    parsed_input = parse_validator_output(input_data)

    validated_claims = parsed_input["validated_claims"]
    user_data_context = parsed_input["user_data_context"]

    selected_approaches = []
    for claim in validated_claims:
        approach = select_best_approach(
            claim=claim,
            user_data_context=user_data_context
        )
        selected_approaches.append(approach)

    steps = build_execution_steps(
        claims=validated_claims,
        selected_approaches=selected_approaches,
        user_data_context=user_data_context
    )

    missing_data = identify_missing_data(steps, user_data_context)

    feasibility = evaluate_feasibility(
        steps=steps,
        user_data_context=user_data_context,
        missing_data=missing_data
    )

    plan = format_plan_output(
        plan_id=str(uuid.uuid4())[:8],
        user_data_context=user_data_context,
        steps=steps,
        missing_data=missing_data,
        feasibility=feasibility
    )

    return plan


def identify_missing_data(steps: list[dict], user_data_context: dict) -> list[str]:
    """Identify data requirements that user hasn't provided.

    Args:
        steps: Execution steps
        user_data_context: User's data context

    Returns:
        List of missing data items
    """
    user_format = user_data_context.get("detected_format")
    user_columns = user_data_context.get("sample_columns", [])
    user_domain = user_data_context.get("detected_domain")

    missing = []

    for step in steps:
        data_required = step.get("data_required", [])

        for req in data_required:
            if req == "cell_type_annotations" and "cell_type" not in user_columns:
                missing.append("cell_type_annotations")
            elif req == "gene_expression_matrix":
                if user_format not in ["anndata", "csv", "loom", "mu_data"]:
                    missing.append("gene_expression_matrix")
            elif req == "sample_metadata":
                if not user_columns:
                    missing.append("sample_metadata")
            elif req == "domain_expertise" and not user_domain:
                missing.append("domain_specification")

    return list(set(missing))


def run_planner_with_llm(input_data: dict[str, Any]) -> dict[str, Any]:
    """Run planner with LLM for complex decisions.

    Args:
        input_data: Output from Layer 1

    Returns:
        Execution plan
    """
    parsed_input = parse_validator_output(input_data)

    client = get_client(layer='planner')

    prompt = f"""You are the Emil Planner (Layer 2).
Based on the validated claims and user data context below, generate an execution plan.

User Data Context:
{parsed_input['user_data_context']}

Validated Claims:
{parsed_input['validated_claims']}

Generate a plan with:
1. Steps in order
2. Parameters for each step (from papers)
3. Approach type (tool/code/hybrid)
4. What data user needs to provide
5. Overall feasibility (high/medium/low)

Return a JSON object with the schema from config/planner/output_schema.md."""

    try:
        response = client.complete_json(prompt=prompt)
        import json
        plan = json.loads(response)
        return plan
    except Exception as e:
        return run_planner(input_data)


if __name__ == '__main__':
    test_input = {
        "validated_claims": [
            {
                "claim_id": 0,
                "text": "Use BBKNN for batch correction with n_pcs=20",
                "claim_type": "method_param",
                "approach_recommendation": "Use BBKNN with n_pcs=20-25 (3 papers agree)",
                "workflow_comparison": {
                    "BBKNN": {
                        "pmids": ["32747814", "35563556", "38912345"],
                        "parameters": {"n_pcs": 20, "neighbors_within_batch": 5},
                        "consensus": True,
                        "confidence": 0.9
                    }
                },
                "user_data_context": {
                    "detected_format": "h5ad",
                    "detected_domain": "genomics",
                    "domain_score": 0.85
                }
            }
        ],
        "user_data_context": {
            "detected_format": "h5ad",
            "detected_domain": "genomics",
            "domain_score": 0.85,
            "matched_tools": ["annotate_celltype_scRNA", "create_scvi_embeddings_scRNA"],
            "sample_columns": ["patient_id", "condition"]
        }
    }

    result = run_planner(test_input)
    import json
    print(json.dumps(result, indent=2))