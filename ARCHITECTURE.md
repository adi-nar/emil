# ThinkBio Emil Research Agent — Master Architecture Spec
# Version: 6.0 | Status: BUILD PHASE | Last updated: 2026-04-28

---

## System Overview

Emil-Argos is a multi-layer biomedical research agent built on top of Stanford's Biomni framework. It takes structured output from a ChromaDB+GPT pipeline (research queries about biomedical data) and runs it through a 5-layer pipeline to produce validated, executable analysis with scientific backing from extensive research papers.

**Domain:** Extensible to any biomedical domain (currently focusing on genomics/scRNA-seq, immunology/lupus, pharmacology as primary examples)

**Users:** Researchers at ThinkBio and external clients who have existing datasets and need validated analysis pipelines

**Compute:** Configurable hardware profiles (M4 Air for dev/test, Blackwell 98GB GPU for production)

---

## Input Contract

The system receives output from an EXISTING pipeline (ChromaDB + GPT synthesis). We do NOT query ChromaDB directly.

```
Raw input structure:
{
  "query": str,                    # User's original question
  "response_text": str,            # GPT synthesis (already structured)
  "images": List[base64_str],       # Embedded figures (0-2 per response)
  "pmids": List[str],              # PMIDs from GPT references
  "raw_input": str                 # VectorDB context that GPT saw (not re-queried)
}
```

---

## The 5 Layers Overview

| Layer | Name | Model | Intelligence | Main Function |
|-------|------|-------|--------------|---------------|
| 0 | Preprocessor | Flash | ★☆☆ | Parse GPT response, extract claims + entities |
| 1 | Validator | Pro | ★★★ | Meta-analysis: user data inspection + paper cross-reference |
| 2 | Planner | Pro | ★★☆ | Generate executable plan with approach decisions |
| 3 | Auditor | Pro | ★★☆ | Tool selection: tool vs code vs hybrid |
| 4 | Executor | Pro | ★★★ | CodeAct loop: think→act→observe→repeat |
| 5 | Wiki Writer | Flash | ★☆☆ | File results to wiki |

---

## LAYER 0: PREPROCESSOR (Gemini 2.5 Flash)

### Purpose
Parse the GPT response text, extract structured claims, entities, and assign initial confidence scores.
Also analyzes user-provided data to create search context for Layer 1.

### Input Schema (Extended)
```
{
  "query": str,
  "response_text": str,
  "pmids": List[str],
  "images": List[base64_str],
  "raw_input": str,
  "user_data_path": Optional[str],     # NEW: Path to user's data file
  "user_papers": Optional[List[str]]    # NEW: Paths to user-provided PDF papers
}
```

### Processing Logic

1. **Parse response_text into sections:**
   - Brief Summary → `response_sections.summary`
   - Key Findings → `response_sections.key_findings`
   - Tables → `response_sections.tables`
   - Conclusion → `response_sections.conclusion`
   - **Falls back to LLM** if regex parsing fails (NEW)

2. **Extract claims:** For each claim found:
   - Extract claim text
   - Assign PMIDs from same sentence or paragraph
   - Classify claim_type: `method_param | finding | comparison | protocol_step`
   - Extract entities: genes, cell_types, methods, parameters, diseases, compartments
   - **Uses LLM** via get_client with extraction_guide.md (NEW)

3. **Analyze user data (if provided):** (NEW)
   - Detect file format: .h5ad, .csv, .loom, .h5mu, etc. (20 formats supported)
   - Extract shape, sample columns from compatible formats
   - Map format to Biomni domain (genomics, immunology, bioimaging, etc.)
   - Identify compatible tools for the data format

4. **Build search context:** (NEW)
   - Combines: prompt + data_info + raw_input
   - Contains: domain, format, tools, shape, has_user_data flag
   - Used by Layer 1 to guide paper and dataset searches

5. **Load user papers (if provided):** (NEW)
   - Extract text from PDF using PyPDF2
   - Truncate to 200000 chars max
   - Return paper context for Layer 1 search

6. **Assign initial confidence:** (Note: This is a BAYESIAN PRIOR - will be updated in Layer 1)
   - Use heuristics for initial prior: base confidence on PMID count and specificity

