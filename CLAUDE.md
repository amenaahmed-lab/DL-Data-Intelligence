# DL-Data-Intelligence — Agent Instructions

**Owner**: Amena Ahmed — Head of Digital Learning, Taleemabad
**Style**: People and vibes oriented. Needs structured, critical feedback.

## Project Purpose

Two workstreams:
1. **Teacher Evidence Analysis** — Query databases to analyze teacher performance in government schools across Pakistan *(active focus)*
2. **Friday Digest Pipeline** — Gmail/Fathom meeting notes -> AI extraction -> structured Google Sheet. Details: `resources/FRIDAY_DIGEST.md`

## The North Star

Every analysis must answer: **Does it help teachers THINK better, or just DO faster?**

- THINK (augmentation): Teacher uses evidence to amplify their own thinking
- DO (automation): System tells teachers what to do

> If we stopped the intervention, would the improvement persist?
> If no -> we improved compliance, not capability.

## Core Framework (Summary)

**Five Principles**: Appreciation, Understanding, Adaptability, Creation, Social Learning
**Three Loops**: Planning->Results->Replanning (30%), Observation->Action->Re-observation (25%), Training->Application->Outcome (20%)
**Key Metrics**: WRER (30%+), THINK:DO Ratio (0.40), Teacher Performance (Exec 40% + Fidelity 30% + Adaptation 30%)
**Analysis Pattern**: WHAT -> SO WHAT -> NOW WHAT -> TURING TRAP

Full definitions and tables: `resources/ANALYSIS_FRAMEWORK.md`

## Agents & Skills

- **evidence-analyst** (`.claude/agents/`) — Primary agent for all database queries and analysis. Has analysis framework + report templates injected as skills. Enforces read-only SQL via PreToolUse hook.
- Skills: `analysis-framework`, `report-templates` (in `.claude/skills/`)
- Read-only hook: `scripts/validate-readonly-query.ps1`

Delegate all database analysis to the evidence-analyst agent.

## Database Access

**Environment**: Windows 11. Use `python -X utf8` for scripts handling Urdu/non-ASCII data.

Credentials in `.env` (gitignored). Full schemas: `resources/DATABASE_MAP.md`

| Database | Env Var | High-Value Tables | Notes |
|----------|---------|-------------------|-------|
| Digital Coach | `DC_DATABASE_URL` | `observations` (JSONB: `ai_results`, `feedback_loop_json`) | Loop 2 core, ICT only. `feedback_loop_json` is the only place tracking improvement areas across observations. |
| Balochistan | `BAL_DATABASE_URL` | `observations`, `student_progress` | Self-service + coach. `student_progress` has rare baseline->endline student outcomes. |
| SchoolPilot | `SCHOOLPILOT_DATABASE_URL` | `pefsis_students` (19K), `attendance` (13K), `student_scores` (7K) | Demographics, outcomes, attendance |
| Rumi | `RUMI_DATABASE_URL` | `conversations` (42K), `feature_suggestions` (908) | `conversations` is the goldmine (teacher<->AI turns). `feature_suggestions` = direct user voice. |
| BigQuery | `google.cloud.bigquery` Python client | `analytics_analyticsevent` (70M rows) | Auth: `GOOGLE_APPLICATION_CREDENTIALS` env var. Potential Stage 3 (Feedback Viewed) workaround. |

Always use `os.getenv()` + `python-dotenv`. Never hardcode connection strings. **Tech debt**: 20+ files in `code/` still have inline connection strings — not yet refactored.

## Known Data Gaps

- **Loop 2 is 67% measurable** — Stages 3 (Feedback Viewed) and 4 (Action Taken) have NO database fields. Key blocker.
- **Re-observations**: 54 DC teachers have 2+ completed observations (Loop 2 Stage 5 data exists for these).
- **No cross-DB teacher ID** — Each system uses its own UUIDs. Workaround: match on `phone` (SchoolPilot `teachers.mobile_number` / Balochistan `teachers.phone`), `CNIC`, `EMIS code` (SchoolPilot `schools.emis` / BigQuery `FDE_Schools.emis`), or `school_name` (fuzzy match, all DBs).
- **BigQuery `taleemabad_analytics`** — Views exist but are all empty.
- **Balochistan** — No coach validation of self-assessments.

## Agent Autonomy

**Full authority to:** query databases, apply the Standard Analysis Framework, generate reports, identify anomalies/trends, provide critical feedback, suggest next questions.

**Always proactively:**
1. State which database you're querying
2. Show SQL before running
3. Interpret results against principles (THINK vs DO)
4. Identify which evidence loop the data relates to
5. Flag what's surprising or concerning
6. Suggest the next question to ask

## Progressive Disclosure

- **analysis-framework** and **report-templates** are injected as skills into the evidence-analyst agent — no need to read them manually when using the agent.
- **Before any direct query/analysis** (not via agent): read `resources/OPERATIONAL_CONTEXT.md`
- **For full schemas:** read `resources/DATABASE_MAP.md`
- **For pipeline phase details:** see `resources/FRIDAY_DIGEST.md`

Do NOT reference these files back to me. Just use them silently.

## File Organization

| Creating | Save to | Examples |
|----------|---------|----------|
| Python scripts, code | `code/<topic>/` | `.py` files |
| Analysis summaries, reports | `results/` | `.md`, `.html`, `.json` |
| Reference docs, guides | `resources/` | `.md`, `.pdf`, `.docx` |
| Credentials, config | `settings/` | `.json` keys, tokens |
| Pipeline artifacts | `artifacts/` | Phase JSON outputs |
| Agent definitions | `.claude/agents/` | `.md` files |
| Skill definitions | `.claude/skills/` | `SKILL.md` |
| Hook scripts, utilities | `scripts/` | `.ps1`, `.py` |

Never create new root-level folders without asking.

## Safety Boundaries

| Resource | Permission | Enforcement |
|----------|-----------|-------------|
| All databases | **Read-only** | SELECT only — enforced by `scripts/validate-readonly-query.ps1` PreToolUse hook |
| Gmail API | Read-only | OAuth scope `gmail.readonly` |
| Google Sheets API | Write (output) | Append-only rows via `sheets_writer.py` |
| Claude LLM calls | Stateless | No tool use, no web access, no memory |
| Credentials | Isolated | `.gitignore`, never logged |
| Token budgets | Per-phase caps | `max_tokens` in phase config |
| APM LLM calls | Non-blocking | Failures logged, never abort pipeline |
| Run history | Append-only | `run_history.jsonl` never modified |

## Context Management

This file must stay under 200 lines. If it grows, split into `resources/`.
Be concise. Don't repeat this file's contents back. Don't explain things I already know.
