# DATABASE MAP
## Technical Reference for All Data Sources
*Last verified: 2026-02-11 via live queries against all 5 databases*

---

## QUICK REFERENCE

| Database | Type | Size | Primary Use | Critical Gap |
|----------|------|------|-------------|--------------|
| **BigQuery** | GCP (15 datasets, 600+ tables) | 70M+ events, ~47 GB | Event analytics, TEACH observations, training, WhatsApp coaching | `taleemabad_analytics` views all empty |
| **SchoolPilot** | PostgreSQL (Neon) | 632 teachers, 232 schools | Demographics, training, attendance, school infrastructure | No direct link to DC teacher_ids |
| **Digital Coach** | PostgreSQL (Neon) | 449 observations, 311 teachers | Loop 2 — FICO scores, AI feedback, re-observations | **NO feedback_viewed or action_taken fields** |
| **Rumi** | Supabase (PostgreSQL) | 1,900 users, 42K conversations | AI coaching effectiveness, lesson plan generation | Limited outcome tracking |
| **Balochistan** | PostgreSQL (Neon) | 2,758 observations, 87 teachers | Self-service model, student baseline→endline | No coach validation of self-assessments |

---

## 1. DIGITAL COACH (PostgreSQL — Neon)

### Overview

**What it is:** Core Loop 2 database. Audio-based lesson observations processed by AI to generate FICO scores and feedback.

**Size:** 449 observations, 311 unique teachers, 41 coaches
**Region:** ICT only
**Date range:** Nov 20 2025 → Feb 10 2026
**Connection:** `DC_DATABASE_URL` in `.env`

### Tables

| Table | Rows | Purpose |
|-------|------|---------|
| **observations** | 449 | Lesson observation records with AI-generated scores and feedback |
| openai_usage_dc | 9,581 | OpenAI API call logs |
| requests_dc | 4,952 | API request tracking |
| sonix_usage_dc | 4,469 | Audio transcription (Sonix) usage |
| system_health_dc | 1,127 | System health monitoring |
| users | 56 | Coach/staff accounts |
| session | 39 | Web sessions |
| lesson_plans | 1 | Lesson plan reference |

### observations — Primary Table

```sql
-- Key columns (actual schema)
id              VARCHAR PRIMARY KEY
user_id         VARCHAR     -- Coach who initiated (FK → users)
teacher_id      VARCHAR     -- Teacher being observed
teacher_name    VARCHAR     -- Teacher display name
school_name     VARCHAR     -- School name
region          VARCHAR     -- Always 'ict'
grade           VARCHAR     -- e.g. 'Grade 3'
subject         VARCHAR     -- e.g. 'English Literacy'
status          VARCHAR     -- completed|failed|processing
audio_url       VARCHAR     -- S3/storage link to recording
transcription   TEXT        -- Full lesson transcription
feedback        TEXT        -- AI-generated feedback text (414 have this)
ai_results      JSONB       -- Full AI analysis (see structure below)
metrics         JSONB       -- Extracted metrics (mirrors ai_results.metrics)
scores_json     JSONB       -- FICO dimension scores
feedback_loop_json JSONB    -- Improvement tracking across observations
method          VARCHAR     -- recorded|uploaded
audio_duration  INTEGER     -- Duration in seconds
created_at      TIMESTAMP
```

**Status breakdown:** 414 completed, 34 failed, 1 processing

### ai_results JSONB Structure

```json
{
  "metrics": {
    "total_questions": 3,
    "open_ended_questions": 2,
    "closed_ended_questions": 1,
    "open_ended_examples": ["..."],
    "closed_ended_examples": ["..."],
    "student_talk_percentage": 0,
    "teacher_talk_percentage": 100,
    "group_work_time": 0,
    "independent_work_time": 0,
    "total_duration_minutes": 0
  }
}
```

### feedback_loop_json Structure

