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
