# Planner — Decision Guide
# Version: 5.0 | Layer: 2 (Planner) | Read by: Planner LLM

---

## Overview

This guide defines how to select the best approach from the validated papers for each claim.

---

## Input from Validator

The Planner receives:
- Validated claims with workflow_comparison
- Approach recommendations from each paper
- Supporting papers with detailed workflows
- User data context

---

## Approach Selection Logic

### Step 1: Analyze Workflow Comparison

Review all approaches from workflow_comparison:

```json
{
  "approach_1": {
    "pmid": "38512345",
    "method": "BBKNN",
    "parameters": {"n_pcs": 20},
    "supporting_papers": 3,
    "confidence": 0.9,
    "consensus": true
  },
  "approach_2": {
    "pmid": "38234567",
    "method": "Harmony", 
    "parameters": {"theta": 2.0},
    "supporting_papers": 1,
    "confidence": 0.6,
    "consensus": false
  }
}
```

### Step 2: Select Best Approach

**Decision Rules:**

1. **If consensus (3+ papers agree):** Use that approach
2. **If no consensus:**
   - Compare confidence scores
   - Consider dataset_specific_notes
   - Factor in user data compatibility
3. **If contradictory:**
   - Flag for high priority
   - May need to try multiple approaches

### Step 3: Determine Approach Type

From `config/audit/decision_matrix.md`:
- `tool` - Exact tool match
- `hybrid` - Tool with modifications (DEFAULT)
- `code` - Generate full code

---

## Output Schema for Planner

```json
{
  "plan_id": "string",
  "user_data_context": {},
  "steps": [
    {
      "step_id": 1,
      "description": "Batch correction using BBKNN",
      "parameters": {"n_pcs": 20},
      "approach_type": "tool | code | hybrid",
      "source_papers": ["pmid1", "pmid2"],
      "data_required": ["adata.h5ad"],
      "relevance_to_user_data": "string"
    }
  ],
  "overall_feasibility": "high | medium | low"
}
```

---

## Critical Notes

1. **Use consensus** - 3+ papers agreeing is strong signal
2. **Consider user data** - Adapt based on detected domain
3. **Hybrid default** - Safer unless exact tool match

---

## Related Files

- `config/validator/workflow_extraction.md` - What goes into comparison
- `config/auditor/decision_matrix.md` - Tool selection