```json
{
  "is_first_observation": true,
  "improvement_areas": [
    {
      "indicator_code": "D5",
      "indicator_name": "Engagement During Lesson Closure",
      "current_score": "No",
      "priority": 7
    }
  ],
  "feedback_incorporated": null,
  "progress_comparison": null
}
```

### Key Stats
- **54 teachers have 2+ completed observations** (re-observation exists for Loop 2 Stage 5)
- Feedback is a TEXT column on observations, not a separate table
- No `feedback_viewed_at` field anywhere — **Stage 3 unmeasurable**
- No `action_taken` field — **Stage 4 unmeasurable**
- `feedback_loop_json.feedback_incorporated` exists but is always null

### Connection

```python
import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()
conn = psycopg2.connect(os.getenv("DC_DATABASE_URL"))
```

---

## 2. BALOCHISTAN (PostgreSQL — Neon)

### Overview

**What it is:** Full school management system for the Balochistan winter school program. Includes observations, lesson plans, student tracking, attendance, training, and coach visits.

**Size:** 2,758 observations, 87 teachers, 17 schools, 2,247 students
**Date range:** Jan 5 2026 → Feb 11 2026 (active, growing daily)
**Connection:** `BAL_DATABASE_URL` in `.env`

### Tables

| Table | Rows | Purpose |
|-------|------|---------|
| **user_engagement_events** | 166,793 | App usage event tracking |
| **lesson_section_progress** | 19,275 | Which lesson sections teachers viewed |
| **audio_chunks** | 16,212 | Recording audio segments |
| **lesson_completions** | 4,101 | Lessons marked as completed |
| **observations** | 2,758 | AI-processed lesson observations |
| **student_progress** | 2,468 | Baseline → endline student tracking |
| **students** | 2,247 | Student roster (name, grade, gender, school) |
| **teacher_daily_attendance** | 1,611 | GPS-verified teacher check-ins |
| **students_attendance** | 1,490 | Daily class attendance with photos |
| **timetable_entries** | 627 | Weekly lesson schedules |
| **coach_observations** | 374 | Coach-conducted observations (separate from teacher self-obs) |
| **coach_attendance** | 231 | Coach school visit GPS logs |
| **training_progress** | 217 | Training video completion tracking |
| **lesson_plans** | 191 | Structured lesson plans (JSONB sections: opening, explanation, practice, conclusion) |
| **school_visit_observations** | 117 | Coach school visit reports (full_form_json) |
| **teachers** | 87 | Teacher roster (phone, CNIC, grades, subjects) |
| **coaches** | 19 | Field coaches (assigned_teacher_ids, school_ids) |
| **schools** | 17 | Schools (district, lat/long, BEMIS code) |
| **scheduled_observations** | 9 | Upcoming planned observations |
| **training_videos** | 5 | Training video catalog |

### observations — Primary Table

```sql
id                    VARCHAR PRIMARY KEY
teacher_id            VARCHAR
lesson_plan_id        VARCHAR
audio_url             VARCHAR
task_id               VARCHAR
status                VARCHAR     -- completed|pending|processing|failed
scores_json           JSONB       -- FICO dimension scores (same structure as DC)
feedback_text         TEXT        -- AI-generated feedback
evidence_json         JSONB       -- Evidence supporting scores
metrics_json          JSONB       -- Lesson metrics
feedback_loop_json    JSONB       -- Improvement tracking
grade                 VARCHAR     -- e.g. 'Grade 5'
subject               VARCHAR     -- e.g. 'English Literacy', 'Urdu Literacy'
week_number           INTEGER
lesson_number         INTEGER
lesson_name           VARCHAR
date_of_recording     VARCHAR
method                VARCHAR     -- recorded|uploaded
audio_duration        INTEGER
client_observation_id VARCHAR     -- ID from mobile app
synced_at             TIMESTAMP
retry_count           INTEGER
error_reason          VARCHAR
created_at            TIMESTAMP
```

**Status breakdown:** 2,089 completed, 581 pending, 77 processing, 11 failed
**73 unique teachers** have observations

### student_progress — Baseline→Endline (Rare & Valuable)

