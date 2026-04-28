# Validator — Bayesian Confidence Updates
# Version: 5.0 | Layer: 1 (Validator) | Read by: Validator LLM

---

## Overview

This document defines the Bayesian methodology for updating confidence scores. The Preprocessor (Layer 0) provides a PRIOR - the Validator computes the POSTERIOR based on evidence from research papers.

---

## Bayesian Framework

### Formal Definition

```
P(claim | evidence) = P(evidence | claim) × P(claim) / P(evidence)

Where:
- P(claim)           = Prior (from Layer 0, based on source quality)
- P(evidence | claim) = Likelihood (how well papers support the claim)
- P(evidence)         = Normalization constant
- P(claim | evidence) = Posterior (updated confidence)
```

### Simplified Implementation

For practical purposes, we use a likelihood multiplier approach:

```
posterior = prior × likelihood_multiplier

Where multiplier depends on evidence strength
```

---

## Likelihood Multipliers by Evidence Type

| Evidence Type | Multiplier | When Applied |
|---------------|-------------|---------------|
| **Strong supporting** | 1.5 | Exact match in 3+ papers |
| **Moderate supporting** | 1.3 | Exact match in 2 papers OR similar in 3+ |
| **Weak supporting** | 1.1 | Exact match in 1 paper OR similar in 1-2 |
| **No evidence** | 0.8 | No relevant papers found |
| **Contradicting** | 0.3 | Papers directly contradict claim |
| **Partial contradiction** | 0.5 | Papers partially contradict |

---

## Evidence Categories and Multipliers

### For method_param Claims

| Evidence Found | Multiplier | Example |
|----------------|------------|---------|
| Exact parameters in 3+ papers | 1.5 | "BBKNN n_pcs=20" in 3 papers |
| Exact parameters in 2 papers | 1.4 | "BBKNN n_pcs=20" in 2 papers |
| Exact parameters in 1 paper | 1.2 | "BBKNN n_pcs=20" in 1 paper |
| Similar parameters (different values) | 1.1 | "BBKNN n_pcs" but different value |
| Method mentioned, no params | 0.9 | "used BBKNN" without params |
| No papers found | 0.7 | No relevant papers |
| Different method recommended | 0.3 | Paper says use Harmony instead |
| Similar but worse results | 0.5 | Paper says this method underperforms |

### For finding Claims

| Evidence Found | Multiplier | Example |
|----------------|------------|---------|
| Finding corroborated in 3+ papers | 1.5 | Same finding in 3 papers |
| Finding corroborated in 2 papers | 1.4 | Same finding in 2 papers |
| Finding corroborated in 1 paper | 1.2 | Same finding in 1 paper |
| Similar (not exact) finding | 1.1 | Related finding |
| No corroboration | 0.7 | No papers support |
| Contradicting finding | 0.3 | Papers show opposite |

### For comparison Claims

| Evidence Found | Multiplier | Example |
|----------------|------------|---------|
| Same comparison in 3+ papers | 1.5 | "A > B" in 3 papers |
| Same comparison in 2 papers | 1.4 | "A > B" in 2 papers |
| Same comparison in 1 paper | 1.2 | "A > B" in 1 paper |
| Both methods mentioned separately | 1.0 | Both A and B found, no comparison |
| Different comparison result | 0.3 | Papers show A < B |
| No papers found | 0.7 | No comparison papers |

### For protocol_step Claims

| Evidence Found | Multiplier | Example |
|----------------|------------|---------|
| Step in standard pipeline (2+ papers) | 1.3 | QC → normalize in 2+ papers |
| Step in 1 paper | 1.1 | Step found in 1 paper |
| Step not in papers (but common) | 0.9 | Common step, no specific paper |
| Novel/rare step | 0.7 | Step not commonly documented |
| Out of sequence | 0.4 | Step order contradicts standard |

---

## Prior Values (From Layer 0)

