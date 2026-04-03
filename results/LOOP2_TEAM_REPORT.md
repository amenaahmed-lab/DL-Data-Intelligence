# Loop 2 (Observation → Action → Re-observation): Report to the Team

**Takeaway:** We can see observations and feedback being generated, and we can see improvement when the same teacher is observed again. We cannot see whether teachers viewed feedback or took action in between. Reporting that clearly avoids overclaiming and points to where we need better signals.

---

## What we're reporting on

Loop 2 is: observation happens → feedback is given → teacher (we hope) views it and acts → same teacher is observed again → we see if they improved. The loop "closes" when that second observation shows change. Our target is 25% closure. This report summarises what the Digital Coach database actually supports: what we can measure today and what we cannot.

---

## What we have (what we can see)

We have **306 observations** in the system. For each we know:

- Who was observed (teacher, school) and when.
- The scores (AI and often human) on teaching indicators.
- The feedback text that was **generated** for the teacher.

So we see the start of the loop clearly: observation done, feedback written. About **301 of 306** observations have feedback text; the system is producing feedback at scale.

---

## What we don't have (what we cannot see)

Two stages in the middle of the loop are invisible in the data:

- **Feedback viewed:** We do not know if or when a teacher opened or read the feedback. There is no "view" or "delivery" event.
- **Action taken:** We do not know if the teacher tried to change their practice. There is no record of intent or action between observations.

We only infer that something may have happened when we see the **same teacher** observed again and the system compares "last time" vs "this time." So we can talk about "improvement" only when a re-observation exists; we cannot attribute that improvement to viewing feedback or taking action, because we don't have those signals.

---

## What the repeated observations show

Out of 306 observations, **23** are cases where the teacher had been observed before. For those 23, the system produces a comparison sentence (e.g. "2 of 3 areas from your last observation showed improvement"). That gives us a narrow but real window into "re-observation with a comparison."

**Who:** 18 distinct teachers. One teacher appears 3 times in this set, two appear twice, the rest once. Schools are spread across IMSG, IMS, IMSB; no single school dominates.

**Time between observations:** Where we could compute it, the gap is usually 7–18 days (average about 10). Five cases have a 0-day gap (multiple observations the same day). One case has a 37-day gap. A few show "?" because we couldn't match the prior observation (e.g. name or ID mismatch).

**Improvement in those 23:** The comparison text varies. In 8 of 23, the teacher improved on all areas highlighted last time (e.g. "3 of 3" or "2 of 2"). In 8 of 23, improvement was partial (e.g. "1 of 2" or "2 of 3"). In 7 of 23, the text says no areas improved (e.g. "0 of 3"). So among the small set where we have a re-observation, improvement is mixed; we are not overclaiming that "re-observation" means "improvement."

---

## How to read this when reporting to others

- **Do say:** We have 306 observations; feedback is generated for almost all. We have 23 re-observations where we can compare to a prior observation; in those, improvement is mixed (8 full, 8 partial, 7 none). We cannot yet measure whether teachers viewed feedback or took action.
- **Don't say:** That we know teachers "acted on feedback" or "closed the loop" in a causal way. We see re-observation and comparison text; we do not see the middle steps.
- **Loop 2 closure rate:** If we define it as "re-observations with at least one area improved," that's 16 of 23 among re-observations, but only 23 of 306 overall observations are re-observations. So the denominator (all observations vs all teachers with at least one observation) matters. Be explicit about how you define the rate and the denominator when sharing with stakeholders.

---

## What to do with this

1. **Reporting:** Use the structure above (what we see / what we don't / what the 23 show) so the team and stakeholders get a clear picture without overclaiming.
2. **Product / instrumentation:** If the goal is to track Loop 2 properly, consider adding a "feedback viewed" (and optionally "action taken") signal so the middle of the loop is visible.
3. **Target (25% closure):** Decide how to define closure (e.g. % of teachers with at least one re-observation where at least one area improved) and on what denominator (teachers observed once, or all observations). Then track that definition consistently.
4. **Re-observation cadence:** The 7–18 day band in the 23 cases is a useful reference for how soon re-observations are happening where we do have them; that can inform scheduling or coaching cadence discussions.
