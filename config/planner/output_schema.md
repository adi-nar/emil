# Planner — Output Schema
# Version: 5.0 | Layer: 2 (Planner) | Read by: Auditor

---

## Planner Output Schema

This is the EXACT format the Auditor receives.

```json
{
  "plan_id": "string",
  "user_data_context": {
    "detected_domain": "genomics",
    "detected_format": "h5ad",
    "domain_score": 0.85,
    "matched_tools": []
  },
  "steps": [
    {
      "step_id": 1,
      "claim_id": 0,
      "description": "Batch correction using BBKNN",
      "parameters": {"n_pcs": 20, "neighbors_within_batch": 5},
      "approach_type": "tool | code | hybrid",
      "source_papers": ["pmid1", "pmid2"],
      "data_required": ["adata.h5ad"],
      "user_data_provided": true,
      "relevance_to_user_data": "Method validated on similar scRNA-seq data"
    }
  ],
  "missing_data": ["cell_type_annotations"],
  "overall_feasibility": "high | medium | low"
}
```

---

## Field Definitions

| Field | Type | Description |
|-------|------|-------------|
| plan_id | string | Unique identifier |
| user_data_context | object | From Validator |
| steps | array | Ordered execution steps |
| missing_data | array | Data user needs to provide |
| overall_feasibility | string | high/medium/low |

---

## Auditor Uses This To:

1. Match to tool registry
2. Determine tool vs code vs hybrid
3. Check hardware compatibility
4. Build execution manifest

---

## Related Files

- `config/auditor/manifest_schema.md` - What Auditor outputs
- `config/validator/user_data_context.md` - What Planner receives