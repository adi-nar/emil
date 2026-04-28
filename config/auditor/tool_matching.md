# Auditor — Tool Matching Guide
# Version: 5.0 | Layer: 3 (Auditor) | Read by: Auditor LLM

---

## Overview

This guide explains how to search the Biomni tool registry to find matching tools for each planned step.

---

## Tool Registry Location

```
config/auditor_tools.md
OR
biomni/tool/tool_description/*.py
```

The Auditor reads tool descriptions to find matches.

---

## Matching Process

### Step 1: Extract Requirements

From the Plan step:
- Method name (e.g., "BBKNN")
- Parameters (e.g., n_pcs=20)
- Domain (e.g., genomics)

### Step 2: Search Tool Registry

Search for:
- Exact tool name match
- Similar tool names
- Tools in the same domain

### Step 3: Score Matches

**Scoring:**
- Exact name match + params match = 1.0
- Exact name match = 0.8
- Similar name = 0.5
- Same domain = 0.3

### Step 4: Select Best Match

Select highest-scoring tool.

---

## Example: BBKNN

Plan says: "Use BBKNN with n_pcs=20"

Search in tool_description/genomics.py:
- Find: `bbknn` or similar
- Check parameters

Match: create_harmony_embeddings is NOT a match (wrong method)
Match: BBKNN-related tools (if exist)

---

## Output Schema

```json
{
  "step_id": 1,
  "tool_search query": "BBKNN",
  "candidate_tools": [
    {
      "name": "string",
      "score": 0.8,
      "parameters_match": "exact | partial | none"
    }
  ],
  "best_match": "tool_name or null"
}
```

---

## If No Match

If no tool found → DEFAULT to hybrid approach.

---

## Critical Notes

1. **Use exact names** - Match method names exactly
2. **Consider hybrid** - Even partial matches can go hybrid
3. **Score objectively** - Don't force matches

---

## Related Files

- `config/auditor/decision_matrix.md` - Tool vs code vs hybrid
- `config/auditor/manifest_schema.md` - Final output