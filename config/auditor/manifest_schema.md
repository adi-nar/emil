# Auditor — Manifest Schema
# Version: 5.0 | Layer: 3 (Auditor) | Read by: Executor

---

## Execution Manifest Schema

This is the EXACT format the Executor receives.

```json
{
  "user_data_context": {
    "detected_domain": "genomics",
    "detected_format": "h5ad",
    "domain_score": 0.85
  },
  "steps": [
    {
      "step_id": 1,
      "tool_name": "create_harmony_embeddings_scRNA",
      "source": "L1 | L4 | hybrid",
      "code_to_generate": "string or null",
      "parameters": {
        "adata_filename": "data.h5ad",
        "batch_key": "patient_id",
        "data_dir": "./data"
      },
      "fallback": "L4: custom code if tool fails",
      "hardware_compatible": true,
      "source_pmid": "38512345",
      "relevance_to_user_data": "Method validated on similar scRNA data"
    }
  ],
  "import_block": "from biomni.tool.genomics import ...",
  "estimated_runtime": "5-10 minutes",
  "token_budget_estimate": 15000
}
```

---

## Field Definitions

| Field | Type | Description |
|-------|------|-------------|
| user_data_context | object | Passed through from Validator |
| steps | array | Execution steps |
| import_block | string | Import statements |
| estimated_runtime | string | Time estimate |
| token_budget_estimate | int | Expected token usage |

---

## What Executor Does

1. Validates manifest schema
2. Performs pre-flight checks
3. Executes steps in order
4. Handles retries
5. Returns results

---

## Related Files

- `config/executor/health_check.md` - Pre-flight validation