7. **Classify hardware context:** From provided JSON or default

### Output Schema (Extended)
```
{
  "query": str,
  "claims": [
    {
      "id": int,
      "text": str,
      "pmids": List[str],
      "claim_type": "method_param" | "finding" | "comparison" | "protocol_step",
      "entities": {
        "genes": List[str],
        "cell_types": List[str],
        "methods": List[str],
        "parameters": Dict,
        "diseases": List[str],
        "compartments": List[str]
      },
      "initial_confidence": float
    }
  ],
  "images": List[str],
  "hardware_context": {
    "source": "file" | "user_specified",
    "profile": {}
  },
  "search_context": {                    # NEW
    "prompt_context": str,
    "data_context": {
      "domain": str,
      "format": str,
      "tools": List[str],
      "shape": dict
    },
    "has_user_data": bool,
    "has_user_papers": bool
  },
  "user_data_info": {                    # NEW
    "detected_domain": str,
    "detected_format": str,
    "domain_score": float,
    "matched_tools": List[str],
    "shape": dict,
    "sample_columns": List[str]
  },
  "user_papers_loaded": bool,
  "user_papers_context": List[dict]
}
```

### Components
- `parser.py` - Main entry, regex parsing + LLM fallback
- `data_analyzer.py` - Format detection (20 formats), domain mapping, tool matching
- `search_context_builder.py` - Builds search context from prompt + data
- `user_papers_loader.py` - PDF text extraction via PyPDF2
- `models.py` - Pydantic models for all data structures

### Guideline Files Referenced
- `config/extraction_guide.md` - Extraction rules

---

## LAYER 1: VALIDATOR (Gemini 2.5 Pro) ★★★ - META-ANALYSIS ENGINE

### Purpose
The MOST INTELLIGENT layer. Performs comprehensive research validation with user data inspection, paper meta-analysis, and Bayesian confidence updates.

### Input (from Layer 0)
- Parsed claims from Layer 0
- Search context (domain, format, tools from user data)
- User data info (detected format, domain, matched tools)
- User papers context (loaded PDFs)

### KEY INNOVATION: User Data Inspection (3 Tiers)

This is the REVERSED flow - starts from user data, not papers.

```
STEP 1: TIER 1 - FORMAT DETECTION (automated, no LLM)
- Detect file format: .h5ad, .csv, .loom, .h5mu, .bam, .dcm, etc. (20 formats)
- Get basic metadata: shape, column names (sample)
- Output: {format: str, shape: tuple, sample_columns: []}

STEP 2: TIER 2 - LLM REASONING (uses current Validator LLM)
- Input: Tier 1 output
- Prompt: "Detected: AnnData ~15K cells, 20K genes. What are 2-3 most likely biomni domains?"
- LLM reasons: "genomics, cell_biology, immunology"
- Output: {candidate_domains: ["genomics", "cell_biology", "immunology"]}
- Has fallback for format-based inference if LLM fails

STEP 3: TIER 3 - TOOL REGISTRY CROSS-REFERENCE
- For each candidate domain → load tool_description/*.py
- Check: do required_parameters match user data format?
- Score: how many tools can handle this data?
- Output: {domain: str, score: float, matched_tools: []}
```

### Search Strategy - Context-Aware Enhancement

For each claim, the Validator searches using ALL methods with context enhancement:

| Method | Source | Enhancement |
|--------|--------|-------------|
| A) Gemini Grounding | Google Search | ContextQueryEnhancer prepends domain/format |
| B) query_pubmed | Biomni literature | Domain-aware query construction |
| C) query_scholar | Biomni literature | Context-enhanced search terms |
| D) query_arxiv | Biomni literature | Context-enhanced search terms |
| E) User uploaded papers | Direct processing | Searches user_papers_context from Layer 0 |
| F) Wiki lookup | Cached (1hr) | Not implemented (placeholder) |
| G) Public datasets | Biomni database | **NEW**: Domain-to-database mapper selects relevant DBs |

### Public Dataset Search (NEW - NO data scenario)

