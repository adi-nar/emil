"""Layer 3 - Manifest Builder
Builds Layer 4 (Executor) manifest with environment setup, code, and execution plan.
"""

from typing import Any

from src.auditor.models import AuditManifest, StepExecution
from src.auditor.tool_matcher import ToolMatcher
from src.auditor.hybrid_code_generator import HybridCodeGenerator


class ManifestBuilder:
    """Builds execution manifest for Layer 4."""

    def __init__(self):
        """Initialize manifest builder."""
        self.tool_matcher = ToolMatcher()
        self.code_generator = HybridCodeGenerator()

    def build_manifest(
        self,
        plan: dict[str, Any],
        source_papers: list[str],
        user_context: dict[str, Any],
    ) -> AuditManifest:
        """Build complete execution manifest."""
        steps = plan.get("steps", [])
        step_executions = []

        all_packages = set()
        all_models = set()
        all_databases = set()
        all_system_deps = set()
        gpu_steps = []

        for step in steps:
            step_result = self._process_step(step, user_context)
            step_executions.append(step_result)

            setup = step_result.get("environment_setup", {})
            all_packages.update(setup.get("packages", []))
            all_models.update(setup.get("models", []))
            all_databases.update(setup.get("databases", []))
            all_system_deps.update(setup.get("system_deps", []))

            if setup.get("gpu_required"):
                gpu_steps.append(step_result.get("step_id"))

        environment_setup = {
            "packages": list(all_packages),
            "models": list(all_models),
            "databases": list(all_databases),
            "system_deps": list(all_system_deps),
            "hardware": {"gpu_required": len(gpu_steps) > 0, "gpu_steps": gpu_steps},
            "environment_vars": {}
        }

        return AuditManifest(
            manifest_id=f"manifest_{hash(str(source_papers)) % 100000}",
            source_papers=source_papers,
            total_steps=len(steps),
            environment_setup=environment_setup,
            step_executions=step_executions,
            execution_order=[s.get("step_id") for s in step_executions],
            user_domain=user_context.get("detected_domain", "unknown")
        )

    def _process_step(self, step: dict[str, Any], user_context: dict[str, Any]) -> StepExecution:
        """Process a single step: match tool + generate code."""
        step_id = f"step_{step.get('method', 'unknown')}_{hash(str(step)) % 10000}"

        tool_match = self.tool_matcher.find_tool_match(
            step_method=step.get("method", ""),
            step_description=step.get("description", ""),
            parameters=step.get("parameters", {}),
            user_data_context=user_context
        )

        code_result = self.code_generator.generate_code(step, tool_match, user_context)
        validation = self.code_generator.validate_code(code_result.get("code", ""), code_result.get("imports", []))

        return StepExecution(
            step_id=step_id,
            step_method=step.get("method", ""),
            step_description=step.get("description", ""),
            tool_matched=tool_match.get("tool_name"),
            match_type=tool_match.get("match_type", "none"),
            confidence=tool_match.get("confidence", 0.0),
            code=code_result.get("code", ""),
            imports=code_result.get("imports", []),
            execution_mode=code_result.get("execution_mode", "unknown"),
            code_valid=validation.get("valid", False),
            code_warnings=validation.get("warnings", []),
            environment_setup=code_result.get("environment_setup", {})
        )