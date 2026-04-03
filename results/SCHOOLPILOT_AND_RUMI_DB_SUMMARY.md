# SchoolPilot and Rumi: Database summary

**Source:** Read-only queries on SchoolPilot (Neon) and Rumi (Supabase).  
**Purpose:** List tables, lesson plan data, training/assessment data; Rumi interactions and LP/training.

---

## SchoolPilot database

### 1. All tables (public schema)

| Table | Rows | Table | Rows |
|-------|------|-------|------|
| assessment_subjects | 47 | assessments | 2 |
| attendance | 12,174 | audit_log | 2,177 |
| bill_uploads | 0 | books | 0 |
| clusters | 34 | districts | 14 |
| feed_categories | 3 | feed_posts | 1 |
| form_fields | 551 | form_responses | 2,486 |
| forms | 56 | organizations | 18 |
| pefsis_credentials | 264 | pefsis_school_syncs | 875 |
| pefsis_students | 19,097 | pefsis_sync_logs | 284 |
| physical_enrollment_logs | 0 | questions | 0 |
| requisition_events | 250 | requisition_forms | 47 |
| requisition_items | 87 | roles | 16 |
| scheduled_messages | 0 | school_profile_audits | 8 |
| school_profiles | 71 | schools | 232 |
| sessions | 284 | student_scores | 7,277 |
| task_comments | 10 | task_completions | 2,409 |
| tasks | 42 | teacher_quiz_attempts | 279 |
| teacher_training_progress | 174 | teachers | 631 |
| tehsils | 20 | test_questions | 0 |
| tests | 0 | training_courses | 18 |
| training_levels | 2 | training_modules | 85 |
| training_questions | 742 | users | 515 |
| utility_bills | 103 | webhook_events | 16,866 |
| whatsapp_reminder_settings | 2 | whatsapp_sessions | 0 |

### 2. Lesson plan data?

**No dedicated lesson plan tables.** The only column name matching "lesson" or "plan" is **questions.explanation** (and the questions table has 0 rows). SchoolPilot does not store lesson plans in this schema.

### 3. Training or assessment data?

**Yes.**

- **Training:**  
  - **training_levels** (2), **training_courses** (18), **training_modules** (85), **training_questions** (742)  
  - **teacher_training_progress** (174): teacher_id, module_id, status, video_watched_at, video_watch_percentage, quiz_attempts, quiz_score, quiz_passed_at, last_accessed_at  
  - **teacher_quiz_attempts** (279): quiz attempts and scores  

- **Assessment (student):**  
  - **assessments** (2), **assessment_subjects** (47)  
  - **student_scores** (7,277): assessment_id, student_id, subject_id, marks_obtained, percentage, grade, is_passed, entered_by, entered_at  

- **Tests (structure only):** **tests**, **test_questions** exist but have 0 rows.

---

## Rumi database

### 1. All tables (public schema)

High-volume or product-core tables:

| Table | Rows | Table | Rows |
|-------|------|-------|------|
| conversations | 40,089 | chat_sessions | 4,954 |
| chat_starts | 1,858 | users | 1,859 |
| audio_sessions | 5,182 | lesson_plans | 1,797 |
| lesson_plan_requests | 1,211 | coaching_sessions | 134 |
| coaching_quality_metrics | 99 | reading_assessments | 196 |
| ama_conversations | 81 | ama_messages | 484 |
| ama_query_audit | 214 | video_requests | 45 |
| video_tasks | 348 | student_videos | 975 |
| feature_suggestions | 871 | website_visits | 910 |
| cta_clicks | 612 | broadcast_messages | 241 |
| dashboard_audit_log | 442 | user_feature_first_use | 286 |
| image_analysis_requests | 360 | lcpm_benchmarks | 21 |
| wcpm_percentiles | 90 | release_notes | 57 |
| student_lists | 51 | students | 139 |
| attendance_sessions | 4 | attendance_records | 19 |
| byof_sessions | 5 | byof_messages | 8 |
| portal_organizations | 1 | invitations | 9 |
| ab_tests | 3 | ab_test_variants | 7 |
| feature_permissions | 95 | dashboard_users | 36 |
| schema_versions | 9 | migration_test | 1 |
| qa_test_runs | 41 | qa_bug_patterns | 6 |
| exam_check_sessions | 1 | teacher_progress | 0 |
| (others) | 0 | | |