When user provides NO data (has_user_data=False):
- Uses DomainToDatabaseMapper to select appropriate databases based on detected domain
- Maps 17 domains to relevant databases:
  - genomics → query_geo, query_ensembl, query_dbsnp, query_uniprot
  - cell_biology → query_stringdb, query_uniprot, query_alphafold
  - immunology → query_uniprot, query_stringdb, query_clinvar
  - And more for each domain
- Calls Biomni database functions with context-enhanced prompts

### Validation Strategies (Heuristic-based - by design)

These run FAST on every claim (no LLM):
| Claim Type | Validation Method |
|------------|-------------------|
| method_param | Parameter exact match with type coercion |
| finding | Keyword + corroboration count |
| comparison | Contrast detection via string matching |
| protocol_step | Step sequence via keyword presence |

### Components
- `input_parser.py` - Parse Layer 0 output, extract search_context
- `search/orchestrator.py` - Orchestrate all 7 search methods
- `search/context_enhancer.py` - Build context-aware queries
- `search/enhanced_searchers.py` - Wrappers calling Biomni literature functions
- `search/public_datasets/` - Domain-to-database mapping + public dataset search
- `user_data/tier1_format_detector.py` - 20-format detection
- `user_data/tier2_domain_reasoner.py` - LLM-based domain reasoning
- `user_data/tier3_tool_matcher.py` - Tool registry cross-reference
- `strategies/` - Heuristic validators for each claim type
- `consensus_finder.py` - Find consensus with configurable threshold
- `confidence_calculator.py` - Bayesian confidence updates

| Method | Source | Purpose |
|--------|--------|---------|
| A) Gemini Grounding | Google Search | Recent papers, 2-3 years |
| B) query_pubmed | Biomni literature | PubMed API results |
| C) query_scholar | Biomni literature | Google Scholar |
| D) query_arxiv | Biomni literature | arXiv papers |
| E) User uploaded papers | Direct processing | User-provided PDFs |
| F) Wiki lookup | Cached (1hr) | Previously validated |

### Detailed Workflow Extraction (Per Paper)

For EACH paper found, extract:

```
{
  "pmid": str,
  "year": int,
  "title": str,
  "methodology": str,           # What was done
  "parameters": {},             # Exact values used
  "tools_used": [str],          # Tools referenced
  "workflow_steps": {
    "step_1": {
      "name": str,
      "details": {
        "action": str,
        "specific_thresholds": {},   # Exact numbers
        "tool_used": str,
        "why_this_way": str,          # Reasoning
        "alternative_approaches": [],
        "potential_issues": [],
        "success_indicators": str,
        "failure_modes": []
      }
    },
    "step_2": {}
  },
  "dataset_info": {
    "n_cells": int,
    "technology": str,          # 10x, SMART-seq, etc.
    "tissue": str,
    "disease": str
  },
  "findings": str,
  "relevance_to_user_data": str  # Why this applies to user's data
}
```

### Cross-Reference Across Papers

For each claim:
- Compare parameters across all found papers
- Identify CONSENSUS vs VARIATION
- Note dataset-specific: "worked for X, not tested for Y"
- Flag CONTRADICTIONS with reasoning
- Calculate BAYESIAN confidence: P(claim | all evidence)

### Validation Strategies (validator/strategies/)

**Claim Types with Processing Logic:**

| Claim Type | How Generated (Layer 0) | How Validated (Layer 1) | How Planned (Layer 2) | How Executed (Layer 3-4) |
|------------|-------------------------|------------------------|---------------------|-------------------------|
| `method_param` | Extracts specific numerical values | Validate exact params against papers | Likely code/hybrid (tuning needed) | Parameterized code |
| `finding` | Biological results | Cross-check against paper findings | Tool-based (analysis) | Analysis tools |
| `comparison` | Comparing methods | Look for contrast in papers | Multiple approaches | Tool comparison |
| `protocol_step` | Ordered workflow steps | Validate step sequence logic | Pipeline tools | Sequential pipeline |

### Output Schema
```
{
  "claim_id": int,
  "updated_confidence": float,           # Bayesian posterior
  "supporting_papers": [
    {
      "pmid": str,
      "workflow": {},                    # Detailed workflow
      "confidence_weight": float,        # How much this supports
      "relevance_to_user_data": str
    }
  ],
  "contradicting_papers": [],
  "approach_recommendation": str,        # "Use BBKNN with n_pcs=20-25 (3 papers agree)"
  "workflow_comparison": [],             # ALL approaches with detailed breakdowns
  "dataset_specific_notes": str,
  "user_data_context": {
    "detected_format": str,
    "detected_domain": str,
    "domain_score": float,
    "matched_tools": [],
    "candidate_domains": []
  }
}
```

