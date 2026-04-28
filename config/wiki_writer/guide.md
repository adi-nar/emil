# Wiki Writer — Guide
# Version: 5.0 | Layer: 5 (Wiki Writer) | Read by: Wiki Writer LLM

---

## Overview

This guide defines how to update the wiki with session results.

---

## Directory Structure

```
wiki/
├── AGENT.md                    # Schema + conventions
├── index.md                    # Master catalog
├── log.md                      # Session log
├── domains/
│   ├── genomics/
│   │   ├── scRNA-seq/
│   │   │   ├── overview.md
│   │   │   ├── methods.md      # What worked
│   │   │   ├── failed_approaches.md
│   │   │   └── findings.md
│   │   └── [sub_domain].md
│   ├── immunology/
│   │   └── lupus/
│   └── [domain].md
└── tools/
    └── {tool_name}.md
```

---

## Update Operations

### 1. File Session

Path: `sessions/{session_id}/`

Contents:
- Full execution trace
- Layer outputs
- Results

### 2. Update Domain Pages

For each step that succeeded:
- Add to methods.md: "Method X with params Y worked"
- Add to findings.md: "We discovered..."

For failures:
- Add to failed_approaches.md

### 3. Update Tools Pages

For each tool used successfully:
- Record parameters used
- Note any issues

### 4. Append Log

```markdown
## [2026-04-28 14:30] session | query_summary | success
```

### 5. Flag Contradictions

If current findings contradict previous wiki entries:
- Mark with ⚠️ CONFLICT
- Note both perspectives

---

## Formatting Rules

- Use YAML frontmatter
- Include dates, sources
- Cite PMIDs inline
- Use confidence indicators: 🔴🟡🟢

---

## Critical Notes

1. **Append only** - Don't rewrite history
2. **Format consistently** - Use templates
3. **Flag conflicts** - Don't silently overwrite