```sql
id                      VARCHAR PRIMARY KEY
teacher_id              VARCHAR
student_id              VARCHAR
subject                 VARCHAR
baseline_highest_task   INTEGER
baseline_level          VARCHAR
endline_highest_task    INTEGER
endline_level           VARCHAR
created_at              TIMESTAMP
updated_at              TIMESTAMP
```

**2,468 rows** — Direct measurement of student learning outcomes.

### user_engagement_events — App Usage Tracking

```sql
id          INTEGER PRIMARY KEY
user_id     VARCHAR
user_role   VARCHAR     -- teacher|coach
event_type  VARCHAR     -- Feature-level events
feature_name VARCHAR
duration    INTEGER
is_offline  BOOLEAN
timestamp   TIMESTAMP
```

**166,793 events** — Can analyze which features teachers use and for how long.

### Key Differences from DC
- Teachers do self-observations (no coach required)
- Coach observations exist separately (374 vs 2,758 teacher obs)
- Has student baseline→endline tracking (DC does not)
- Has GPS-verified attendance for teachers and coaches
- Has full lesson plan structure (opening/explanation/practice/conclusion JSONB)
- Way more data volume (2,758 vs 449 observations)

### Connection

```python
conn = psycopg2.connect(os.getenv("BAL_DATABASE_URL"))
```

---

## 3. SCHOOLPILOT (PostgreSQL — Neon)

### Overview

**What it is:** School management platform. Teacher/school demographics, training, attendance, assessments, infrastructure audits. Multi-organization (Moawin Foundation, Akhuwat Foundation, etc.).

**Size:** 632 teachers, 232 schools, 19,283 students, 514 users
**Connection:** `SCHOOLPILOT_DATABASE_URL` in `.env`

### Tables (non-empty only)

