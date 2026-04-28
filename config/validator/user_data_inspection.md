# Validator — User Data Inspection (3-Tier System)
# Version: 5.0 | Layer: 1 (Validator) | Read by: Validator LLM
# CRITICAL: This is the REVERSED flow - starts from user data, not papers

---

## Overview

This defines the 3-tier system for inspecting user's uploaded data. The key innovation is that we DON'T match user data to papers - we find papers that apply TO the user's data context.

---

## User Data Inspection Pipeline (3 Tiers)

### TIER 1: FORMAT DETECTION (Automated, No LLM)

**Purpose:** Automatically detect file format and basic metadata

**Process:**
1. Detect file extension: `.h5ad`, `.csv`, `.tsv`, `.bam`, `.dcm`, `.vcf`, etc.
2. For known formats, get basic metadata:
   - For .h5ad: try to read obs/var shape
   - For .csv/.tsv: sample first few rows
   - For binary: detect file type signature
3. Output: {format, shape, sample_columns, encoding_info}

**Output Schema:**
```json
{
  "tier": 1,
  "detected_format": "string - e.g., h5ad, csv, bam, dcm",
  "shape": {"rows": int, "columns": int} or null,
  "sample_columns": ["string"] or null,
  "file_size_bytes": int,
  "detection_method": "extension | signature | content"
}
```

---

### TIER 2: LLM REASONING (Uses Current Validator LLM)

**Purpose:** Determine 2-3 likely Biomni domains based on format + content sample

**Input:** Tier 1 output

**Prompt Template:**
```
I've detected a data file with the following properties:
- Format: {format}
- Shape: {shape}
- Sample columns: {sample_columns}

Based on this, what are the 2-3 most likely Biomni domains this data could belong to?
Consider:
- What type of analysis would this data support?
- What tools in tool_description/ would work with this format?
- What domain does this data structure typically correspond to?

Return a JSON list of candidate domains from: genomics, immunology, pharmacology, biochemistry, cell_biology, cancer_biology, microbiology, molecular_biology, systems_biology, bioimaging, biophysics, pathology, physiology, bioengineering, synthetic_biology

Example output format:
{"candidate_domains": ["genomics", "immunology", "cell_biology"]}
```

**Output Schema:**
```json
{
  "tier": 2,
  "candidate_domains": ["string - biomni domain names"],
  "reasoning": "string - why these domains",
  "confidence": float,
  "alternative_interpretations": ["string"]
}
```

**IMPORTANT:** This uses the CURRENT layer's LLM - no extra API call needed.

---

### TIER 3: TOOL REGISTRY CROSS-REFERENCE

**Purpose:** Verify which domain matches best by checking tool compatibility

**Process:**
1. For each candidate domain from Tier 2:
   - Load: tool_description/{domain}.py
   - Check: Do required_parameters match user data format?
   - Score: How many tools can handle this data?
2. Select the highest-scoring domain

**Scoring Algorithm:**
```
score = (exact_matches * 2) + (partial_matches * 1)
```

Where:
- exact_matches = tools whose required parameters match user data structure
- partial_matches = tools that could work with adaptation

**Output Schema:**
```json
{
  "tier": 3,
  "detected_domain": "string - primary domain",
  "domain_score": float,
  "matched_tools": [
    {
      "tool_name": "string",
      "match_type": "exact | partial",
      "required_params": {},
      "user_data_satisfies": bool
    }
  ],
  "alternative_domains": [
    {
      "domain": "string",
      "score": float,
      "matched_tools": []
    }
  ]
}
```

---

## Complete User Data Context Output

After all 3 tiers, the combined output:

```json
{
  "user_data_context": {
    "tier1_detection": {
      "detected_format": "h5ad",
      "shape": {"rows": 15000, "columns": 20000},
      "sample_columns": ["patient_id", "condition", "cell_type"],
      "file_size_bytes": 500000000
    },
    "tier2_reasoning": {
      "candidate_domains": ["genomics", "cell_biology", "immunology"],
      "reasoning": "h5ad with cell-level data suggests single-cell analysis",
      "confidence": 0.9
    },
    "tier3_verification": {
      "detected_domain": "genomics",
      "domain_score": 0.85,
      "matched_tools": [
        {
          "tool_name": "annotate_celltype_scRNA",
          "match_type": "exact",
          "required_params": {"adata_filename": "string"},
          "user_data_satisfies": true
        },
        {
          "tool_name": "create_scvi_embeddings_scRNA",
          "match_type": "exact",
          "required_params": {"adata_filename": "string"},
          "user_data_satisfies": true
        }
      ],
      "alternative_domains": [
        {"domain": "cell_biology", "score": 0.4, "matched_tools": []},
        {"domain": "immunology", "score": 0.3, "matched_tools": []}
      ]
    },
    "summary": {
      "format": "h5ad",
      "domain": "genomics",
      "subdomain": "scRNA-seq",
      "confidence": 0.85,
      "compatible_tools_count": 15,
      "ready_for_analysis": true
    }
  }
}
```

---

## Special Cases

### Case 1: Unknown/Novel Format

If Tier 1 detects unknown format:
```
→ Flag as "unknown format"
→ In Tier 2, ask LLM: "What could this be?"
→ In Tier 3, try ALL domain tool descriptions
→ If no matches, output: "domain: unknown, ready_for_analysis: false"
```

### Case 2: Multiple Valid Domains

If Tier 3 shows similar scores:
```
→ domain_1 score: 0.7 (8 tools)
→ domain_2 score: 0.65 (7 tools)
→ Output BOTH as valid domains
→ Planner will need to decide based on analysis goal
```

### Case 3: User Specifies Domain

If user provides explicit domain info:
```
→ Accept user's domain as PRIMARY
→ Still run tiers for validation
→ If conflict, show warning but respect user preference
```

### Case 4: No Tools Match

If Tier 3 finds no compatible tools:
```
→ Output: domain detected but ready_for_analysis: false
→ Include "custom code would be needed" in notes
→ Pass to Auditor with: approach_type: "code" (not "tool")
```


## Critical Notes

1. **This MUST run before paper search** - User data context filters the search
2. **Uses CURRENT layer's LLM** - No extra API call for Tier 2
3. **Tool registry is the verifier** - Tier 3 confirms domain via actual tools
4. **This context PASSES through** - Goes to Planner, Auditor, Executor
5. **If no match, flag appropriately** - Don't force analysis on incompatible data

---

## Related Files

- `config/validator/search_grounding.md` - Search filtered by this context
- `config/validator/workflow_extraction.md` - Extract papers relevant to detected domain
- `config/planner/user_data_context.md` - Receives this context
- `config/auditor/tool_matching.md` - Uses this for tool selection