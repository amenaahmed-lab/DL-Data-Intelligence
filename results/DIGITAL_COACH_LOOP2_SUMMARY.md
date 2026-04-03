# Digital Coach: Loop 2 (Observation → Action → Re-observation) – Data Summary

**Database:** Digital Coach (Neon PostgreSQL)  
**Purpose:** Understand what data exists to track Loop 2 closure.

---

## 1. Schema – Tables and Columns

### Core tables for Loop 2

| Table | Rows | Purpose |
|-------|------|---------|
| **observations** | 306 | Central table: FICO observation, AI/human ratings, feedback text, loop metadata |
| **lesson_plans** | 1 | Lesson plan content (linked via `observations.lesson_plan_id`) |
| **users** | 56 | Users (e.g. observers/DCs) |

### `observations` columns (relevant to Loop 2)

| Column | Type | Role in Loop 2 |
|--------|------|----------------|
| `id` | varchar | Observation ID |
| `user_id` | varchar | Observer/user |
| `teacher_id`, `teacher_name` | text | Teacher (action taker) |
| `school_name`, `school_emis`, `region` | text | Context |
| `created_at`, `completed_at` | timestamp | When observation happened |
| `status` | text | `completed` / `failed` / `processing` |
| **`feedback`** | text | **DC feedback text (given to teacher)** |
| **`feedback_loop_json`** | jsonb | **Loop metadata: improvement_areas, progress_comparison, is_first_observation, feedback_incorporated** |
| `ai_results`, `human_results` | jsonb | AI and human FICO/indicator scores |
| `indicator_details`, `evidence`, `metrics` | jsonb | Indicator-level detail |
| `lesson_plan_id`, `transcription`, `audio_url` | various | Inputs to observation |

### Other tables (operational / not loop stages)

- `api_errors_dc`, `costs_summary_dc`, `openai_usage_dc`, `requests_dc`, `requests_summary_dc`, `session`, `sonix_usage_dc`, `system_health_dc`, `users_teacherprofile`, `users_user`

---

## 2. Observations by month

| Month | Count |
|-------|--------|
| 2025-11 | 50 |
| 2025-12 | 14 |
| 2026-01 | 208 |
| 2026-02 | 34 |
| **Total** | **306** |

*(Month from `observations.created_at`.)*

---

## 3. Data showing whether teachers received feedback

- **Feedback generated (DC “feedback given”):**
  - **301 of 306** observations have non-null **`observations.feedback`** (text).
  - So we can say feedback was **generated** for almost all completed observations.
- **No explicit “feedback viewed” or “feedback delivered” event:**  
  There is no table or column that records whether/when the teacher opened or viewed the feedback (e.g. no view event, no delivery log).
- **Re-observation and “feedback incorporated” (Loop 2 closure):**
  - **`feedback_loop_json`** (250 of 306 non-null) includes:
    - **`improvement_areas`** – areas to work on (from this observation).
    - **`progress_comparison`** – comparison to previous observation (non-null in **23** of 250).
    - **`is_first_observation`** – true for **227**, false for **23** (i.e. 23 are re-observations).
    - **`feedback_incorporated`** – text like “2 of 3 areas from your last observation showed improvement” (non-null in **23** of 250).
  - So we have **23** observations where we can infer: this was a re-observation and we have a narrative of “feedback incorporated” (improvement vs last time). No separate “action taken” event table.

---

## 4. What data exists to track Loop 2?

**Loop 2 stages:**  
FICO Observation → DC Feedback Given → Feedback Viewed → Action Taken → Re-observation → Improvement on Indicator  

| Stage | Data in Digital Coach DB? | Where |
|-------|----------------------------|--------|
| **FICO Observation** | Yes | `observations` (created_at, completed_at, ai_results, human_results, indicator_details) |
| **DC Feedback Given** | Yes (inferred) | `observations.feedback` non-null (301/306) |
| **Feedback Viewed** | No | No view/delivery event table or column |
| **Action Taken** | No (only inferred) | No explicit “action taken” event; inferred only from re-observation + `feedback_incorporated` |
| **Re-observation** | Partially | 23 observations with `is_first_observation = false` and same teacher (re-observation implied) |
| **Improvement on Indicator** | Partially | `feedback_loop_json.feedback_incorporated` and `progress_comparison` (23 observations) |

**Summary:**  
We can measure **observation volume**, **feedback generated**, and **re-observation with improvement narrative** (23 cases). We **cannot** measure **feedback viewed** or **explicit action taken**; those stages are not in the database. Loop 2 closure rate (e.g. “% re-observed with improvement”) can be approximated using `feedback_incorporated` / `is_first_observation`, but the target 25% closure definition would need to be aligned to these available fields (and the small re-observation count).

---

## 5. Suggested next steps

1. **Define Loop 2 closure** in terms of existing fields (e.g. % of teachers with at least one re-observation where `feedback_incorporated` is non-null).
2. **Add instrumentation** for “feedback viewed” (and optionally “action taken”) if product can emit events, so Loop 2 can be tracked stage-by-stage.
3. **Report** monthly observation counts and “re-observations with feedback_incorporated” (e.g. 23/306 or by teacher/school) as the current Loop 2 proxy.
