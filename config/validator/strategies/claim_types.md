# Validator Strategies — Claim Types
# Version: 5.0 | Layer: 1 (Validator) | Read by: All Layers

---

## Overview

This document defines the 4 claim types used throughout the Emil pipeline. Each layer uses these types differently - this is the SINGLE SOURCE OF TRUTH for how claims are classified and processed.

---

## The 4 Claim Types (MUST USE EXACTLY THESE)

| Claim Type | Definition | Must Have |
|------------|------------|------------|
| `method_param` | Computational method with specific numerical/boolean parameters | Parameters with values |
| `finding` | Biological/analytical observation or result | No specific params, just findings |
| `comparison` | Direct comparison of 2+ approaches | Explicit comparison language |
| `protocol_step` | Ordered workflow step without specific params | Sequential/ordered context |

---

## Detailed Type Definitions

### 1. method_param

**Definition:** A claim that specifies BOTH a computational method AND its parameter values.

**Characteristics:**
- Mentions a tool/method name (e.g., BBKNN, Harmony, Scanpy)
- Includes specific numeric or boolean values (e.g., n_pcs=20, resolution=1)
- Can be validated by checking if parameters match known tool schemas

**How to Identify:**
- Look for: method name + "=" OR method name + numeric value
- Examples: "BBKNN with n_pcs=20", "Harmony (theta=2.0)", "Leiden clustering resolution=1"

**Processing per Layer:**

| Layer | How Used | Validation Focus |
|-------|----------|------------------|
| Preprocessor (L0) | Extract text + params + assign type | N/A - just extraction |
| Validator (L1) | Validate params against papers | Exactly match parameters found in papers |
| Planner (L2) | Plan for parameter tuning | Likely needs code/hybrid approach |
| Auditor (L3) | Select tool or generate code | May need param patching |
| Executor (L4) | Generate parameterized code | Use exact params, cite PMID |

---

### 2. finding

**Definition:** A claim that reports a biological or analytical observation WITHOUT computational parameters.

**Characteristics:**
- Reports what was observed or discovered
- No specific method parameters mentioned
- Can be validated by cross-referencing with paper findings

**How to Identify:**
- Look for: observations, discoveries, results
- Examples: "B cells formed distinct clusters", "Gene X upregulated in disease state", "Batch effects removed after correction"

**Processing per Layer:**

| Layer | How Used | Validation Focus |
|-------|----------|------------------|
| Preprocessor (L0) | Extract text + assign type | N/A |
| Validator (L1) | Cross-check against paper findings | Does paper support this finding? |
| Planner (L2) | Plan for analysis tools | Likely tool-based execution |
| Auditor (L3) | Find appropriate analysis tools | Match to tool registry |
| Executor (L4) | Use analysis tools | Run proper tool |

---

### 3. comparison

**Definition:** A claim that DIRECTLY compares two or more approaches, methods, or results.

**Characteristics:**
- Explicit comparison language (vs, versus, compared to, better than, worse than)
- Mentions 2+ methods/approaches
- Can be validated by checking if comparison is valid in source papers

**How to Identify:**
- Look for: "vs", "versus", "compared to", "better than", "outperformed"
- Examples: "BBKNN outperformed Harmony", "Method A yielded more clusters than Method B"

**Processing per Layer:**

| Layer | How Used | Validation Focus |
|-------|----------|------------------|
| Preprocessor (L0) | Extract text + assign type | N/A |
| Validator (L1) | Look for contrast in papers | Is comparison valid? What do papers say? |
| Planner (L2) | Plan for comparative analysis | Need multiple approaches |
| Auditor (L3) | Find relevant tools or code | May need tool comparison capability |
| Executor (L4) | Run comparison | May need to run multiple tools |

---

### 4. protocol_step

**Definition:** An ordered step in a processing pipeline WITHOUT specific computational parameters.

**Characteristics:**
- Represents a stage in a workflow
- No numeric/boolean parameters
- Sequential/ordered context (before/after, then, next)

**How to Identify:**
- Look for: workflow language, sequential terms
- Examples: "Normalize the data", "Perform QC", "Apply batch correction", "Cluster cells"

**Processing per Layer:**

| Layer | How Used | Validation Focus |
|-------|----------|------------------|
| Preprocessor (L0) | Extract text + assign type | N/A |
| Validator (L1) | Validate step sequence logic | Are steps logically ordered correctly? |
| Planner (L2) | Build pipeline with tool sequence | Determine tool chain |
| Auditor (L3) | Find pipeline tools | Match steps to tool registry |
| Executor (L4) | Execute sequential pipeline | Run tools in order |

---

## Claim Type Decision Tree

When classifying a claim, use this exact decision flow:

```
START
   │
   ▼
Does the claim mention specific numeric/boolean parameters?
   │
   ├── YES ──→ method_param
   │
   └── NO
            │
            ▼
      Does the claim compare two+ approaches?
            │
            ├── YES ──→ comparison
            │
            └── NO
                     │
                     ▼
               Is the claim an ordered/step in a workflow?
                     │
                     ├── YES ──→ protocol_step
                     │
                     └── NO
                              │
                              ▼
                        finding
```

---

## Cross-Layer Usage Summary

| Claim Type | L0 Output | L1 Validate | L2 Plan | L3 Select | L4 Execute |
|------------|-----------|-------------|---------|-----------|------------|
| method_param | Extract with params | Exact param match | Code/hybrid | Tool or code | Parameterized code |
| finding | Extract text | Cross-check papers | Tool-based | Analysis tool | Run tool |
| comparison | Extract text | Verify comparison | Multiple tools | Compare capable | Run multiple |
| protocol_step | Extract text | Validate sequence | Pipeline chain | Sequential tools | In order |

---

## Critical Notes

1. **Exactly ONE claim_type per claim** - If ambiguous, default to `method_param`
2. **This determines ALL downstream processing** - Wrong type = wrong validation = wrong execution
3. **Validator MUST respect these types** - Use validation matrix for each
4. **Planner MUST use these types** - To decide approach_type (tool/code/hybrid)
5. **Executor MUST receive these types** - To generate appropriate code

---

## Related Files

- `config/validator/strategies/validation_matrix.md` - How to validate each type
- `config/extraction_guide.md` - Layer 0 extraction of claim_type
- `config/planner/decision_guide.md` - Using claim_type for planning
- `config/auditor/decision_matrix.md` - Tool selection based on claim_type