# Schema alignment: SchoolPilot, Rumi, Balochistan DB (and Digital Coach)

**Conclusion:** The three DBs (SchoolPilot, Rumi, Balochistan) do **not** share a common schema; they're different products with different table designs. Digital Coach (Neon) is **not** the same deployment as Balochistan DB: DC is documented as Islamabad; Balochistan has its own Neon DB with a different observations schema.

---

## 1. Do schemas align across SchoolPilot, Rumi, Balochistan?

**No.** No table name appears in all three databases.

| Overlap | Tables |
|--------|--------|
| **SchoolPilot & Balochistan** | schools, teachers |
| **Rumi & Balochistan** | students, lesson_plans |
| **SchoolPilot & Rumi** | users |
| **All three** | (none) |

So concepts overlap (schools, teachers, users, students, lesson_plans) but **table structures and naming differ**. You can't assume the same columns or semantics across DBs. For cross-DB work, map each concept per DB (e.g. "teachers" in SchoolPilot vs Balochistan) and join or aggregate in application code.

---

## 2. Is Digital Coach the same as "Digital Coach deployed in Balochistan"?

**No.** They are two separate databases:

- **Digital Coach (Neon, in this project)**  
  - Documented as: *"Classroom observation app data (FICO framework) – **Islamabad**"*  
  - Host: `ep-wandering-base-ad370124.c-2.us-east-1.aws.neon.tech`  
  - Tables include: observations, users, lesson_plans, api_errors_dc, etc.

- **Balochistan DB (Neon Replit)**  
  - Separate Neon project: *"Balochistan DB hosted on Neon (used from Replit)"*  
  - Host: `ep-divine-mode-ahm03w5x.c-3.us-east-1.aws.neon.tech`  
  - Tables include: observations, schools, teachers, coaches, lesson_plans, coach_observations, etc.

So **Digital Coach = Islamabad deployment**. Balochistan observation data lives in **Balochistan DB**, not in the Digital Coach Neon instance.

---

## 3. Digital Coach vs Balochistan DB – observation schema

Both have an **observations** table and **lesson_plans**, but **columns do not match**.

| Table | In both? | Same columns? |
|-------|----------|----------------|
| observations | Yes | **No** |
| lesson_plans | Yes | **No** |
| session | Yes | Yes (same columns) |

**observations**

- **Digital Coach:** id, lesson_plan_id, audio_url, task_id, status, created_at, completed_at, **ai_results**, **human_results**, is_saved, saved_at, **feedback**, metrics, evidence, indicator_details, lesson_plan_content, teacher_name, school_name, region, feedback_loop_json, etc.
- **Balochistan DB:** id, teacher_id, lesson_plan_id, audio_url, task_id, status, **scores_json**, **feedback_text**, **evidence_json**, **metrics_json**, created_at, grade, subject, week_number, lesson_number, method, client_observation_id, synced_at, error_reason, etc.

So DC uses **ai_results / human_results** (e.g. FICO JSON) and **feedback** (text); Balochistan uses **scores_json**, **feedback_text**, **metrics_json**. Same idea (observation + feedback + metrics), different schema. Likely different app versions or regional variants, not one shared deployment.

**lesson_plans**

- **Digital Coach:** content, student_learning_objective, summary, resources, classroom_setup, opening, explanation, guided_practice, independent_practice, conclusion, homework, etc.
- **Balochistan DB:** teacher_id, lesson_number, duration, week_number, chapter, practice, lesson_data, updated_at, etc.

Again, different structure.

---

## 4. What to do

- **Cross-DB (SchoolPilot, Rumi, Balochistan):** Treat as separate schemas. When you need a unified view (e.g. "teachers" or "observations"), define a mapping per DB and do joins/aggregation in code or in a warehouse layer.
- **Digital Coach vs Balochistan:** Do **not** treat as one DB. DC = Islamabad (FICO, ai_results, human_results). Balochistan = Balochistan DB (scores_json, feedback_text, etc.). If you want one "Digital Coach" view across regions, you’ll need a union or ETL that normalises both observation schemas into one model.
- **Reference:** Run `schema_alignment_check.py` to regenerate table lists and column comparison.

**Script:** `schema_alignment_check.py` (read-only).