| Initial Condition | Prior |
|-------------------|-------|
| 2+ PMIDs + specific params | 0.70 |
| 2+ PMIDs + no params | 0.55 |
| 1 PMID + specific params | 0.60 |
| 1 PMID + no params | 0.40 |
| 0 PMIDs | 0.15 |

---

## Confidence Update Calculation

### Step-by-Step Process

```
1. Start with PRIOR from Layer 0
2. For each supporting paper found:
   - Determine evidence type
   - Apply appropriate multiplier
3. For each contradicting paper:
   - Apply contradiction multiplier
4. Calculate final posterior:
   - If supporting: posterior = prior × (all supporting multipliers averaged)
   - If contradicting: posterior = prior × contradiction_multiplier
   - If neither: posterior = prior × 0.9 (minor adjustment for effort)
5. Cap at [0.0, 1.0]
```

### Example Calculation

```python
# Example: method_param claim "BBKNN n_pcs=20"

prior = 0.70  # from Layer 0 (2+ PMIDs)

# Supporting papers found
supporting_multipliers = [1.5, 1.4, 1.2]  # 3 papers
avg_supporting = sum(supporting_multipliers) / len(supporting_multipliers)
# avg_supporting = 1.37

# No contradicting papers
contradicting_multiplier = 1.0

# Calculate posterior
posterior = prior * avg_supporting * contradicting_multiplier
posterior = 0.70 * 1.37 * 1.0
posterior = 0.959  # capped at 1.0

final_confidence = min(1.0, posterior)  # = 1.0
```

---

## Weighting by Paper Quality

Not all papers should have equal weight. Adjust multipliers based on:

| Factor | Weight Increase |
|--------|-----------------|
| Recent paper (last 2 years) | +0.1 |
| High impact journal | +0.05 |
| Preprint (not peer-reviewed) | -0.1 |
| Same disease/condition as user data | +0.15 |
| Similar dataset size (±50%) | +0.1 |

**Modified Multiplier = Base Multiplier × (1 + Σweight_factors)**

---

## Clamp and Finalize

After all calculations:

```python
def finalize_confidence(posterior: float) -> float:
    # Clamp to valid range
    final = max(0.0, min(1.0, posterior))
    
    # Round to 2 decimal places
    final = round(final, 2)
    
    return final
```

---

## Output Schema

```json
{
  "claim_id": int,
  "prior_from_layer0": float,
  "evidence_collected": {
    "supporting_papers": [
      {
        "pmid": "string",
        "evidence_strength": "strong | moderate | weak",
        "base_multiplier": float,
        "quality_adjustments": float,
        "adjusted_multiplier": float
      }
    ],
    "contradicting_papers": [
      {
        "pmid": "string",
        "evidence_strength": "strong | partial",
        "multiplier": float
      }
    ]
  },
  "average_supporting_multiplier": float,
  "contradicting_multiplier": float,
  "posterior_before_clamp": float,
  "updated_confidence": float,
  "confidence_delta": float,
  "needs_clarification": boolean,
  "clarification_reason": "string or null"
}
```

---

## Threshold for Clarification

A claim NEEDS user clarification when:

```
needs_clarification = (updated_confidence < 0.5) AND (contradicting_papers > 0)
```

Or when:

```
needs_clarification = (updated_confidence < 0.4) AND (supporting_papers == 0)
```

---

## Critical Notes

1. **Always use PRIOR from Layer 0** - Never recalculate from scratch
2. **Average supporting multipliers** - Don't multiply all together (too extreme)
3. **Contradicting papers override** - Strong contradiction can override multiple supports
4. **Quality adjustments are subtle** - Small factors, not game-changers
5. **Clamp final value** - Never return >1.0 or <0.0

---

## Related Files

- `config/validator/strategies/validation_matrix.md` - How to validate each claim type
- `config/validator/workflow_extraction.md` - Paper evidence collection
- `config/extraction_guide.md` - Layer 0 prior calculation