### Guideline Files Referenced
- `config/validator/search_grounding.md` - Gemini Grounding usage
- `config/validator/search_pubmed.md` - query_pubmed usage
- `config/validator/search_scholar.md` - query_scholar usage
- `config/validator/search_arxiv.md` - query_arxiv usage
- `config/validator/user_papers.md` - Processing uploaded papers
- `config/validator/wiki_lookup.md` - Wiki search
- `config/validator/workflow_extraction.md` - CRITICAL: Detailed extraction rules
- `config/validator/confidence_bayesian.md` - Bayesian methodology
- `config/validator/user_data_inspection.md` - 3-tier inspection system
- `config/validator/strategies/claim_types.md` - 4 types + how each layer uses them
- `config/validator/strategies/validation_matrix.md` - How to validate each type

---

## LAYER 2: PLANNER (Gemini 2.5 Pro)

### Purpose
Generate executable analysis plan based on validated claims, with approach decisions.

### Input (from Validator)
- Validated claims with workflow_comparison
- Approach recommendations
- User's detected data context

### Processing Logic

1. **For each claim:** Select best approach based on consensus from Validator
2. **Extract workflow steps:** From recommended approaches
3. **Decide approach_type per step:**
   - `tool` - use existing Biomni tool
   - `code` - generate full custom code
   - `hybrid` - tool + wrapper code (DEFAULT unless exact match)
4. **Build steps with exact parameters** from validated papers
5. **Identify data requirements** for each step
6. **Cross-reference with user's provided data** - can they satisfy requirements?

### User Data Context Handling
The Planner receives `user_data_context` from Validator and:
- Checks what user provided vs. what papers need
- Flags gaps: "Need cell type annotations - not provided"
- Determines feasibility: high | medium | low

### Output Schema
```
{
  "plan_id": str,
  "user_data_context": {
    "detected_domain": str,
    "detected_format": str,
    "matched_tools": []
  },
  "steps": [
    {
      "step_id": int,
      "description": str,
      "parameters": {},              # PINNED from validated papers
      "approach_type": "tool" | "code" | "hybrid",
      "source_papers": [pmids],
      "data_required": [str],
      "relevance_to_user_data": str
    }
  ],
  "missing_data": [str],
  "overall_feasibility": "high" | "medium" | "low"
}
```

### Guideline Files Referenced
- `config/planner/decision_guide.md` - Consensus selection logic
- `config/planner/output_schema.md` - Output format
- `config/planner/user_data_context.md` - From Validator output

---

## LAYER 3: AUDITOR (Gemini 2.5 Pro)

### Purpose
Select appropriate tools for each step, decide tool vs. code vs. hybrid approach.

### Input
- Plan from Layer 2 (INCLUDES user_data_context)
- Hardware profile

### Tool Selection Decision Matrix

```
SCENARIO: Tool exact match
→ USE L1 (tool) - Direct call to Biomni tool

SCENARIO: Tool partial match
→ hybrid
  ├── Use tool for core functionality
  └── Generate wrapper code for custom parameters

SCENARIO: Tool exists but wrong parameters from papers
→ hybrid
  ├── Tool supports parameter override
  └── Patch parameters from validated papers

SCENARIO: No direct tool but related tool exists
→ hybrid
  ├── Use existing tool as base
  └── Generate adaptation code

SCENARIO: No tool exists
→ L4 - Full code generation from paper methodology

DEFAULT: hybrid unless exact match found
```

### Hardware Compatibility
- M4 Air: reject CUDA-only tools, reject models > 8B params
- Blackwell 98GB: allow CUDA, allow up to 70B models

