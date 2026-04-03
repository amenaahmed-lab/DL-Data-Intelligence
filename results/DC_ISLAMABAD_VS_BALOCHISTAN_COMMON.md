# What is common: Islamabad Digital Coach vs Balochistan Digital Coach

**Purpose:** Show what aligns between the two so you can compare or combine observation data across regions.

---

## 1. Tables that exist in both

| Table | Islamabad DC | Balochistan DB |
|-------|--------------|----------------|
| **observations** | Yes | Yes |
| **lesson_plans** | Yes | Yes |
| **session** | Yes | Yes (identical schema) |

Only these three tables exist in both databases. Everything else is specific to one side.

---

## 2. What’s truly common (same column name and type)

### session

**Fully aligned.** Same columns and types in both.

| Column | Type |
|--------|------|
| sid | character varying |
| sess | json |
| expire | timestamp without time zone |

You can treat `session` as one schema across Islamabad and Balochistan.

---

### observations

**7 columns with same name and type:**

| Column | Type |
|--------|------|
| id | character varying |
| lesson_plan_id | (DC: character varying, Bal: text – compatible) |
| audio_url | text |
| task_id | text |
| status | text |
| created_at | timestamp without time zone |
| teacher_id | text |
| feedback_loop_json | jsonb |

These are safe to use in cross-DB queries (e.g. same SELECT list for both).

**Same name, different type:**  
- `lesson_plan_id`: DC = character varying, Bal = text (both string-like; fine for comparison).

**Only in Islamabad DC (20):**  
completed_at, error_message, evidence, fde_lesson_plan_id, **feedback**, human_results, indicator_details, is_active, is_saved, lesson_plan_content, **metrics**, region, saved_at, school_emis, school_name, teacher_name, transcription, urdu_transcription, user_id, **ai_results**

**Only in Balochistan (17):**  
audio_duration, client_observation_id, date_of_recording, error_reason, **evidence_json**, **feedback_text**, grade, last_retry_at, lesson_name, lesson_number, method, **metrics_json**, retry_count, **scores_json**, subject, synced_at, week_number

So Islamabad has FICO-style fields (ai_results, human_results, indicator_details); Balochistan has scores_json, feedback_text, metrics_json, evidence_json. Different shapes, same idea.

---

### lesson_plans

**5 columns with same name and type:**

| Column | Type |
|--------|------|
| id | character varying |
| title | text |
| subject | text |
| grade | text |
| created_at | timestamp without time zone |

**Same name, different type (4):**  
conclusion, explanation, homework, opening – **DC: text**, **Bal: jsonb**. Same meaning, different storage.

**Only in Islamabad DC (7):**  
classroom_setup, content, guided_practice, independent_practice, resources, student_learning_objective, summary

**Only in Balochistan (10):**  
chapter, duration, lesson_data, lesson_name, lesson_number, practice, raw_json, teacher_id, updated_at, week_number

---

## 3. Semantic mapping: observations (equivalent concepts)

For “same thing, different name” you can map like this when building a unified view or report:

| Islamabad DC | Balochistan DB | Meaning |
|--------------|----------------|---------|
| id | id | Observation ID |
| lesson_plan_id | lesson_plan_id | Link to lesson plan |
| audio_url | audio_url | Recording URL |
| task_id | task_id | Task/job ID |
| status | status | Status |
| created_at | created_at | When created |
| teacher_id | teacher_id | Teacher |
| feedback_loop_json | feedback_loop_json | Loop metadata |
| **feedback** | **feedback_text** | Written feedback to teacher |
| **metrics** | **metrics_json** | Metrics (e.g. talk time, questions) |
| **evidence** | **evidence_json** | Evidence blobs |
| **ai_results** | **scores_json** | AI scores/analysis |

Islamabad-only fields (e.g. human_results, indicator_details, school_name, region) have no direct Balochistan column; Balochistan-only (grade, subject, week_number, lesson_number) have no direct Islamabad column. You can still use the common + mapped columns for cross-DB comparisons.

---

## 4. How to use this for “common” views

**Option A – Common columns only (observations)**  
In both DBs you can safely SELECT the same list:

- id, lesson_plan_id, audio_url, task_id, status, created_at, teacher_id, feedback_loop_json  

Then union or compare in your tool (e.g. SQL in each DB + union in app, or copy into a warehouse).

**Option B – Semantic union**  
Define one “observation” shape and map both schemas into it, e.g.:

- feedback = DC.feedback OR Bal.feedback_text  
- metrics = DC.metrics OR Bal.metrics_json  
- scores/analysis = DC.ai_results OR Bal.scores_json  
- evidence = DC.evidence OR Bal.evidence_json  

Add region = 'Islamabad' vs 'Balochistan' so you can filter and compare by region.

**Option C – session**  
Use as-is; schema is identical. No mapping needed.

---

## 5. Summary

| Table | Truly common (same name + type) | Same name, different type | Semantic equivalents (different names) |
|-------|---------------------------------|----------------------------|----------------------------------------|
| **session** | 3 columns (full match) | 0 | 0 |
| **observations** | 7 columns | 1 (lesson_plan_id) | feedback↔feedback_text, metrics↔metrics_json, evidence↔evidence_json, ai_results↔scores_json |
| **lesson_plans** | 5 columns | 4 (conclusion, explanation, homework, opening: text vs jsonb) | 0 |

So: **session** is fully common; **observations** and **lesson_plans** share a core set of columns and a few clear semantic pairs, with the rest being DC-specific or Balochistan-specific.

**Script:** `dc_balochistan_common.py` (read-only).