| Table | Rows | Purpose |
|-------|------|---------|
| **pefsis_students** | 19,283 | Student records synced from government PEFSIS system |
| **webhook_events** | 18,926 | Integration/sync event logs |
| **attendance** | 13,082 | Daily teacher attendance records |
| **student_scores** | 7,273 | Assessment results (marks, grades, pass/fail) |
| **audit_log** | 2,784 | System audit trail |
| **form_responses** | 2,487 | Form submissions (school profiles, tasks) |
| **task_completions** | 2,411 | Completed task records |
| **pefsis_school_syncs** | 875 | School data sync logs with gov system |
| **teacher_quiz_attempts** | 765 | Training quiz results (score, passed) |
| **training_questions** | 742 | Quiz questions (Bloom's levels, English+Urdu) |
| **teachers** | 632 | Teacher roster |
| **users** | 514 | Platform user accounts |
| **teacher_training_progress** | 429 | Module completion tracking (video watched %, quiz passed) |
| **schools** | 232 | School registry |
| **pefsis_credentials** | 264 | Government portal credentials |
| **utility_bills** | 103 | School electricity bills |
| **training_modules** | 85 | Training video modules |
| **school_profiles** | 73 | Infrastructure audits (building safety, toilets, playground) |
| **forms** | 57 | Form definitions |
| **form_fields** | 560 | Form field definitions |
| **assessments** | 2 | Assessment definitions (Mid Term SBA) |
| **assessment_subjects** | 47 | Subject configs per assessment |
| **training_courses** | 18 | Course catalog (Classroom Management, Inclusive Education, etc.) |
| **training_levels** | 2 | Aspiring Teacher, Emerging Practitioner |
| **clusters** | 34 | School clusters |
| **districts** | 13 | Administrative districts |
| **tehsils** | 19 | Sub-district divisions |
| **organizations** | 20 | Partner organizations |
| **roles** | 18 | User role definitions |
| **tasks** | 42 | Task assignments to schools |

### teachers

```sql
id               VARCHAR PRIMARY KEY
emis             INTEGER         -- Government EMIS code
school_name      VARCHAR
teacher_name     VARCHAR
qualification    VARCHAR         -- e.g. 'M.A', 'B.Ed'
mobile_number    VARCHAR
school_id        VARCHAR
cnic             VARCHAR
joining_date     DATE
designation      VARCHAR
status           VARCHAR         -- ACTIVE
created_at       TIMESTAMP
user_id          VARCHAR         -- Links to users table
```

### schools

```sql
id                          VARCHAR PRIMARY KEY
name                        VARCHAR     -- e.g. 'GPS TARAP GULIYAL'
emis                        INTEGER     -- Government EMIS code
cluster_id                  VARCHAR
coordinator_id              VARCHAR
phase                       VARCHAR     -- '1' or '2'
tehsil_id                   VARCHAR
organization_id             VARCHAR     -- e.g. 'moawin-foundation-001'
student_sync_status         VARCHAR
last_pefsis_sync_at         TIMESTAMP
```

### student_scores

```sql
id              VARCHAR PRIMARY KEY
assessment_id   VARCHAR     -- FK to assessments
student_id      VARCHAR
subject_id      VARCHAR
marks_obtained  INTEGER
percentage      INTEGER
grade           VARCHAR     -- A+, A, B, etc.
is_passed       BOOLEAN
entered_by      VARCHAR
entered_at      TIMESTAMP
```

**7,273 rows** — Assessment results with grades and pass/fail.

### school_profiles — Infrastructure Audits

Contains JSONB fields for: building safety, classrooms, toilets, disaster preparedness, utilities (water, electricity, telephone), furniture, assets, infrastructure. Plus boolean fields for earthquake safety, fire safety, emergency exits, illegal occupation.

### Connection

```python
conn = psycopg2.connect(os.getenv("SCHOOLPILOT_DATABASE_URL"))
```

---

## 4. RUMI (Supabase — PostgreSQL)

### Overview

**What it is:** AI coaching platform. Multi-modal coaching (text, audio, image), lesson plan generation, reading assessments, feature feedback.

**Size:** 1,900 users, 42,737 conversations, 5,270 chat sessions, 5,418 audio sessions
**Connection:** `RUMI_DATABASE_URL` in `.env`

### Tables (non-empty only)

| Table | Rows | Purpose |
|-------|------|---------|
| **conversations** | 42,737 | Chat messages (teacher↔AI turns) |
| **audio_sessions** | 5,418 | Voice-based coaching sessions |
| **chat_sessions** | 5,270 | Text-based coaching sessions |
| **chat_starts** | 1,899 | Session initiation records |
| **users** | 1,900 | Teacher/user profiles |
| **lesson_plans** | 1,816 | AI-generated lesson plans |
| **lesson_plan_requests** | 1,377 | LP generation requests |
| **website_visits** | 1,063 | Traffic/visit tracking |
| **student_videos** | 975 | Video resources for students |
| **feature_suggestions** | 908 | User feedback/feature requests |
| **cta_clicks** | 670 | Call-to-action engagement tracking |
| **ama_messages** | 488 | "Ask me anything" Q&A |
| **dashboard_audit_log** | 452 | Admin action logs |
| **image_analysis_requests** | 417 | Photo-based coaching requests |
| **video_tasks** | 348 | Video processing tasks |
| **broadcast_messages** | 241 | Mass notification records |
| **reading_assessments** | 206 | Reading level tests (WCPM) |
| **coaching_sessions** | 136 | Structured coaching sessions |
| **students** | 139 | Student records |
| **coaching_quality_metrics** | 101 | Quality assessment scores |
| **ab_tests** | 3 | A/B experiment definitions |

### Key Tables

**conversations** — The richest table. Contains turn-by-turn teacher↔AI dialogue.

**feature_suggestions** (908 rows) — Direct user feedback goldmine.

**reading_assessments** (206 rows) — WCPM (Words Correct Per Minute) reading assessments.

**coaching_quality_metrics** (101 rows) — Quality scores for coaching interactions.

### Connection

```python
conn = psycopg2.connect(os.getenv("RUMI_DATABASE_URL"))
```

---

## 5. BIGQUERY (Google Cloud Platform)

### Overview

**What it is:** Central data warehouse. Contains production database mirrors, event logs, ODK field data, and analytics views.

**Project:** `niete-bq-prod`
**Size:** 15 datasets, 600+ tables, ~47 GB
**Connection:** Service account key at `settings/niete-bq-prod-key.json`

### Dataset Overview

| Dataset | Tables | Key Content | Total Size |
|---------|--------|-------------|------------|
| **tbproddb** | 455 | Main production DB — events, coaching, training, WhatsApp | ~64 GB |
| **rwp_proddb** | 260 | Rawalpindi region production DB | ~500 MB |
| **bl_proddb** | 222 | Balochistan region production DB | ~1 GB |
| **core** | 5 | Cleaned fact/dimension tables | ~46 GB |
| **odk** | 52 | Field data collection (TEACH, ASER, MELQO) | ~20 MB |
| **taleemabad_analytics** | 52 | Analytics views (ALL EMPTY) | 0 |
| **taleemabad_core** | 28 | Core content — books, exams, lesson plans | ~700 MB |
| **staging** | 4 | ETL staging (mirrors core) | ~46 GB |
| **intelligent** | 8 | Intelligence views (ALL EMPTY) | 0 |
| **marts** | 4 | Data mart views (ALL EMPTY) | 0 |
| **monitoring** | 3 | ETL health monitoring (ALL EMPTY) | 0 |
| **akademos** | 3 | Classroom observations (226) + school profiles | ~0.4 MB |
| **coach_visits** | 3 | Coach visit tracking (341 schools, visits empty) | ~0 |
| **bl_data** | 4 | Balochistan field collection (13 rows) | ~0 |
| **neondb_raw** | 1 | Raw DC observations snapshot (207) | 19 MB |

### tbproddb — The Main Production Database (455 tables)

#### High-Value Tables

| Table | Rows | Size | What it contains |
|-------|------|------|-----------------|
| `analytics_analyticsevent` | **70.1M** | 63.8 GB | Every user action across all Taleemabad products |
| `ai_chatbot_whatsappmessage` | 751K | 527 MB | Teacher↔AI WhatsApp conversations |
| `ai_chatbot_historicalwhatsappmessage` | 1.2M | 891 MB | Historical WhatsApp messages |
| `FLN_weekly_timetable_NF` | 2.8M | 232 MB | Weekly FLN timetable compliance |
| `TrainingModuleStatus` | 1.7M | 137 MB | Training module completion status per user |
| `Session Time on LP and TR` | 1.95M | 207 MB | Time spent on lesson plans and trainings |
| `Session Time on Trainings` | 1.2M | 77 MB | Training session durations |
| `all_users_weekly_NF_table` | 830K | 51 MB | Weekly user activity |
| `Overall_session_time_user` | 657K | 18 MB | Total session time per user |
| `coaching_questionoption` | 496K | 59 MB | Observation rubric answer options |
| `Training_Info_Comprehensive` | 415K | 18.8 MB | Full training records |
| `Complete_Training_Table` | 466K | 62.2 MB | Training completion records |
| `Weekly_lp_completion_stats` | 411K | 59.3 MB | Weekly lesson plan completion |
| `Daily_Timetable_Stats` | 425K | 22.3 MB | Daily timetable tracking |
| `coaching_observationanswer` | 195K | 22.8 MB | Answers to observation rubric questions |
| `coaching_observationquestion` | 125K | 23 MB | Observation rubric questions |
| `book_library_bookchapterlessonplan` | 95K | 4.9 MB | Lesson plans linked to book chapters |

#### Observation & Coaching Tables

| Table | Rows | Purpose |
|-------|------|---------|
| `coaching_observationanswer` | 195,276 | Answers to structured observation rubrics |
| `coaching_observationquestion` | 125,727 | Observation rubric question bank |
| `coaching_questionoption` | 496,222 | Answer options for questions |
| `coaching_historicalobservation` | 11,387 | Historical observation records |
| `coaching_teachervisit` | 7,004 | Coach-teacher visit records |
| `coaching_schoolvisit` | 324 | School visit records |
| `coaching_schoolvisit_coaches` | 449 | Coach assignments to school visits |
| `TEACH_TOOL_OBSERVATION` | 2,726 | TEACH tool observation data |
| `TEACH_TOOL_OBSERVATION_CLEANED` | 2,423 | Cleaned TEACH observations |
| `TEACH_TOOL_OBSERVATION_CYCLE_2` | 1,112 | Cycle 2 observations |
| `TEACH_TOOL_OBSERVATION_CYCLE_3` | 1,318 | Cycle 3 observations |
| `TEACH_TOOL_OBSERVATION_CYCLE_4` | 1,155 | Cycle 4 observations |
| `Teach_Tool_Indicator_Score` | 34,794 | Individual TEACH indicator scores |
| `Observations_Data_Compiled` | 12,214 | Compiled observation summary |
| `coach_observations_combined` | 4,165 | Combined coach observation data |
| `Feedback_Table_Fico_FLN_Obs` | 642 | FICO feedback for FLN observations |

#### User & School Tables

| Table | Rows | Purpose |
|-------|------|---------|
| `users_user` | 8,174 | All user accounts |
| `users_teacherprofile` | 933 | Teacher profiles |
| `users_studentprofile` | 6,733 | Student profiles |
| `users_studenthistory` | 6,733 | Student history |
| `users_principalprofile` | 52 | Principal profiles |
| `FDE_Schools` | 341 | FDE school list |
| `FDE_Schools_Middle_High` | 572 | Middle/high schools |
| `Teachers_OnBoarding_Ict` | 4,320 | ICT teacher onboarding |
| `Teachers_Age_Experience` | 2,929 | Teacher demographics |
| `FLN_Teachers_tbproddb` | 3,977 | FLN program teachers |

#### WhatsApp AI Chatbot

| Table | Rows | Purpose |
|-------|------|---------|
| `ai_chatbot_whatsappmessage` | 751,338 | Active WhatsApp conversations |
| `ai_chatbot_historicalwhatsappmessage` | 1,199,819 | Historical messages |
| `ai_chatbot_userinvites` | 2,841 | Chatbot invitations |

#### Community

| Table | Rows | Purpose |
|-------|------|---------|
| `community_analytics` | 82,220 | Community engagement metrics |
| `community_analytics_all_users` | 133,533 | All-user community analytics |
| `community_comment` | 1,298 | Comments on posts |
| `community_communitynotification` | 6,884 | Notifications |

### core — Cleaned Fact/Dimension Tables

| Table | Rows | Size | Purpose |
|-------|------|------|---------|
| **fact_events** | **62.6M** | 46.6 GB | Central event fact table (cleaned from analytics_analyticsevent) |
| dim_users | 9,985 | 0.4 MB | User dimension |
| dim_schools | 465 | 0.0 MB | School dimension |
| dim_devices | 49,120 | 2.5 MB | Device dimension |
| fact_training_completions | 0 | 0 | Not yet populated |

### odk — Field Data Collection (52 tables)

ODK forms used for in-field data collection. Key tables:

| Table | Rows | Purpose |
|-------|------|---------|
| `NIETE_Forms_TEACH_Observation_Tool` | 5,078 | TEACH classroom observations |
| `ALP_Project_-_Teachers_govt_data_collection_survey` | 4,518 | Teacher government data |
| `FLN_Observation_Test_Form_FLN_Observation_ODK_Form_v2_91` | 3,483 | FLN observation forms |
| `NIETE_-_ICT_-_IMPACT_ASER_Test_1-3_Test` | 2,010 | Baseline ASER test Grades 1-3 |
| `NIETE_-_ICT_-_IMPACT_ASER_Test_4-5_test` | 2,016 | Baseline ASER test Grades 4-5 |
| `NIETE_-_ICT_-_IMPACT_ICT-ENDLINE-ASER_1-3_Test` | 966 | Endline ASER test Grades 1-3 |
| `NIETE_-_ICT_-_IMPACT_ICT-ENDLINE-ASER_4-5_Test` | 995 | Endline ASER test Grades 4-5 |
| `NIETE_-_ICT_-_IMPACT_RWP-ENDLINE-ASER_1-3_feb` | 938 | RWP Endline ASER 1-3 |
| `NIETE_-_ICT_-_IMPACT_RWP-ENDLINE-ASER_4-5_Test` | 890 | RWP Endline ASER 4-5 |
| `NIETE_-_ICT_-_IMPACT_MELQO_-_Prep` | 950 | Baseline MELQO pre-primary |
| `Coaches_Teach_Tool_Observation_TEACH_Observation_Tool` | 568 | Coach TEACH observations |
| `Balochistan_Observation_TEACH_Observation_Tool` | 494 | Balochistan TEACH observations |
| `NIETE_Forms_school_profile` | 359 | School profile forms |
| `NIETE_-_ICT_-_IMPACT_Student_Attrition_Survey` | 283 | Student dropout tracking |
| `NIETE_School_Leadership_School_Leadership_Form` | 111 | School leadership assessment |

### bl_proddb — Balochistan Production (222 tables)

Key non-empty tables:

| Table | Rows | Purpose |
|-------|------|---------|
| `analytics_analyticsevent` | 887,459 | Balochistan app analytics events |
| `daily_timetable_progress` | 507,180 | Daily timetable completion |
| `BL_User_school_profile_all_dates` | 276,340 | User-school profile history |
| `TrainingModuleStatus` | 206,485 | Training module status |
| `teacher_training_submission` | 77,306 | Training quiz submissions |
| `bl_weekly_fln_timetable` | 73,624 | Weekly FLN timetable |
| `slo_teacherlessonplanstatus` | 46,671 | Lesson plan completion status |
| `session_time_on_lp` | 66,195 | Time on lesson plans |
| `teacher_training_teachertrainingstatus` | 16,612 | Training completion status |
| `teacher_training_assessment` | 11,333 | Training assessments |
| `BL_lp_info` | 39,426 | Lesson plan info |
| `BL_training_info` | 12,974 | Training info |
| `users_user` | 8,174 | Users |
| `users_studentprofile` | 6,733 | Students |
| `Balochistan_Student_Data` | 6,720 | Student data |

### rwp_proddb — Rawalpindi Production (260 tables)

Key non-empty tables:

| Table | Rows | Purpose |
|-------|------|---------|
| `analytics_analyticsevent` | 444,656 | Rawalpindi app analytics events |
| `Rawalpindi_Teacher_Training_Info` | 13,731 | Teacher training records |
| `slo_lessonplan` | 2,266 | Lesson plans (37.6 MB) |
| `teacher_training_question` | 5,236 | Training quiz questions |
| `teacher_training_submission` | 1,177 | Training quiz submissions |
| `coaching_observationquestion` | 2,631 | Observation rubric questions |
| `coaching_questionoption` | 10,423 | Answer options |
| `ai_chatbot_whatsappmessage` | 1,192 | WhatsApp AI chat |
| `users_user` | 196 | Users |
| `users_teacherprofile` | 143 | Teacher profiles |

### taleemabad_core — Content Database (28 tables)

| Table | Rows | Size | Purpose |
|-------|------|------|---------|
| `question_bank_examgenerator_questions` | 231,039 | 11.9 MB | Exam question bank |
| `book_library_bookchapterlessonplan` | 93,691 | 4.8 MB | Book-chapter-LP mapping |
| `exam_checker_pipeline_checkedstudentexam` | 37,539 | 247 MB | AI-checked student exams |
| `exam_checker_pipeline_exambatchrequest` | 1,754 | 221 MB | Exam batch requests |
| `question_bank_examgenerator_chapters` | 30,924 | 1.6 MB | Exam chapters |
| `book_library_bookchapter` | 15,782 | 52.1 MB | Book chapter content |
| `book_library_book` | 1,118 | 62.8 MB | Book catalog |

### Connection

```python
import os
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = r'settings/niete-bq-prod-key.json'

from google.cloud import bigquery
client = bigquery.Client(project='niete-bq-prod')

query = """
SELECT COUNT(*) as total
FROM `niete-bq-prod.core.fact_events`
WHERE DATE(timestamp) = CURRENT_DATE()
"""
results = client.query(query).result()
```

---

## CROSS-DATABASE LINKING

### Teacher ID Linking

Teacher IDs are **NOT consistent** across databases. Each system uses its own UUIDs.

| Database | Teacher ID Source | Count |
|----------|------------------|-------|
| DC | `observations.teacher_id` | 311 unique |
| Balochistan | `teachers.id` / `observations.teacher_id` | 87 unique |
| SchoolPilot | `teachers.id` | 632 |
| Rumi | `users` table | 1,900 |
| BigQuery | `users_teacherprofile` | 933 (tbproddb) |

**Potential linking fields:**
- Phone number (teachers table in SchoolPilot + Balochistan)
- CNIC (SchoolPilot + Balochistan)
- EMIS code (SchoolPilot schools ↔ BigQuery FDE_Schools)
- School name (fuzzy match across all)

### Observation Totals Across Systems

| Source | Observations | Teachers | Type |
|--------|-------------|----------|------|
| DC (Neon) | 449 | 311 | AI-processed audio (coach-initiated) |
| Balochistan (Neon) | 2,758 | 73 | AI-processed audio (teacher self-service) |
| Balochistan coach_observations | 374 | — | Coach-conducted |
| BigQuery TEACH_TOOL_OBSERVATION | 2,726 | — | TEACH tool (paper-based) |
| BigQuery odk NIETE_Forms_TEACH | 5,078 | — | ODK TEACH forms |
| BigQuery Observations_Data_Compiled | 12,214 | — | All compiled |
| BigQuery neondb_raw | 207 | — | Old DC snapshot |

---

## LOOP 2 GAP ANALYSIS (Updated)

| Stage | DC | Balochistan | BigQuery |
|-------|-----|-------------|----------|
| 1. Observation | observations (449) | observations (2,758) | TEACH_TOOL_OBSERVATION (2,726) |
| 2. Feedback Given | observations.feedback (414) | observations.feedback_text | Feedback_Table_Fico_FLN_Obs (642) |
| 3. Feedback Viewed | **MISSING** | **MISSING** | Possibly in analytics events (unverified) |
| 4. Action Taken | **MISSING** | **MISSING** | **MISSING** |
| 5. Re-observation | 54 teachers with 2+ obs | Multiple obs per teacher exist | TEACH cycles 2-4 exist |
| 6. Improvement | Compare FICO scores | Compare scores_json | Teach_Tool_Indicator_Score (34,794) |

**Stage 3 potential workaround:** BigQuery `analytics_analyticsevent` (70M rows) may contain events showing teachers accessing feedback. Needs investigation.

**Stage 4 remains the critical blocker across all systems.**

---

## VERIFICATION CHECKLIST

Before reporting findings:

### Data Quality
- [ ] Show LIMIT 5 results first
- [ ] Check NULL rates in key columns
- [ ] Verify timestamp ranges match expectations
- [ ] Confirm teacher ID linking across tables

### Logic
- [ ] Consider alternative explanations
- [ ] Distinguish correlation from causation
- [ ] Flag missing data explicitly

### Principle
- [ ] THINK vs DO: measuring teacher thinking or task completion?
- [ ] Which loop (1, 2, or 3) does this relate to?
- [ ] Does this answer "Does Loop 2 work?"

---

## SAFETY RULES

**NEVER:** INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE — all access is READ-ONLY.

**ALWAYS:**
- Use `.env` for credentials (never hardcode)
- Show sample data before aggregating
- Cross-reference across databases
- Flag what's missing alongside what's found
