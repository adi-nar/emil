"""Layer 3 - Auditor
Selects appropriate tools for each step, decides tool vs code vs hybrid approach.
Generates ExecutionManifest for Layer 4 (Executor).
"""

from .main import run_auditor
from .models import (
    AuditedStep,
    ExecutionManifest,
    EnvironmentSetup,
)

__all__ = [
    "run_auditor",
    "AuditedStep",
    "ExecutionManifest",
    "EnvironmentSetup",
]