### Output Schema: ExecutionManifest
```
{
  "user_data_context": {},
  "steps": [
    {
      "step_id": int,
      "tool_name": str | None,
      "source": "L1" | "L4" | "hybrid",
      "code_to_generate": str | None,
      "parameters": {},              # PINNED from validated papers
      "fallback": str | None,
      "hardware_compatible": bool,
      "source_pmid": str,
      "relevance_to_user_data": str
    }
  ],
  "import_block": "from biomni.tool... import...",
  "estimated_runtime": str,
  "token_budget_estimate": int
}
```

### Guideline Files Referenced
- `config/auditor/tool_matching.md` - How to search tool registry
- `config/auditor/decision_matrix.md` - Tool vs code vs hybrid
- `config/auditor/hardware_profiles.md` - M4/Blackwell rules
- `config/auditor/manifest_schema.md` - Output format for Executor

---

## LAYER 4: EXECUTOR (Gemini 2.5 Pro) - LangGraph + A1 Extensions

### Purpose
Execute the analysis plan using CodeAct loop (think→act→observe→repeat).

### Biomni A1 Reuse

The Executor reuses specific parts of Biomni's A1 agent:

```
REUSE FROM A1:
- LangGraph workflow: generate → execute → generate
- run_python_repl (execute Python code)
- run_r_code (execute R code)
- run_bash_script (execute shell commands)
- run_with_timeout (timeout handling)
- Self-critic evaluation
- Error handling with retry logic
```

### Guardrails (Prevents Issues)

| Guardrail | Function |
|-----------|----------|
| health_checker | Preflight validation: data exists, tools available, params valid |
| token_budgeter | Track running total, fail fast if exceeded |
| manifest_validator | Verify manifest schema before execution |
| trace_logging | Per-step source tracking (which PMID, which paper) |

### Novelty Beyond A1 (The Emil Extensions)

```
1. EVIDENCE-AWARE CODE GENERATION
   - Code includes comments citing PMID: "# Based on PMID:38512345"
   - Parameters pinned: use exact values from validated papers

2. CONFIDENCE-AWARE ITERATION
   - Validator confidence HIGH (0.85+) → max 5 iterations
   - Validator confidence LOW (0.4-0.6) → max 15 iterations
   - Don't overspend on well-validated approaches

3. CROSS-STEP CONTEXT
   - Pass context from step_1 to step_2: "Used BBKNN, don't switch to Harmony"
   - Prevents method conflicts in multi-step pipelines

4. APPROACH-AWARE GENERATION
   - If hybrid → know which parts are tool vs code
   - If code only → generate full custom code
   - If tool only → just call the tool

5. PARAMETER PINNING
   - Use EXACT parameters from validated papers
   - Don't guess - cite PMID in code comment
   - "n_pcs = 20  # PMID:38512345"
```

### Token Management
- Observation traces > 2000 tokens: compress with rtk
- Track running total against budget
- Fail fast if budget exceeded

### Output Schema
```
{
  "plan_id": str,
  "step_results": [
    {
      "step_id": int,
      "status": "success" | "failed" | "escalated",
      "tool_used": str,
      "code_generated": str,
      "output_files": List[str],
      "plots": List[str],
      "iterations_used": int,
      "data_sources_cited": [pmids]
    }
  ],
  "final_summary": str,
  "token_usage": {
    "total_tokens": int,
    "iterations": int
  }
}
```

### Guideline Files Referenced
- `config/executor/a1_extensions.md` - What's different from A1
- `config/executor/health_check.md` - Preflight validation rules
- `config/executor/error_handling.md` - Retry vs escalate logic
- `config/executor/token_management.md` - Budget rules

---

## LAYER 5: WIKI WRITER (Gemini 2.5 Flash)

### Purpose
File all session results to the research wiki for future reference.

### Domain Structure (Using Biomni Domains)

```
wiki/domains/
├── genomics/                     ← BIOMNI DOMAIN
│   ├── scRNA-seq/
│   │   ├── overview.md
│   │   ├── methods.md            ← what works for scRNA
│   │   ├── failed_approaches.md
│   │   └── findings.md
│   ├── ATAC-seq/
│   ├── proteomics/
│   └── [omics_type].md
│
├── immunology/                   ← BIOMNI DOMAIN
│   ├── lupus/
│   │   ├── overview.md
│   │   ├── methods.md
│   │   └── findings.md
│   ├── autoimmunity/
│   └── [disease].md
│
├── pharmacology/                 ← BIOMNI DOMAIN
│   ├── drug_screening/
│   └── [specific].md
│
├── biochemistry/
├── bioimaging/
├── cell_biology/
├── cancer_biology/
└── [biomni_domain]/              ← Dynamically created

Auto-discovery: If papers mention new domain → create folder automatically
```

