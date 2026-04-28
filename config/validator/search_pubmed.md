# Validator — PubMed Search
# Version: 5.0 | Layer: 1 (Validator) | Read by: Validator LLM

---

## Overview

This document explains how to use the Biomni `query_pubmed` function to search PubMed for research papers. This is the STRUCTURED API method - it returns formatted data but searches a specific database.

---

## The query_pubmed Function

From Biomni's tool_description/literature.py:

```python
def query_pubmed(query: str, max_papers: int = 10, max_retries: int = 3) -> str:
    """
    Query PubMed for papers based on the provided search query.
    
    Parameters:
    - query: The search query string
    - max_papers: Maximum number of papers to retrieve (default: 10)
    - max_retries: Maximum retry attempts (default: 3)
    
    Returns:
    - Formatted string with: Title, Abstract, Journal for each paper
    """
```

---

## Usage in Validator

### When to Use PubMed

- When you need EXACT PubMed IDs for citation
- When you need structured abstracts
- When grounding didn't find specific papers
- As a SECONDARY source to Grounding

### Query Construction

Construct effective PubMed queries:

| Claim Type | Query Template | Example |
|------------|----------------|---------|
| method_param | "[method name] AND [parameters]" | "BBKNN AND n_pcs[20]" |
| finding | "[biological finding] AND [context]" | "B cell clusters lupus" |
| comparison | "[method A] AND [method B] AND comparison" | "BBKNN AND Harmony AND comparison" |
| protocol_step | "[step name] AND [pipeline]" | "batch correction AND single-cell" |

### PubMed Search Tips

1. **Use field tags**: [tiab] = title/abstract
2. **Date filters**: ("2022/01/01"[PDAT] : "3000/12/31"[PDAT])
3. **Boolean operators**: AND, OR, NOT
4. **Truncation**: Use * for wildcards

---

## Example Queries by Claim Type

### For method_param: BBKNN with n_pcs=20

```
Query: "BBKNN[Title/Abstract] AND batch correction[Title/Abstract] AND 2022:2024[PDAT]"
```

Expected return:
```
Title: Batch effects correction in single-cell RNA-seq using BBKNN
Abstract: We present BBKNN, a...
Journal: Nature Methods, 2023
---
Title: Comparative analysis of batch correction methods
Abstract: Here we compare BBKNN and Harmony...
Genome Biology, 2023
```

### For finding: Lupus B cell findings

```
Query: "lupus[Title/Abstract] AND B cell[Title/Abstract] AND single-cell[Title/Abstract] AND 2022:2024[PDAT]"
```

### For comparison: BBKNN vs Harmony

```
Query: "(BBKNN[Title/Abstract] OR Harmony[Title/Abstract]) AND batch correction[Title/Abstract] AND comparison[Title/Abstract] AND 2022:2024[PDAT]"
```

---

## Processing PubMed Results

### Step 1: Parse the Response

The function returns a formatted string. Parse it into structured data:

```json
{
  "papers": [
    {
      "title": "string",
      "abstract": "string",
      "journal": "string"
    }
  ]
}
```

### Step 2: Extract PMIDs

- PMIDs may be in the result or need to be extracted from URLs
- Note: The query_pubmed function doesn't return PMIDs by default - you may need to search by title to get PMIDs

### Step 3: Get Full Paper Details

For key papers found, use the workflow extraction to get complete methodology.

---

## Integration with Other Methods

PubMed is ONE OF FOUR search methods:

```
Per Claim Search:
├── 1. Gemini Grounding → Primary (synthesized + recent)
├── 2. query_pubmed → Secondary (exact PMIDs + abstracts)
├── 3. query_scholar → Tertiary (academic papers)
└── 4. query_arxiv → Quaternary (preprints)
```

---

## Output Format

```json
{
  "claim_id": int,
  "search_method": "pubmed",
  "query_used": "string",
  "papers_found": [
    {
      "pmid": "string or null",
      "title": "string",
      "abstract": "string",
      "journal": "string",
      "relevance": "high | medium | low"
    }
  ],
  "total_found": int,
  "used_for_workflow_extraction": boolean
}
```

---

## Rate Limiting

- PubMed has rate limits
- Use retries with exponential backoff (built into function)
- Max 10 papers per query to reduce load
- Cache results if same query might be needed

---

## Critical Notes

1. **Use as SECONDARY** - Run Grounding first, then PubMed for exact data
2. **Get PMIDs** - Essential for citation tracking
3. **Parse abstracts** - These contain methodology details
4. **Date filters** - Always include recent years
5. **Combine with grounding** - PubMed + Grounding together = best coverage

---

## Related Files

- `config/validator/search_grounding.md` - Primary search method
- `config/validator/search_scholar.md` - Alternative search
- `config/validator/search_arxiv.md` - For preprints
- `config/validator/workflow_extraction.md` - Extract methodology from papers