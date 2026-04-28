# Validator — Scholar Search
# Version: 5.0 | Layer: 1 (Validator) | Read by: Validator LLM

---

## Overview

This document explains how to use the Biomni `query_scholar` function to search Google Scholar. Use this as a SUPPLEMENTAL method when other searches don't yield sufficient results.

---

## The query_scholar Function

From Biomni's tool_description/literature.py:

```python
def query_scholar(query: str) -> str:
    """
    Query Google Scholar for papers based on the provided search query.
    
    Returns:
    - Formatted: Title, Year, Venue, Abstract
    """
```

**Limitation:** Returns only the FIRST result (use sparingly).

---

## Usage in Validator

### When to Use Scholar

- When Grounding and PubMed don't find relevant papers
- When looking for highly cited foundational papers
- When searching for review articles
- As a LAST RESORT before concluding "no papers found"

### Query Construction

Same patterns as PubMed, but simpler (no field tags):

| Claim Type | Query Template | Example |
|------------|----------------|---------|
| method_param | "method name parameters" | "BBKNN batch correction n_pcs" |
| finding | "biological finding context" | "lupus B cell scRNA-seq" |
| comparison | "method A vs method B" | "BBKNN vs Harmony batch correction" |
| protocol_step | "pipeline step analysis" | "single-cell RNA-seq pipeline QC" |

---

## Example Queries

### Comprehensive method search

```
Query: "BBKNN batch correction single cell RNA sequencing"
```

Returns: Highest-ranked paper on this topic

### Finding with context

```
Query: "lupus peripheral blood mononuclear cell single cell 2023"
```

---

## Processing Results

### Parse Response

```
Title: Comprehensive analysis of...
Year: 2023
Venue: Nature Immunology
Abstract: Full abstract text here...
```

### What to Extract

- Title
- Year
- Venue (journal/conference)
- Abstract (if available)

### Cross-Reference

- Use title to search in PubMed for PMID
- Use venue to gauge paper quality

---

## Integration

Scholar is the THIRD search method:

```
Per Claim Search:
├── 1. Gemini Grounding → Primary
├── 2. query_pubmed → Secondary
├── 3. query_scholar → Tertiary (use if 1+2 insufficient)
└── 4. query_arxiv → Quaternary (preprints only)
```

---

## Important Limitations

1. **Only returns ONE result** - The most relevant
2. **Rate limiting** - Google heavily limits Scholar
3. **May miss specific papers** - Ranking varies
4. **Use sparingly** - Save for when other methods fail

---

## Output Format

```json
{
  "claim_id": int,
  "search_method": "scholar",
  "query_used": "string",
  "paper_found": {
    "title": "string",
    "year": int,
    "venue": "string",
    "abstract": "string or null"
  },
  "used_for_workflow_extraction": boolean
}
```

---

## Critical Notes

1. **Not primary** - Only use if Grounding + PubMed insufficient
2. **Get full citation** - Title allows cross-reference to PubMed
3. **Check year** - Sometimes returns older foundational papers
4. **May be slow/unavailable** - Have fallback strategy

---

## Related Files

- `config/validator/search_grounding.md` - Primary
- `config/validator/search_pubmed.md` - Secondary
- `config/validator/search_arxiv.md` - For preprints
- `config/validator/workflow_extraction.md` - Process found papers