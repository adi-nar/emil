"""Layer 3 - Auditor Main
Entry point for Layer 3: validates Planner output, matches tools, generates code, builds manifest.
"""

from typing import Any
import json
from dataclasses import asdict

from src.auditor.input_parser import parse_layer2_output
from src.auditor.decision_engine import DecisionEngine
from src.auditor.manifest_builder import ManifestBuilder
from src.auditor.models import AuditManifest, AuditResult, PlanInput


class Auditor:
    """Layer 3: Auditor - validates plan, matches tools, generates code, builds manifest."""

    def __init__(self):
        """Initialize Auditor."""
        self.decision_engine = DecisionEngine()
        self.manifest_builder = ManifestBuilder()

    def audit(
        self,
        planner_output: dict[str, Any],
        validator_context: dict[str, Any],
        user_data_context: dict[str, Any],
    ) -> AuditResult:
        """Run full audit on Planner output.

        Args:
            planner_output: Output from Layer 2 (Planner)
            validator_context: Context from Layer 1 (Validator)
            user_data_context: User data context from Layer 0

        Returns:
            Audit result with manifest and decisions
        """
        parsed_plan = parse_layer2_output(planner_output)

        decisions = self.decision_engine.decide_batch(
            steps=parsed_plan.steps,
            user_data_context=user_data_context
        )

        manifest = self.manifest_builder.build_manifest(
            plan=planner_output,
            source_papers=self._extract_source_papers(parsed_plan),
            user_context=user_data_context
        )

        overall_confidence = self._calculate_overall_confidence(decisions)

        return AuditResult(
            valid=overall_confidence >= 0.5,
            confidence=overall_confidence,
            decisions=decisions,
            manifest=manifest,
            warnings=self._collect_warnings(decisions, manifest)
        )

    def _extract_source_papers(self, parsed_plan: PlanInput) -> list[str]:
        """Extract all unique source papers from parsed plan."""
        pmids = set()
        for step in parsed_plan.steps:
            for pmid in step.source_papers:
                pmids.add(pmid)
        return list(pmids)

    def _calculate_overall_confidence(self, decisions: list[dict[str, Any]]) -> float:
        """Calculate overall confidence from decisions."""
        if not decisions:
            return 0.0

        confidences = [d.get("confidence", 0.0) for d in decisions]
        return sum(confidences) / len(confidences)

    def _collect_warnings(
        self,
        decisions: list[dict[str, Any]],
        manifest: AuditManifest
    ) -> list[str]:
        """Collect warnings from decisions and manifest."""
        warnings = []

        for decision in decisions:
            if decision.get("confidence", 1.0) < 0.6:
                warnings.append(f"Low confidence ({decision.get('confidence')}): {decision.get('step_method')}")

        for step_exec in manifest.step_executions:
            if step_exec.code_warnings:
                warnings.extend(step_exec.code_warnings)

        return warnings


def run_auditor(
    planner_output: dict[str, Any],
    validator_context: dict[str, Any],
    user_data_context: dict[str, Any]
) -> AuditResult:
    """Convenience function to run Auditor.

    Args:
        planner_output: Output from Layer 2
        validator_context: Context from Layer 1
        user_data_context: Context from Layer 0

    Returns:
        Audit result
    """
    auditor = Auditor()
    return auditor.audit(planner_output, validator_context, user_data_context)


def auditor_from_json(
    planner_json: str,
    validator_context: dict[str, Any],
    user_data_context: dict[str, Any]
) -> AuditResult:
    """Run Auditor from JSON string input.

    Args:
        planner_json: Planner output as JSON string
        validator_context: Validator context
        user_data_context: User data context

    Returns:
        Audit result
    """
    planner_output = json.loads(planner_json)
    return run_auditor(planner_output, validator_context, user_data_context)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Usage: python -m src.auditor.main <planner_output.json> <validator_context.json>")
        sys.exit(1)

    with open(sys.argv[1], 'r') as f:
        planner_output = json.load(f)

    with open(sys.argv[2], 'r') as f:
        validator_context = json.load(f)

    user_data_context = {}

    result = run_auditor(planner_output, validator_context, user_data_context)

    output = {
        "valid": result.valid,
        "confidence": result.confidence,
        "warnings": result.warnings,
        "manifest": asdict(result.manifest) if result.manifest else None
    }

    print(json.dumps(output, indent=2, default=str))