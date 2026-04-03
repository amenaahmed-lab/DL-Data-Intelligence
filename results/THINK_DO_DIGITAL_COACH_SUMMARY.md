# THINK vs DO in Digital Coach – Summary

**Source:** Digital Coach database (observations, ai_results.metrics, ai_results/human_results section scores).  
**Period:** All completed observations in DB.

---

## 1. Teacher talk time vs student talk time

**Mechanism:** THINK = more student voice; DO = teacher-dominated. We use teacher_talk_percentage and student_talk_percentage from ai_results.metrics.

| Metric | Value |
|--------|--------|
| Observations with talk-time data | 304 |
| Average teacher talk % | 88.7 |
| Average student talk % | 8.4 |
| Ratio (teacher/student) | 10.56 |
| Observations with student talk ≥ 30% | 1 (0%) |

**Implication:** Talk time is heavily teacher-dominated. One observation in 304 reaches 30% student talk. On this signal, the pattern leans DO: little room for student thinking in talk.

---

## 2. Open-ended vs closed questions

**Mechanism:** THINK = more open-ended; DO = mostly closed. We use open_ended_questions and closed_ended_questions from ai_results.metrics.

| Metric | Value |
|--------|--------|
| Observations with question data | 304 |
| Average open-ended per observation | 5.6 |
| Average closed per observation | 13.5 |
| Total open-ended | 1,704 |
| Total closed | 4,111 |
| Share of questions that are open-ended | 29.3% |
| Observations with more open than closed | 40 (13%) |

**Implication:** Closed questions dominate. About 29% of questions are open-ended; 13% of observations have more open than closed. Mixed signal: some open-ended use, but closed still the default.

---

## 3. AI ratings vs human ratings

**Mechanism:** Agreement between AI and human scores on the same indicators (sections B, C, D). Same observation, two raters.

| Metric | Value |
|--------|--------|
| Observations with both AI and human ratings | 274 |
| Section B only: exact match (AI = human) | 96 (35.0%) |
| Full B+C+D: average agreement per observation | 76.1% |
| Full B+C+D: observations with 100% agreement | 67 (24%) |
| Indicator-level agreement (all indicators) | 6,257 / 8,220 (76.1%) |

**Implication:** AI and human agree on about three-quarters of indicator scores. Section B alone agrees exactly in 35% of observations. So AI is not a perfect substitute for human judgment; use for trend and signal, not as sole arbiter.

---

## What to do with this

- **Talk time:** Treat current pattern as DO-leaning on this dimension. If the goal is THINK (student voice), set a target (e.g. % of observations with student talk ≥ 20% or 30%) and track it.
- **Questions:** 29% open-ended is a baseline. Define a THINK target (e.g. share of open-ended or “more open than closed” per observation) and monitor.
- **AI vs human:** Use 76% agreement as the calibration reference. For high-stakes decisions, keep human review; for volume and trends, AI ratings are usable but not interchangeable.

**Queries:** Run via `think_do_sql.py` (talk time + questions + Section B agreement) and `think_do_ai_human_full.py` (full B+C+D agreement). Database: Digital Coach, read-only.
