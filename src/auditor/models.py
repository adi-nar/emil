"""Layer 3 - Auditor Models
Pydantic models for Auditor data structures.
"""

from typing import Any
from pydantic import BaseModel, Field


class EnvironmentSetup(BaseModel):
    """Environment setup requirements for a step."""

    packages: list[str] = Field(default_factory=list)
    models: list[str] = Field(default_factory=list)
    databases: list[str] = Field(default_factory=list)
    system_deps: list[str] = Field(default_factory=list)
    hardware: dict[str, str] = Field(default_factory=dict)
    environment_vars: dict[str, str] = Field(default_factory=dict)


class AuditedStep(BaseModel):
    """A single step in the execution manifest."""

    step_id: int
    tool_name: str | None = None
    approach_type: str = "hybrid"  # tool, code, hybrid
    tool_code: str | None = None
    custom_code: str | None = None
    environment_setup: EnvironmentSetup = Field(default_factory=EnvironmentSetup)
    parameters: dict[str, Any] = Field(default_factory=dict)
    fallback: str | None = None
    source_papers: list[str] = Field(default_factory=list)
    relevance_to_user_data: str = ""
    hardware_compatible: bool = True


class ExecutionManifest(BaseModel):
    """Complete execution manifest for Layer 4 (Executor)."""

    plan_id: str
    user_data_context: dict[str, Any] = Field(default_factory=dict)
    steps: list[AuditedStep] = Field(default_factory=list)
    import_block: str = ""
    estimated_runtime: str = "unknown"
    token_budget_estimate: int = 0
    metadata: dict[str, Any] = Field(default_factory=dict)


class PlanStepInput(BaseModel):
    """Input step from Layer 2 Planner."""

    step_id: int
    description: str
    method: str
    parameters: dict[str, Any] = Field(default_factory=dict)
    approach_type: str = "hybrid"
    source_papers: list[str] = Field(default_factory=list)
    data_required: list[str] = Field(default_factory=list)
    relevance_to_user_data: str = ""


class PlanInput(BaseModel):
    """Input from Layer 2 Planner."""

    plan_id: str
    user_data_context: dict[str, Any] = Field(default_factory=dict)
    steps: list[PlanStepInput] = Field(default_factory=list)
    overall_feasibility: str = "medium"
    feasibility_details: dict[str, Any] = Field(default_factory=dict)


class StepExecution(BaseModel):
    """Execution details for a single step in the manifest."""

    step_id: str
    step_method: str
    step_description: str
    tool_matched: str | None = None
    match_type: str = "none"
    confidence: float = 0.0
    code: str = ""
    imports: list[str] = Field(default_factory=list)
    execution_mode: str = "unknown"
    code_valid: bool = False
    code_warnings: list[str] = Field(default_factory=list)
    environment_setup: dict[str, Any] = Field(default_factory=dict)


class AuditManifest(BaseModel):
    """Alias for ExecutionManifest for backward compatibility."""

    manifest_id: str
    source_papers: list[str] = Field(default_factory=list)
    total_steps: int = 0
    environment_setup: dict[str, Any] = Field(default_factory=dict)
    step_executions: list[StepExecution] = Field(default_factory=list)
    execution_order: list[str] = Field(default_factory=list)
    user_domain: str = "unknown"


class AuditResult(BaseModel):
    """Result from the Auditor layer."""

    valid: bool = False
    confidence: float = 0.0
    decisions: list[dict[str, Any]] = Field(default_factory=list)
    manifest: AuditManifest | None = None
    warnings: list[str] = Field(default_factory=list)