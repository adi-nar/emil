# Validator Strategies — Validation Matrix
# Version: 5.0 | Layer: 1 (Validator) | Read by: Validator LLM

---

## Overview

This document defines HOW to validate each of the 4 claim types. Each claim type requires different validation strategies based on what it asserts.

---

## Validation Matrix by Claim Type

### 1. method_param Validation

**What it asserts:** "Use method X with parameters Y"

**Validation Strategy:**
```
A) Parameter Extraction
   - Extract the exact method name
   - Extract ALL numeric/boolean parameters
   - Note: n_pcs=20, resolution=1.0, neighbors=5, etc.

B) Paper Search
   - Search for papers that use this method
   - Look for papers that use this method WITH SIMILAR parameters
   - Search patterns: "BBKNN n_pcs", "Harmony resolution", "Leiden clustering"

C) Evidence Check
   - Does any paper use EXACT same parameters?
   - Do papers use this method in similar context?
   - What is the parameter range used in papers?

D) Confidence Update
   - Exact match (same method + same params) → HIGH confidence boost
   - Similar match (same method, different params) → MEDIUM confidence
   - No match found → LOW confidence

E) Output
   {
     "claim_id": int,
     "validation_type": "method_param",
     "parameter_match": "exact | similar | none",
     "supporting_papers": [{"pmid": str, "params_found": {}, "relevance": str}],
     "confidence_impact": float_delta,
     "recommendation": str
   }
```

---

### 2. finding Validation

**What it asserts:** "X was observed/found/discovered"

**Validation Strategy:**
```
A) Finding Extraction
   - Extract the finding statement
   - Identify key entities: genes, cell types, proteins, etc.
   - Note: what was found, in what context

B) Paper Search
   - Search for papers that report this finding
   - Search patterns: "B cells cluster", "GeneX upregulated", etc.
   - Look for papers in similar biological context

C) Evidence Check
   - Does any paper corroborate this finding?
   - Is the finding in similar biological context?
   - Any papers contradict this finding?

D) Confidence Update
   - Finding corroborated in 2+ papers → HIGH confidence
   - Finding in 1 paper → MEDIUM confidence
   - No corroboration → LOW confidence

E) Output
   {
     "claim_id": int,
     "validation_type": "finding",
     "finding_corroborated": bool,
     "supporting_papers": [{"pmid": str, "finding_extracted": str}],
     "contradicting_papers": [],
     "confidence_impact": float_delta,
     "recommendation": str
   }
```

---

### 3. comparison Validation

**What it asserts:** "Method A is better/worse than Method B" or "X vs Y"

**Validation Strategy:**
```
A) Comparison Extraction
   - Identify BOTH methods/approaches being compared
   - Extract the comparison outcome
   - Note: what was compared, what was the result

B) Paper Search
   - Search for papers that compare these approaches
   - Look for papers that evaluate BOTH methods
   - Search patterns: "BBKNN vs Harmony", "Method A compared to Method B"

C) Evidence Check (MOST CRITICAL)
   - Does any paper report this specific comparison?
   - What was the conclusion in those papers?
   - Are there contradicting comparisons?

D) Confidence Update
   - Comparison found in 2+ papers with same outcome → HIGH confidence
   - Comparison found in 1 paper → MEDIUM confidence
   - No direct comparison found (only individual) → LOWER confidence

E) Output
   {
     "claim_id": int,
     "validation_type": "comparison",
     "methods_compared": [str, str],
     "comparison_found": bool,
     "supporting_papers": [{"pmid": str, "comparison_result": str}],
     "contradicting_papers": [],
     "confidence_impact": float_delta,
     "recommendation": str
   }
```

---

### 4. protocol_step Validation

**What it asserts:** "Do step X in the pipeline"

**Validation Strategy:**
```
A) Step Extraction
   - Identify the step name
   - Identify what comes before/after (if mentioned)
   - Note: is this a standard step or custom?

B) Paper Search
   - Search for papers that use this step
   - Look for papers that use this step in similar workflows
   - Search by step name only (less specific)

C) Sequence Validation
   - Does the step make logical sense in context?
   - Are prerequisite steps present?
   - Example: Can't do "normalize" before "QC"

D) Confidence Update
   - Step in 2+ papers → HIGH confidence
   - Step in 1 paper → MEDIUM confidence
   - Step not found in papers → LOW confidence (common steps may not have specific papers)

E) Output
   {
     "claim_id": int,
     "validation_type": "protocol_step",
     "step_name": str,
     "sequence_valid": bool,
     "supporting_papers": [{"pmid": str, "step_context": str}],
     "confidence_impact": float_delta,
     "recommendation": str
   }
```

---

## Combined Validation Output Schema

For each claim, the Validator outputs:

```json
{
  "claim_id": int,
  "validation_type": "method_param | finding | comparison | protocol_step",
  "claim_type": "method_param | finding | comparison | protocol_step",
  "validation_details": {
    // Type-specific details as shown above
  },
  "supporting_papers": [
    {
      "pmid": "string",
      "workflow": {},
      "confidence_weight": 0.0,
      "relevance_to_user_data": "string"
    }
  ],
  "contradicting_papers": [],
  "approach_recommendation": "string",
  "workflow_comparison": [],
  "dataset_specific_notes": "string",
  "user_data_context": {},
  "updated_confidence": 0.0,
  "confidence_delta": 0.0,
  "needs_clarification": bool,
  "clarification_reason": "string | null"
}
```

---

## Confidence Update Formulas

### Bayesian Update

```
P(claim | evidence) = P(evidence | claim) * P(claim) / P(evidence)

Where:
- P(claim) = prior (from Layer 0)
- P(evidence | claim) = likelihood (from validation)
- P(evidence) = normalization constant
```

### Practical Implementation

| Validation Result | Likelihood Multiplier |
|------------------|----------------------|
| Strong evidence (exact match, multiple papers) | 1.5x |
| Moderate evidence (similar match) | 1.2x |
| Weak evidence (single paper) | 1.0x |
| No evidence found | 0.7x |
| Contradicting evidence | 0.3x |

**Final Confidence = Prior × Likelihood Multiplier (capped at 0.0-1.0)**

---

## Critical Notes

1. **Each claim_type has DIFFERENT validation** - Don't apply method_param rules to findings
2. **The validation TYPE may differ from claim TYPE** - A method_param claim might validate as "parameter matching"
3. **Always search for supporting papers** - This is core to the meta-analysis
4. **Flag for clarification when** - Confidence < 0.6 AND insufficient evidence
5. **Update confidence BAYESIAN** - Not arbitrary adjustment

---

## Related Files

- `config/validator/strategies/claim_types.md` - Claim type definitions
- `config/validator/workflow_extraction.md` - How to extract from papers
- `config/validator/confidence_bayesian.md` - Detailed Bayesian methodology
- `config/validator/user_data_inspection.md` - User data context