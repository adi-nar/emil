# Validator — Detailed Workflow Extraction
# Version: 5.0 | Layer: 1 (Validator) | Read by: Validator LLM
# CRITICAL: This defines HOW to extract methodology from research papers

---

## Overview

This is the CORE of the meta-analysis. For each research paper found, we must extract a COMPLETE workflow that includes every detail needed to reproduce the analysis. This extracted workflow is what flows to Planner and Auditor.

---

## What to Extract Per Paper (Complete Schema)

```json
{
  "pmid": "string - PubMed ID",
  "year": "integer - publication year",
  "title": "string - paper title",
  "authors": ["string"],
  "journal": "string",
  "doi": "string",
  "methodology": "string - what was the main approach",
  "parameters": {
    "key": "value - EXACT numeric/boolean values used"
  },
  "tools_used": ["string - tool/package names"],
  "workflow_steps": {
    "step_1": {
      "name": "string - step name",
      "details": {
        "action": "string - what was done",
        "specific_thresholds": {
          "param_name": "exact_value"
        },
        "tool_used": "string - tool/package name",
        "tool_function": "string - specific function called",
        "why_this_way": "string - reasoning from paper",
        "alternative_approaches_considered": ["string"],
        "potential_issues": ["string"],
        "success_indicators": "string",
        "failure_modes": ["string"]
      }
    }
  },
  "dataset_info": {
    "n_cells": "integer or null",
    "n_genes": "integer or null",
    "technology": "string - e.g., 10x Genomics, SMART-seq",
    "tissue": "string",
    "disease": "string",
    "species": "string",
    "sample_size": "integer"
  },
  "findings": "string - key findings from this paper",
  "relevance_to_user_data": "string - why this applies to user's data"
}
```

---

## Step-by-Step Extraction Guide

### Step 1: Basic Metadata

Extract first:
- PMID (from search results or URL)
- Year of publication
- Title
- Authors (if available)
- Journal
- DOI (if available)

### Step 2: Methodology

Identify the MAIN methodology:
- What analysis was performed?
- What was the primary computational approach?
- What biological question was addressed?

Write a 1-2 sentence summary of the methodology.

### Step 3: Parameters (CRITICAL)

