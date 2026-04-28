# Validator — Wiki Lookup
# Version: 5.0 | Layer: 1 (Validator) | Read by: Validator LLM

---

## Overview

The Wiki contains previously validated findings, methods, and tools. This serves as a fast check before doing web searches.

---

## Wiki Structure for Lookup

```
wiki/
├── domains/{domain}/
│   ├── methods.md      ← Validated methods
│   ├── findings.md    ← Validated findings
│   └── failed_approaches.md
├── tools/{tool_name}.md
└── log.md
```

---

## Lookup Process

### 1. Check Methods

For method_param claims:
- Search wiki/domains/{domain}/methods.md
- Look for methods with same name
- Extract parameters that worked previously

### 2. Check Findings

For finding claims:
- Search wiki/domains/{domain}/findings.md
- Look for corroborating findings

### 3. Check Tools

Search wiki/tools/{tool}.md for tool-specific parameters.

### 4. Check Failed Approaches

Avoid methods in wiki/domains/{domain}/failed_approaches.md

---

## Caching

Wiki lookups are cached for 1 hour (same domain/claim query).

---

## Output Schema

```json
{
  "claim_id": int,
  "wiki_searched": boolean,
  "hits": [
    {
      "page": "string",
      "content": "string",
      "relevance": "high | medium | low",
      "session_date": "string"
    }
  ],
  "contradictions": ["string"],
  "used_for_validation": boolean
}
```

---

## Critical Notes

1. **Fast check** - Before web search
2. **Previous sessions** - Based on past validations
3. **Can contradict** - If new papers contradict wiki, flag it

---

## Related Files

- `config/wiki_writer/guide.md` - How wiki is written
- `config/validator/workflow_extraction.md` - New findings to add