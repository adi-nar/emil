# Validator — arXiv Search
# Version: 5.0 | Layer: 1 (Validator) | Read by: Validator LLM

---

## Overview

This document explains how to use `query_arxiv` to find papers on arXiv. Use for PREPRINTS and cutting-edge research not yet published in journals.

---

## The query_arxiv Function

From Biomni's tool_description/literature.py:

```python
def query_arxiv(query: str, max_papers: int = 10) -> str:
    """
    Query arXiv for papers based on the search query.
    
    Returns:
    - Formatted: Title + Summary for each paper
    """
```

---

## Usage in Validator

### When to Use arXiv

- Looking for cutting-edge research (may not be in PubMed yet)
- Finding recentmethod developments
- When you need FAST access to methodology
- Particularly useful for computational biology papers

### Query Construction

| Claim Type | Query Template | Example |
|------------|----------------|---------|
| method_param | "method name implementation" | "BBKNN single cell" |
| finding | "biological finding" | "single cell lupus" |
| comparison | "method comparison" | "batch correction comparison" |
| protocol_step | "analysis pipeline" | "single cell analysis pipeline" |

---

## Example Queries

### Cutting-edge method

```
Query: "BBKNN batch correction"
```

Returns recent arXiv preprints on this method.

### New findings

```
Query: "single cell lupus immune"
```

Finds newest preprints.

---

## Processing Results

### Parse Response

```
Title: Fast Batch Effect Correction for Single-Cell RNA-seq
Summary: We present a new method...
```

### Extract Information

- Title
- Summary (contains methodology)
- Note: May not have full paper structure

### Cross-Reference

- Use title to check if published in journal
- arXiv often precedes journal publication

---

## Integration

arXiv is the FOURTH (final) search method:

```
Per Claim Search:
├── 1. Gemini Grounding
├── 2. query_pubmed
├── 3. query_scholar
└── 4. query_arxiv → Preprints only
```

---

## Output Format

```json
{
  "claim_id": int,
  "search_method": "arxiv",
  "query_used": "string",
  "papers_found": [
    {
      "title": "string",
      "summary": "string",
      "likely_published": boolean,
      "published_journal": "string or null"
    }
  ],
  "total_found": int
}
```

---

## Critical Notes

1. **Preprints only** - Papers not yet peer-reviewed
2. **Cutting-edge** - May have novel methods
3. **Check publication status** - Often later published in journals
4. **May have less detail** - Summaries can be brief
5. **Good for methods** - Often includes code/methodology

---

## Related Files

- `config/validator/search_grounding.md` - Primary search
- `config/validator/search_pubmed.md` - Secondary
- `config/validator/search_scholar.md` - Tertiary