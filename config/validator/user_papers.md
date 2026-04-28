# Validator — User Uploaded Papers Processing
# Version: 5.0 | Layer: 1 (Validator) | Read by: Validator LLM

---

## Overview

If the user uploads their own papers (PDFs, etc.), process them for methodology extraction using the same workflow extraction rules.

---

## Supported Formats

| Format | Processing Method |
|--------|-------------------|
| .pdf | Extract text via PDF parser |
| .txt | Direct text |
| .md | Direct markdown |

---

## Processing Steps

### 1. Load User Papers

Accept files from user upload path.

### 2. Extract Text

For PDFs, use extraction tool or function to get text.

### 3. Apply Workflow Extraction

Use the SAME extraction rules from `config/validator/workflow_extraction.md`:

- Extract methodology
- Extract parameters
- Extract workflow steps
- Extract dataset info

### 4. Integrate with Other Sources

User papers are treated with EQUAL importance to search results.

---

## Output Schema

```json
{
  "user_uploads": [
    {
      "filename": "string",
      "format": "string",
      "pmid": "string or user_provided_id",
      "extracted_workflow": {},
      "integrated_with_search": boolean
    }
  ]
}
```

---

## Critical Notes

1. **Same extraction rules** - Use workflow_extraction.md exactly
2. **Equal weight** - User papers are not more/less authoritative
3. **May have user-specific context** - Note this in relevance

---

## Related Files

- `config/validator/workflow_extraction.md` - Extraction rules
- `config/validator/user_data_inspection.md` - Context for user data