### 2. What kind of interactions are logged?

| Type | Table(s) | What’s logged |
|------|----------|----------------|
| **Chat / WhatsApp** | chat_sessions, chat_starts, conversations | Sessions, message count, turn_count, session_type; conversation messages (role, content, message_type, session_id, input/output format, language, current_state). |
| **Coaching (lesson audio)** | coaching_sessions, coaching_quality_metrics | Teacher uploads lesson audio; transcript, analysis_data, report, voice debrief; lesson_plan_url/text; quality metrics (timing, user_satisfaction_rating, user_feedback). |
| **Audio (generic)** | audio_sessions | User audio, transcript, analysis_report, voice_summary_url, pdf_report_url, status. |
| **Lesson plan requests** | lesson_plan_requests | User requests for LP (topic, full_message, language, content_type, status, gamma_url, pdf_url). |
| **AMA (data Q&A)** | ama_conversations, ama_messages, ama_query_audit | Conversations with analyst; messages (role, content, sql_query, query_result, chart_type); audit of generated SQL and execution. |
| **Broadcast** | broadcast_logs, broadcast_messages | Admin broadcasts; per-user message status (sent, delivered, read, replied). |
| **Attendance** | attendance_sessions, attendance_records | Voice-based attendance sessions; per-student status, confidence, detected_response. |
| **Reading assessments** | reading_assessments | Student reading (passage, audio, transcript, wcpm, accuracy, comprehension, etc.). |
| **Video** | video_requests, video_tasks | User requests for video generation; task status and result URLs. |
| **Clicks / visits** | cta_clicks, website_visits | CTA clicks (session_id, button_location, whatsapp_link); website visits (session_id, referrer, landing_page). |
| **Feature use** | user_feature_first_use, feature_suggestions | First use of features; feature suggestions. |
| **Dashboard** | dashboard_audit_log | Admin actions, details, resource_type, resource_id. |

### 3. Lesson plan or training data in Rumi?

**Lesson plan: yes.**

- **lesson_plans** (1,797 rows): id, user_id, topic, grade, subject, type, gamma_url, content, created_at, pdf_url. User-generated or requested LPs.
- **lesson_plan_requests** (1,211 rows): user_id, phone_number, topic, full_message, language, content_type, status, gamma_generation_id, gamma_url, pdf_url, created_at, processing_started_at, completed_at, error_message. Request lifecycle.
- **coaching_sessions**: lesson_plan_url, lesson_plan_text, lesson_plan_format, has_lesson_plan, lesson_plan_r2_key, lesson_plan_excerpt, lesson_plan_structured, lesson_plan_word_count, lesson_plan_extraction_status. LP linked to coaching session when teacher submits lesson audio.

**Training: no dedicated training catalog.**  
- **teacher_progress** (0 rows): dimension, score, evidence, session_id — intended for teacher progress but empty.  
- No training_modules / training_courses / training_questions style tables in Rumi. Training content and progress live in SchoolPilot, not Rumi.

---

## Summary

| | SchoolPilot | Rumi |
|---|-------------|------|
| **Lesson plans** | No LP tables (only questions.explanation, 0 rows) | Yes: lesson_plans (1,797), lesson_plan_requests (1,211); coaching_sessions link to LP. |
| **Training** | Yes: training_levels, training_courses, training_modules, training_questions, teacher_training_progress, teacher_quiz_attempts | No: teacher_progress is empty; no training catalog. |
| **Assessment** | Yes: assessments, assessment_subjects, student_scores | Reading assessments only (reading_assessments); exam_* tables exist but mostly empty. |

**Script:** `schoolpilot_and_rumi_check.py` (read-only).
