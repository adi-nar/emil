# Executor — A1 Extensions
# Version: 5.0 | Layer: 4 (Executor) | Read by: Executor LLM
# CRITICAL: This defines what's DIFFERENT from Biomni A1

---

## Overview

This document defines what's REUSED from Biomni A1 and what's ADDED as Emil-specific extensions.

---

## What is REUSED from A1

### Core Mechanisms
```
- LangGraph workflow: generate → execute → generate
- run_python_repl: Execute Python code
- run_r_code: Execute R code
- run_bash_script: Execute shell commands
- run_with_timeout: Timeout handling
- Self-critic evaluation
- Error handling with retry
```

### How It Works
The A1 agent uses LangGraph to maintain state across the think→act→observe→repeat loop. We reuse this structure.

---

## What is ADDED (Emil Extensions)

### 1. EVIDENCE-AWARE CODE GENERATION
```python
# Generated code includes:
# - PMID citations in comments
# - Parameter values directly from papers

# Example:
import scanpy as sc
# Based on PMID:38512345
# Parameters from: BBKNN batch correction
n_pcs = 20  # PMID:38512345
```

### 2. CONFIDENCE-AWARE ITERATION
```python
# Max iterations based on Validator confidence:
# - HIGH (0.85+): max 5 iterations
# - LOW (0.4-0.6): max 15 iterations
# - MEDIUM: max 10 iterations (default)
```

### 3. CROSS-STEP CONTEXT
```python
# Pass context between steps:
context = {
    "previous_tools": ["create_harmony_embeddings_scRNA"],
    "previous_methods": ["BBKNN with n_pcs=20"],
    "data_state": {...}
}

# Step 2 knows: "Used BBKNN, don't switch to Harmony without reason"
```

### 4. APPROACH-AWARE GENERATION
```python
# If hybrid:
# - Tool portion: call existing function
# - Code portion: generate wrapper/parameter logic

# If code only:
# - Generate full implementation
```

### 5. PARAMETER PINNING
```python
# Use EXACT parameters from validated papers
# Cite source in code
result = tool.execute(
    n_pcs=20,  # PMID:38512345
    neighbors=5  # PMID:38512345
)
```

---

## Guardrails (What's Added)

### Health Checker
- Verify data exists before execution
- Verify tools are available
- Validate parameters match tool schemas

### Token Budgeter
- Track running token count
- Fail fast if approaching limit
- Compress observation traces (>2000 tokens)

### Manifest Validator
- Verify manifest schema before running
- Check step dependencies
- Ensure hardware compatibility

### Trace Logging
- Log each step: inputs, outputs, errors
- Track which PMID/evidence was used
- Save for wiki

---

## Output Schema

```json
{
  "step_results": [
    {
      "step_id": 1,
      "status": "success | failed | escalated",
      "tool_used": "string",
      "code_generated": "string",
      "iterations_used": 5,
      "data_sources_cited": ["pmid1", "pmid2"]
    }
  ],
  "token_usage": {
    "total_tokens": 50000,
    "iterations": 8
  }
}
```

---

## Critical Notes

1. **We extend, don't replace A1** - Use core mechanisms
2. **These extensions make it research-specific** - Not generic CodeAct
3. **Evidence is traced** - Every result links back to source

---

## Related Files

- `config/executor/health_check.md` - Preflight validation
- `config/executor/error_handling.md` - Retry rules
- `config/executor/token_management.md` - Budget handling