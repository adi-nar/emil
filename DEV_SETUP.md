# Development Environment Setup
# M4 MacBook Air | macOS | Python 3.11+

## Step 1: Project structure
mkdir -p emil-argos/{src/{preprocessor,validator,planner,auditor,executor,wiki_writer},specs,tests/fixtures,wiki/{users,domains/{lupus,scrna},tools},config,devtools}
cd emil-argos
git init

## Step 2: Python environment (use uv — faster than pip/conda)
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.bashrc  # or restart terminal
uv venv .venv --python 3.11
source .venv/bin/activate
uv pip install google-generativeai python-dotenv rich typer pydantic

## Step 3: Gemini API key
# Go to: https://aistudio.google.com/apikey
# Create free API key
echo "GEMINI_API_KEY=your_key_here" > .env
echo ".env" >> .gitignore

## Step 4: Verify Gemini access
python -c "
import google.generativeai as genai
import os
from dotenv import load_dotenv
load_dotenv()
genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
model = genai.GenerativeModel('gemini-2.5-flash-preview-04-17')
r = model.generate_content('say ok')
print(r.text)
"
# Should print: ok

## Step 5: Dev tools
# repomix (compresses biomni for Auditor)
npm install -g repomix
# Test: repomix --version

# caveman (ASCII terminal UI)
pip install caveman
# If not on PyPI: pip install git+https://github.com/JuliusBrussee/caveman.git

# qmd (wiki search — install when wiki grows past ~50 pages)
brew install tobi/tap/qmd
# or: go install github.com/tobi/qmd@latest

# rtk (token compression for Executor)
pip install git+https://github.com/rtk-ai/rtk.git

## Step 6: Compress biomni for Auditor context
# Clone biomni next to emil-argos
cd ..
git clone https://github.com/snap-stanford/Biomni.git biomni
cd emil-argos

# Create compressed tool registry (this is what Auditor reads at runtime)
repomix ../biomni/biomni/tool/tool_description/ \
  --output config/auditor_tools.md \
  --include "*.py" \
  --compress
# Result: ~50KB instead of ~500KB — fits in Auditor's context easily

## Step 7: Convert real examples to fixtures
# Create tests/fixtures/p1_normalization.json manually from the PDF:
# (we'll write the parser in Day 1, but seed the fixture manually first)
cat > tests/fixtures/p1_normalization.json << 'EOF'
{
  "query": "Which normalization and batch correction methods are used in lupus single-cell RNA-seq datasets, and how are batch effects handled across patients or experiments?",
  "query_type_expected": "methods",
  "response_text": "[paste P1 text here]",
  "images": [],
  "pmids": ["32747814", "35563556", "36703979", "40539001"],
  "expected_confidence_range": [0.70, 0.90]
}
EOF

## Step 8: Initialize wiki
cat > wiki/AGENT.md << 'EOF'
# ThinkBio Emil Research Wiki — Agent Schema
# The agent reads and writes this wiki. You read it.

## Conventions
- Every page has YAML frontmatter: title, domain, last_updated, session_count
- Claims always cite PMIDs inline: [claim] (PMID: 32747814)
- Contradictions marked: ⚠️ CONFLICT: [description]
- Confidence noted: 🔴 <0.5 | 🟡 0.5-0.75 | 🟢 >0.75

## Page types
- domains/{name}/overview.md — synthesis of what's known
- domains/{name}/methods.md — what tools/params work for this domain
- users/{id}/interests.md — what this user cares about
- tools/{name}.md — performance notes, working params, failures
- users/{id}/sessions/{ts}/ — full execution traces

## Index format
Each entry in index.md:
| Page | Domain | Last Updated | Sessions | Summary |

## Log format
## [YYYY-MM-DD HH:MM] session | {query_truncated_50chars} | {status}
EOF

touch wiki/index.md wiki/log.md
mkdir -p wiki/domains/lupus wiki/domains/scrna wiki/tools wiki/users

## Step 9: Verify directory structure
find emil-argos -type f | head -30
# Should show clean structure

## Step 10: Test token budget
# Check free tier limits
# Gemini 2.5 Pro free: 25 requests/day, 1M tokens/min input
# Gemini 2.5 Flash free: 500 requests/day, 1M tokens/min input
# Strategy: Pro for reasoning layers, Flash for parsing/filing
# One full pipeline run ≈ 8-12 Pro calls + 4-6 Flash calls
# Budget: ~3-4 full runs per day on free tier

echo "Setup complete. Run: source .venv/bin/activate"