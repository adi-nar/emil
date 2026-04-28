# Auditor — Decision Matrix
# Version: 5.0 | Layer: 3 (Auditor) | Read by: Auditor LLM

---

## Decision Matrix for Tool vs Code Selection

For each planned step, determine the approach:

---

## Scenario-Based Decision

| Scenario | Decision | Implementation |
|----------|----------|-----------------|
| Tool exists + Exact param match | L1 (tool) | Direct tool call |
| Tool exists + Partial params match | hybrid | Tool + parameter wrapper |
| Tool exists + Wrong params from papers | hybrid | Tool + patch parameters |
| Related tool exists | hybrid | Tool base + code adapter |
| No tool exists | L4 (code) | Full code generation |

---

## DEFAULT: hybrid

**IMPORTANT:** The DEFAULT approach is **hybrid** unless there is an exact match. This ensures robustness.

---

## Decision Process

### 1. Is there a tool with exact parameters?

- YES → Use L1 (tool)
- NO → Continue

### 2. Is there a related tool?

- YES → Use hybrid
- NO → Use L4 (code)

---

## Hybrid Implementation

```
hybrid = {
  "tool_component": "existing tool",
  "code_component": "parameter adapter / wrapper / custom logic"
}
```

---

## Output

```json
{
  "step_id": int,
  "decision": "L1 | L4 | hybrid",
  "tool_name": "string or null",
  "code_to_generate": "string or null",
  "rationale": "string"
}
```

---

## Critical Notes

1. **Default to hybrid** - Safer than assuming full tool match
2. **Document reasoning** - Why this decision?
3. **Handle failures** - Include fallback in manifest

---

## Related Files

- `config/auditor/tool_matching.md` - How to find tools
- `config/auditor/manifest_schema.md` - Final output