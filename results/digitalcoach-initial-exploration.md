# Digital Coach Database: Initial Exploration

**Run date:** 2026-02-10
**Database:** Digital Coach (Neon PostgreSQL)
**Region covered:** ICT only
**Date range:** 2025-11-20 to 2026-02-10 (30 active days)

---

## Q1: How many observations exist?

| Metric | Count |
|--------|-------|
| **Total observations** | **439** |
| Completed | 404 |
| Other status (pending/failed) | 35 |

```sql
SELECT
    COUNT(*) AS total_observations,
    COUNT(CASE WHEN status = 'completed' THEN 1 END) AS completed,
    COUNT(CASE WHEN status != 'completed' OR status IS NULL THEN 1 END) AS other_status
FROM observations
```

> DATABASE_MAP estimated "70+ observations" — actual is **439 (404 completed)**. 6x more data than documented.

---

## Q2: How many unique teachers have observations?

| Metric | Count |
|--------|-------|
| **Unique teachers** | **307** |
| With completed observations | 295 |

```sql
SELECT
    COUNT(DISTINCT teacher_id) AS unique_teachers,
    COUNT(DISTINCT CASE WHEN status = 'completed' THEN teacher_id END) AS with_completed
FROM observations
WHERE teacher_id IS NOT NULL AND teacher_id != ''
```

---

## Q3: Teachers with 2+ observations (re-observed)

**48 teachers** re-observed → **107 total observations** from this group.

| Observation count | Teachers |
|-------------------|----------|
| 2 observations | 43 |
| 3 observations | 2 |
| 4 observations | 2 |
| 7 observations | 1 |

```sql
SELECT teacher_id, COUNT(*) AS obs_count
FROM observations
WHERE status = 'completed' AND teacher_id IS NOT NULL AND teacher_id != ''
GROUP BY teacher_id
HAVING COUNT(*) >= 2
```

**Re-observation rate:** 48 / 295 = **16.3%**

---

## Q4: Average FICO scores

### Score structure (correction to DATABASE_MAP)

FICO scores are **NOT numeric 1-4**. They are per-indicator **YES / PARTIAL / NO / N/A** stored in `ai_results` JSONB:

- **Section B**: 13 indicators (B1-B13) — Instructional practices
- **Section C**: 11 indicators (C1-C11) — Classroom environment
- **Section D**: 6 indicators (D1-D6) — Assessment & reflection

Conversion: YES = 1.0, PARTIAL = 0.5, NO = 0.0, N/A = excluded.

### Aggregate scores (404 completed observations)

| Metric | Value |
|--------|-------|
| **Overall average** | **83.3%** |
| Median | 91.7% |
| Std deviation | 21.6% |
| Min | 0.0% |
| Max | 100.0% |

### By section

| Section | Average | n |
|---------|---------|---|
| B — Instructional practices | **85.2%** | 404 |
| C — Classroom environment | **88.7%** | 404 |
| D — Assessment & reflection | **64.9%** | 392 |

**Section D is the weakest.** Assessment & reflection lags instruction by 20+ points.

### Distribution

| Score range | Count | % |
|-------------|-------|---|
| 80-100% | 305 | 75.5% |
| 60-80% | 56 | 13.9% |
| 40-60% | 19 | 4.7% |
| 20-40% | 8 | 2.0% |
| 0-20% | 16 | 4.0% |

**75% scoring 80%+.** Skewed high — could indicate inflated AI scoring. Worth validating against `human_results`.

---

## Q5: Do we have feedback_viewed_at or action_taken data?

### Direct columns: NO

No `feedback_viewed_at` or `action_taken` columns exist in any table. No separate `feedback`, `coaching_sessions`, or `behavior_change` tables exist.

### What DOES exist: `feedback_loop_json`

349 of 439 observations have this JSONB field with these keys:

| Key | Purpose |
|-----|---------|
| `is_first_observation` | Whether this is the teacher's first observation |
| `feedback_incorporated` | Text describing what feedback was incorporated |
| `improvement_areas` | Areas identified for improvement |
| `progress_comparison` | Comparison against previous observation |

### `feedback_incorporated` distribution

| Status | Count |
|--------|-------|
| NULL (no text) | 301 |
| **Has text** | **48** |

The 48 records with `feedback_incorporated` text align with the 48 re-observed teachers. This is the closest proxy for Stage 4 (Action Taken) — but it appears to be **AI-generated summary, not teacher self-report**. Needs validation.

---

## Schema: Full table inventory

| Table | Purpose |
|-------|---------|
| `observations` | Core data — 28 columns, all FICO + feedback + metadata |
| `lesson_plans` | Lesson plan content |
| `users` / `users_user` / `users_teacherprofile` | User & teacher profiles |
| `session` | Session tracking |
| `api_errors_dc` / `requests_dc` / `requests_summary_dc` | API & request logs |
| `costs_summary_dc` / `openai_usage_dc` / `sonix_usage_dc` | Cost & usage tracking |
| `system_health_dc` | System health |

**13 tables total.** Everything observation-related is in one table.

---

## Loop 2 Gap Analysis (updated with real data)

| Stage | Data Source | Measurable? | Evidence |
|-------|------------|-------------|----------|
| 1. Observation | `observations` table | **YES** | 404 completed |
| 2. Feedback Given | `feedback` column + `ai_results` | **YES** | Text feedback per observation |
| 3. Feedback Viewed | — | **NO** | No tracking exists |
| 4. Action Taken | `feedback_incorporated` (JSON) | **PARTIAL** | 48 records with text (AI-generated?) |
| 5. Re-observation | 2nd observation record | **YES** | 48 teachers re-observed |
| 6. Improvement | Section B/C/D score comparison | **YES** | Can compare across observations |

**Loop 2 measurability: ~67%** (Stages 3 and 4 remain gaps)

---

## Corrections to DATABASE_MAP

| What was documented | What we actually found |
|---------------------|----------------------|
| 70+ observations | **439 observations (404 completed)** |
| FICO scores are numeric 1-4 per 6 dimensions | **YES/PARTIAL/NO/N/A per 30 indicators across 3 sections** |
| Separate `feedback` table with 200+ records | **No separate table; `feedback` is a text column on observations** |
| `coaching_sessions` table might exist | **Does not exist** |
| `dashboard_logs` table for workaround | **Does not exist** |
| Stage 4 completely missing | **Partial: 48 `feedback_incorporated` records** |
| Multiple regions | **ICT only** |

---

## Suggested next investigations

1. **Validate `feedback_incorporated` text** — Is it AI-generated or teacher self-report? (THINK vs DO question)
2. **Compute improvement for 48 re-observed teachers** — Compare section scores across observations
3. **Investigate score inflation** — Compare `ai_results` vs `human_results` for same observations
4. **Explore `human_results`** — How many have both AI and human scores? What's the agreement rate?
5. **Update DATABASE_MAP** — Correct schema documentation