### Wiki Update Operations

1. File session: `sessions/{session_id}/` with full trace
2. Update domain: add methods, findings, failed approaches
3. Update tools: record what worked with parameters
4. Append log: `## [DATE] session | query | outcome`
5. Flag contradictions: mark for future verification

### Guideline Files Referenced
- `wiki/AGENT.md` - Schema + conventions
- `config/wiki_writer/guide.md` - File format rules

---

## Config File Structure (COMPLETE)

```
config/
├── extraction_guide.md                    # Layer 0 - UPDATE TO BAYESIAN
│
├── validator/
│   ├── strategies/                        # VALIDATION STRATEGIES
│   │   ├── claim_types.md                 # 4 types + how each layer uses them
│   │   └── validation_matrix.md           # How to validate each claim_type
│   │
│   ├── search_grounding.md                 # Gemini Grounding
│   ├── search_pubmed.md                   # query_pubmed
│   ├── search_scholar.md                  # query_scholar
│   ├── search_arxiv.md                    # query_arxiv
│   ├── user_papers.md                     # User uploaded papers
│   ├── wiki_lookup.md                     # Wiki search
│   ├── workflow_extraction.md             # CRITICAL: Detailed extraction rules
│   ├── confidence_bayesian.md             # Bayesian confidence updates
│   └── user_data_inspection.md            # 3-tier inspection system
│
├── planner/
│   ├── decision_guide.md                 # Approach selection
│   ├── output_schema.md                   # Output for Auditor
│   └── user_data_context.md              # From Validator
│
├── auditor/
│   ├── tool_matching.md                   # Search tool registry
│   ├── decision_matrix.md                 # Tool vs code vs hybrid
│   ├── hardware_profiles.md               # M4 vs Blackwell
│   └── manifest_schema.md                 # Output for Executor
│
└── executor/
    ├── a1_extensions.md                   # What's different from A1
    ├── health_check.md                    # Preflight validation
    ├── error_handling.md                  # Retry logic
    └── token_management.md               # Budget rules
```

---

## Token Budget Estimates

| Layer | Model | Est. Input Tokens | Est. Output Tokens | Est. Calls |
|-------|-------|-------------------|-------------------|------------|
| 0 - Preprocessor | Flash | 3-5K | 2-3K | 1 |
| 1 - Validator | Pro | 20-30K | 10-15K | 3-5 |
| 2 - Planner | Pro | 15-20K | 5-8K | 1 |
| 3 - Auditor | Pro | 15-20K | 5-8K | 1 |
| 4 - Executor | Pro | Variable | Variable | 3-10 |
| 5 - Wiki Writer | Flash | 5-8K | 2-3K | 1 |

**Total per run:** ~80-150K tokens
**Pro calls:** 8-15 per run (free tier allows ~10-25/day)
**Flash calls:** 4-6 per run (free tier allows ~500/day)

---

## Model Routing

| Layer | Model | Role |
|-------|-------|------|
| Preprocessor | gemini-2.5-flash-preview-04-17 | Fast extraction |
| Validator | gemini-2.5-pro-preview-03-25 | Deep reasoning |
| Web search | gemini-2.5-flash-preview-04-17 | Grounding |
| Planner | gemini-2.5-pro-preview-03-25 | Plan generation |
| Auditor | gemini-2.5-pro-preview-03-25 | Tool selection |
| Executor | gemini-2.5-pro-preview-03-25 | CodeAct loop |
| Wiki Writer | gemini-2.5-flash-preview-04-17 | Fast filing |

---

## Dev Tools

- **repomix:** Compress Biomni codebase for Auditor context
- **caveman:** Terminal UI for pipeline visualization
- **rtk:** Token compression for Executor iterations
- **qmd:** Wiki search utility

---

## Session Continuation Protocol

See HANDOFF.md — always paste at start of new session with layer context.

---

# END OF ARCHITECTURE.md VERSION 5.0