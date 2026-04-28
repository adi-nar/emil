# Planner — User Data Context
# Version: 5.0 | Layer: 2 (Planner) | Read by: Planner LLM

---

## User Data Context (Passed from Validator)

The Planner receives detailed user data context:

```json
{
  "user_data_context": {
    "tier1_detection": {
      "detected_format": "h5ad",
      "shape": {"rows": 15000, "columns": 20000}
    },
    "tier2_reasoning": {
      "candidate_domains": ["genomics", "cell_biology"]
    },
    "tier3_verification": {
      "detected_domain": "genomics",
      "domain_score": 0.85,
      "matched_tools": []
    },
    "summary": {
      "format": "h5ad",
      "domain": "genomics",
      "subdomain": "scRNA-seq"
    }
  }
}
```

---

## How Planner Uses This

1. **Domain Awareness:**
   - Knows what domain the data belongs to
   - Can filter approaches by domain

2. **Tool Compatibility:**
   - Can check if plan steps match available tools
   - Can identify if tool exists for this data format

3. **Gap Analysis:**
   - Compares what steps need vs what user data provides
   - Flags missing data

---

## Output Integration

This context flows through to:
- Auditor → for tool selection
- Executor → for execution

---

## Related Files

- `config/validator/user_data_context.md` - Context output
- `config/validator/user_data_inspection.md` - How context is created