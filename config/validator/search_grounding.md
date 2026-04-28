# Validator — Gemini Grounding Search
# Version: 5.0 | Layer: 1 (Validator) | Read by: Validator LLM

---

## Overview

This document explains how to use Gemini's native search grounding for finding recent research papers. Gemini grounding provides synthesized answers with sources directly from the web.

---

## What is Gemini Grounding?

Gemini's search grounding integrates Google Search directly into the generation process:
- The model can trigger searches during generation
- Results are synthesized into the response
- Citations are provided for verification
- This is DIFFERENT from just searching and then passing results to the model

---

## Usage in Validator

### When to Use Grounding

Use Gemini Grounding for:
- Finding recent papers (last 2-3 years)
- Getting synthesized summaries of papers
- When you need the model to reason about search results
- As primary search method (always run this)

### When NOT to Use Grounding (Use API methods instead)

- When you need exact PubMed IDs
- When you need to extract structured data
- When the query is very specific (use query_pubmed instead)

---

## Prompt Template for Grounding Search

```
Search for recent research papers on: {claim_text}

Requirements:
- Focus on papers from the last 2-3 years
- Find papers that validate or relate to: {specific_method_or_finding}
- Look for papers that include: {parameters_if_any}
- Domain: {user_data_detected_domain}

Return:
1. Paper titles and years
2. Brief summary of methodology
3. Key parameters if mentioned
4. Relevance to this claim
```

---

## Example Grounding Queries by Claim Type

### For method_param Claims

```
Query: "BBKNN batch correction n_pcs parameter single-cell RNA-seq 2023 2024"
Grounding will find: Recent papers using BBKNN with specific parameters
Outputs: Synthesized summary + links to papers
```

### For finding Claims

```
Query: "single-cell analysis lupus B cell clusters 2023 2024"
Grounding will find: Recent papers on lupus scRNA-seq discoveries
Outputs: Summary of findings + source links
```

### For comparison Claims

```
Query: "BBKNN vs Harmony batch correction single-cell 2023 2024 comparison"
Grounding will find: Papers directly comparing methods
Outputs: Comparison results with methodology
```

### For protocol_step Claims

```
Query: "single-cell RNA-seq analysis pipeline Q C normalization clustering 2024"
Grounding will find: Papers describing complete workflows
Outputs: Step-by-step methodology
```

---

## Processing Grounding Results

After receiving grounding results:

### Step 1: Extract Citation Information
```json
{
  "titles": ["string"],
  "years": [int],
  "url": ["string"],
  "summaries": ["string"]
}
```

### Step 2: Cross-Reference with Other Methods
- Use grounding results to inform what to search in PubMed/Scholar
- If grounding finds a paper, get the PMID and do deep extraction

### Step 3: Extract for Workflow
Pass relevant papers to workflow extraction:
- Extract detailed methodology
- Extract parameters
- Build complete workflow

---

## Combining with Other Search Methods

Grounding is ALWAYS run FIRST (or in parallel with other methods).

```
Search Strategy (per claim):
├── 1. Gemini Grounding (primary)
│   └── Gets recent papers + synthesis
├── 2. query_pubmed (supplemental)
│   └── Gets exact PMIDs + abstracts
├── 3. query_scholar (if needed)
│   └── Academic search if others fail
└── 4. query_arxiv (if relevant)
    └── Preprints if applicable
```

---

## Output Integration

Ground results are integrated with other search methods:

```json
{
  "claim_id": int,
  "grounding_results": [
    {
      "title": "string",
      "year": int,
      "url": "string",
      "summary": "string",
      "relevance_highlight": "string",
      "used_for_workflow": boolean
    }
  ],
  "combined_with": ["pubmed", "scholar", "arxiv"],
  "total_papers_found": int
}
```

---

## Quality Guidelines

### What Makes a Good Grounding Search

1. **Specific query** - Include method name, parameters, domain
2. **Time filter** - Always mention "2023 2024" or "recent"
3. **Context** - Mention user data domain if detected
4. **Parameters** - Include specific values when searching for method_param

### Common Mistakes to Avoid

1. **Too vague query** - "batch correction" instead of "BBKNN batch correction"
2. **No time filter** - Missing "2023 2024"
3. **Ignoring results** - Using grounding but not extracting paper details
4. **Not cross-referencing** - Only using grounding, not checking PubMed

---

## Rate Limiting Considerations

- Gemini 2.5 Flash: 500 requests/day free tier
- Gemini 2.5 Pro: 10-25 requests/day free tier

**Strategy:**
- Use Flash for grounding (high volume)
- Use Pro for reasoning and validation (deep work)
- Batch claims when possible

---

## Critical Notes

1. **Run grounding for EVERY claim** - This is the primary search method
2. **Extract the papers found** - Don't just read the summary, get the actual papers
3. **Cross-reference** - Use grounding to find papers, then validate with other methods
4. **Recent papers** - Grounding is especially valuable for very recent papers not in databases yet

---

## Related Files

- `config/validator/search_pubmed.md` - Complementary PubMed search
- `config/validator/search_scholar.md` - Complementary Scholar search
- `config/validator/search_arxiv.md` - Complementary arXiv search
- `config/validator/workflow_extraction.md` - What to do with found papers