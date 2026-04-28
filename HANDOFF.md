# Session Handoff Protocol

## How to start any new session
1. Paste ARCHITECTURE.md in full
2. Paste the relevant spec file from specs/ (e.g., specs/01_validator.md)
3. Paste this message:

"I am building the ThinkBio Emil Research Agent. Architecture is in ARCHITECTURE.md.
Today I am building [LAYER NAME]. The spec is in the pasted spec file.
Current status: [what works / what doesn't / where we stopped].
Start by reviewing the spec, then we will build."

---

## Files to Know Before Any Session

| File | What it is | Who uses it |
|------|-----------|-------------|
| `ARCHITECTURE.md` | Master spec, all 5 layers | Every session |
| `config/models.yaml` | Provider + model routing | All layers at init |
| `config/hardware.yaml` | M4 Air vs Blackwell profiles | Auditor (Layer 3) only |
| `src/model_client.py` | Provider-agnostic completion client | All layers — import this, don't re-implement |
| `extraction_guide.md` | Runtime system prompt injected into Preprocessor | Layer 0 at runtime |
| `config/auditor_tools.md` | Compressed Biomni tool registry | Auditor (Layer 3) at runtime — **INCOMPLETE, needs enrichment before Day 2** |
| `config/tools.yaml` | Planned biomni tool subset registry | **NOT YET CREATED** — will be generated alongside auditor_tools.md enrichment |
| `tests/fixtures/p1_normalization.json` | Real example fixture for Preprocessor testing | Day 1 tests |

---

## Active Provider: Gemini (Free Tier)

**Default provider is Gemini — do NOT switch to Groq.**
`config/models.yaml` has a `provider: groq` line that was explored but **the project uses Gemini exclusively**.

- Fast model: `gemini-2.5-flash-preview-04-17` (500 req/day free)
- Reason model: `gemini-2.5-pro-preview-03-25` (25 req/day free)
- API key env var: `GEMINI_API_KEY` in `.env`
- One full pipeline run ≈ 8-12 Pro calls + 4-6 Flash calls → ~3-4 full runs/day on free tier

**If Pro API access is upgraded later:** update only `config/models.yaml` — no code changes needed anywhere. `model_client.py` reads the config at init.

**`model_client.py` notes:**
- Lives at `src/model_client.py` — single import for all layers
- `get_client(layer="preprocessor")` returns a `ModelClient` instance
- `.complete(prompt, system)` for text, `.complete_json(prompt, system)` for JSON-only output
- Gemini: system prompt is folded into user turn (no native system role)
- Retry/backoff logic is NOT yet implemented — add when rate limiting becomes an issue
- JSON responses from Gemini must be validated against schema after parsing — `complete_json()` appends a reminder but does not enforce structure

---

## Confidence Score Architecture (Important — Two Separate Concepts)

### `initial_confidence` — set by Preprocessor (Layer 0)
A prior based purely on *source quality* of what GPT returned. No web search involved.

| Condition | Score |
|-----------|-------|
| 2+ PMIDs + specific parameters | 0.85 |
| 2+ PMIDs + no specific parameters | 0.65 ← gap filled |
| 1 PMID + specific parameters | 0.70 |
| 1 PMID + general claim (no params) | 0.50 |
| 0 PMIDs (any type) | 0.20 |

"Specific parameters" = at least one named numerical or boolean value (e.g., `n_pcs=20`, `resolution=1`).

### `confidence_updated` — set by Validator (Layer 1)
The posterior after actual checking. This is where "which approach is best" reasoning happens:
- Wiki hit → moderate upward adjustment
- Recent web search corroborates → upward adjustment
- Contradiction found → downward adjustment, contradiction field populated
- Claims below 0.6 after validation → flagged for user clarification in Planner (Layer 2)

**The Preprocessor sets the starting point. The Validator does the real epistemics.**

---

## Known Risks to Address During Build

1. **`hardware_context` default is `"blackwell"`** — if `HARDWARE_PROFILE` env var is missing on the M4 Air dev machine, the Auditor will allow 70B + CUDA tools that won't run. Set `HARDWARE_PROFILE=m4_air` in `.env` for all local development.

2. **No manifest validation between Auditor and Executor** — Executor is hardware-naive and trusts the manifest fully. A malformed manifest (e.g., L1 tool that doesn't exist in `auditor_tools.md`) will fail silently. Add a lightweight schema check in the Auditor before emitting the manifest.

3. **`auditor_tools.md` is incomplete** — Do not build or test the Auditor (Day 2) until this file is enriched. Current state is a partial compressed registry.

4. **Wiki conflict resolution is undefined** — `⚠️ CONFLICT` markers are written but nothing decides which claim wins. Design this before Wiki Writer (Day 3).

5. **PMID paragraph-level assignment can inflate confidence** — A paragraph with 3 PMIDs at the end and 4 claims assigns all 3 PMIDs to all 4 claims. Preprocessor tests should check this edge case explicitly.

---

## State Tracking

### Session 2026-04-25 (Planning)
- Layer built: none (planning only)
- Architecture finalized: YES
- Fixtures created: NO (need to convert 3 PDFs to JSON)
- Next session: Day 1 — DEV_SETUP.md, then build Preprocessor

### Session 2026-04-25 (Environment Setup)
- Layer built: none (Environment & Tools only)
- Status: complete
- Tests passing: Gemini API verification (gemini-2.5-flash)
- Blockers: none
- Gemini CLI resume ID: `2e7aaa06-9333-42e6-8ddb-aaf0b1187c16`

### Session 2026-04-25 (Architecture Revision)
- Layer built: none (architecture update only)
- Status: complete
- Changes made:
  - hardware_context clarified as routing tag consumed/resolved in Auditor only
  - Executor explicitly marked hardware-naive
  - Biomni cannibalization strategy documented in ARCHITECTURE.md
  - Executor: use Biomni primitives directly, not A1 whole-cloth
  - Executor: use direct Gemini generate_content() loop, not LangGraph

### Session 2026-04-27 (HANDOFF.md Audit + Pre-Day 1 Cleanup)
- Layer built: none (documentation + clarification only)
- Status: complete
- Changes made:
  - Locked provider to Gemini — Groq removed from active consideration
  - Documented model_client.py existence, interface, and known gaps
  - Documented extraction_guide.md as Preprocessor runtime dependency
  - Added "Files to Know" reference table
  - Filled confidence score gap (2+ PMIDs, no params → 0.65)
  - Clarified two-stage confidence architecture (initial vs updated)
  - Flagged hardware_context default risk for dev machine
  - Flagged auditor_tools.md as incomplete — block Day 2 until enriched
  - Flagged config/tools.yaml as not yet created
  - Added Known Risks section
- Next session starts: Day 1 Session A — Build Preprocessor
  Files needed: ARCHITECTURE.md + specs/00_preprocessor.md + extraction_guide.md
  First task: implement src/preprocessor/parser.py
  Test against: tests/fixtures/p1_normalization.json
  Watch for: PMID paragraph-assignment edge case in test fixture

---

## Biomni Reuse Cheatsheet (Day 3)
When building the Executor, import these directly — do not reimplement:

  from biomni.tool.support_tools import run_python_repl
  from biomni.utils import run_with_timeout, run_r_code, run_bash_script

Biomni repo is cloned at ../biomni relative to emil-argos.
Use source="Gemini" and pass GEMINI_API_KEY for get_llm().
Do NOT call A1.__init__() — downloads large data lake, uses LangGraph.
Executor CodeAct loop = plain Python while loop over generate_content().