For EACH parameter mentioned in the paper:
- Extract EXACT value
- Note the variable name
- Note the context (what it's used for)

**Example:**
```json
{
  "n_pcs": 20,
  "neighbors_within_batch": 5,
  "metric": "angular",
  "approx": true,
  "trim": 50
}
```

DO NOT estimate or infer parameters. Only include what is EXPLICITLY stated in the paper.

### Step 4: Tools Used

List ALL tools/packages mentioned:
- R packages (Seurat, Harmony, scanpy)
- Python packages
- Command-line tools
- Web services/APIs

### Step 5: Workflow Steps (MOST DETAILED PART)

For EACH step in the analysis pipeline:

**A. Step Name**
- Give it a descriptive name
- Example: "Quality Control", "Batch Correction", "Clustering"

**B. Action**
- What was done at this step?
- Example: "Filtered cells based on gene counts and mitochondrial content"

**C. Specific Thresholds (EXACT VALUES)**
- ALL numeric cutoffs
- ALL boolean settings
- Example:
```json
{
  "min_genes_per_cell": 200,
  "max_genes_per_cell": 6000,
  "max_percent_mito": 0.05
}
```

**D. Tool Used**
- What tool was used?
- Example: "Scanpy (scanpy.pp.filter_cells)"

**E. Tool Function**
- Which specific function?
- Example: "pp.filter_cells"

**F. Why This Way**
- What did the authors say about this choice?
- Extract EXACTLY what reasoning they provided.

**G. Alternative Approaches**
- Did the authors mention alternatives they considered?
- Did they compare different approaches?

**H. Potential Issues**
- What limitations did authors note?
- What could go wrong?

**I. Success Indicators**
- How did they know it worked?
- What metrics indicated success?

**J. Failure Modes**
- What could cause failure?
- How did they handle failures?

### Step 6: Dataset Information

Extract ALL available:
```json
{
  "n_cells": 15000,
  "n_genes": 20000,
  "technology": "10x Genomics",
  "tissue": "peripheral blood",
  "disease": "systemic lupus erythematosus",
  "species": "Homo sapiens",
  "sample_size": 10
}
```

If not specified, use null - DO NOT guess.

### Step 7: Findings

Extract the KEY findings:
- What was the main result?
- What did they conclude?
- What was novel?

### Step 8: Relevance to User Data

After all extraction, answer:
- Does this paper's approach apply to the user's data type?
- Can the parameters be transferred?
- What adaptations would be needed?

---

## Example: Complete Extracted Workflow

```json
{
  "pmid": "32747814",
  "year": 2020,
  "title": "BBKNN: Batch effects correction for single-cell RNA-seq",
  "methodology": "BBKNN batch correction using k-nearest neighbors graph",
  "parameters": {
    "n_pcs": 20,
    "neighbors_within_batch": 5,
    "metric": "angular",
    "approx": true
  },
  "tools_used": ["scanpy", "bbknn", "pandas", "numpy"],
  "workflow_steps": {
    "step_1": {
      "name": "Quality Control",
      "details": {
        "action": "Filtered cells based on gene counts and mitochondrial content",
        "specific_thresholds": {
          "min_genes_per_cell": 200,
          "max_genes_per_cell": 6000,
          "max_percent_mito": 0.05
        },
        "tool_used": "scanpy",
        "tool_function": "pp.filter_cells",
        "why_this_way": "Standard QC thresholds to remove low-quality cells",
        "alternative_approaches_considered": ["more aggressive filtering", "less aggressive filtering"],
        "potential_issues": ["may filter out rare cell types", "may retain dying cells"],
        "success_indicators": "n_genes > 200, percent_mito < 5%",
        "failure_modes": ["filtering too aggressively loses rare populations"]
      }
    },
    "step_2": {
      "name": "Normalization",
      "details": {
        "action": "Log-normalized gene expression",
        "specific_thresholds": {
          "target_sum": 10000
        },
        "tool_used": "scanpy",
        "tool_function": "pp.normalize_total",
        "why_this_way": "Standard log-normalization for scRNA-seq",
        "alternative_approaches_considered": ["SCTransform"],
        "potential_issues": ["none significant"],
        "success_indicators": "Library size normalized to 10,000",
        "failure_modes": []
      }
    },
    "step_3": {
      "name": "Batch Correction",
      "details": {
        "action": "Applied BBKNN to correct batch effects across samples",
        "specific_thresholds": {
          "n_pcs": 20,
          "neighbors_within_batch": 5,
          "metric": "angular"
        },
        "tool_used": "bbknn",
        "tool_function": "bbknn.bbknn",
        "why_this_way": "BBKNN outperformed Harmony in preservation of rare cell types (from paper comparison)",
        "alternative_approaches_considered": ["Harmony", "CCA", "RPCA"],
        "potential_issues": ["may over-correct if batches are biologically distinct"],
        "success_indicators": "Batch effect removed, rare cell types preserved",
        "failure_modes": ["over-correction removes biological signal"]
      }
    },
    "step_4": {
      "name": "Clustering",
      "details": {
        "action": "Leiden clustering on BBKNN-corrected graph",
        "specific_thresholds": {
          "resolution": 1.0
        },
        "tool_used": "scanpy",
        "tool_function": "tl.leiden",
        "why_this_way": "Leiden produces more stable clusters than Louvain",
        "alternative_approaches_considered": ["Louvain clustering"],
        "potential_issues": ["resolution too high splits genuine clusters"],
        "success_indicators": "biologically meaningful cluster assignment",
        "failure_modes": ["resolution parameter unsuitable for dataset"]
      }
    }
  },
  "dataset_info": {
    "n_cells": 15000,
    "n_genes": 20000,
    "technology": "10x Genomics",
    "tissue": "peripheral blood",
    "disease": "systemic lupus erythematosus",
    "species": "Homo sapiens",
    "sample_size": 8
  },
  "findings": "BBKNN preserves rare cell populations better than Harmony while effectively removing batch effects",
  "relevance_to_user_data": "Paper uses 10x scRNA from lupus PBMC - highly relevant. Parameters can be adapted."
}
```

---

## Quality Checklist

Before finalizing extraction, verify:

- [ ] All parameters extracted with EXACT values
- [ ] Every workflow step has details section
- [ ] Dataset info extracted (use null if not specified)
- [ ] Tool names AND function names captured
- [ ] Why this way reasoning captured from paper
- [ ] Relevance to user data evaluated
- [ ] No invented/estimated values - only what's explicitly stated

---

## Critical Rules

1. **ONLY extract what's explicitly stated** - Never estimate or infer
2. **EXACT parameter values** - Not "around 20" but "20"
3. **Complete steps** - Don't skip any step in the pipeline
4. **Tool + function** - Both package name AND specific function
5. **Preserve reasoning** - The "why" is as important as the "what"
6. **This drives ALL downstream** - If extraction is incomplete, planning fails

---

## Related Files

- `config/validator/strategies/claim_types.md` - Claim type context
- `config/validator/strategies/validation_matrix.md` - Validation approach
- `config/validator/confidence_bayesian.md` - Confidence calculation
- `config/validator/user_data_inspection.md` - User data context