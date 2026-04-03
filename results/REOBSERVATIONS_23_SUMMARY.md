# The 23 re-observations (feedback_incorporated present)

**Core idea:** These are the 23 observations where the system could compare to a prior observation and produce a "feedback incorporated" sentence. Below: who, school, date, gap from prior observation, and the improvement text.

---

## Full list

| Teacher | School | Date | Gap (days) | feedback_incorporated |
|---------|--------|------|------------|------------------------|
| Benazir | IMSG (I-VIII) I-9/4 | 2026-01-28 | 7 | 2 of 3 areas improved |
| Tehreem naz | IMSG (I-V) Dhoke S | 2026-01-19 | ? | 0 of 3 areas improved |
| Ansa fareed | IMS(I-V) No.2 I-9/4 | 2026-01-15 | 0 | 2 of 3 areas improved |
| Gul Rukh | IMS (I-V), F-7/2-4 | 2026-02-02 | 10 | 2 of 3 areas improved |
| Farzana | IMSG (I-VIII) I-10 | 2026-02-02 | 14 | 0 of 2 areas improved |
| Ismat -Saeeda | IMSG (I-V) Sihala | 2026-01-26 | 0 | 0 of 3 areas improved |
| Samrah Jabeen Malik | IMSG (I-V), SUBBAN | 2026-01-19 | ? | 1 of 2 areas improved |
| MUHAMMAD INZAMAM HAFEEZ | IMSB (I-V), DOHALA | 2026-02-02 | 13 | 2 of 2 areas improved |
| MUHAMMAD SHOAIB KHAN | IMSB (I-VIII), CHA | 2026-01-15 | ? | 1 of 2 areas improved |
| MUHAMMAD SHOAIB KHAN | IMSB (I-VIII), CHA | 2026-02-02 | 18 | 3 of 3 areas improved |
| Rabia Ramzan | IMS(I-V) G-6/1-2 | 2026-01-30 | 8 | 0 of 3 areas improved |
| Alia kalsoom | IMSG (I-V) Dhoke H | 2026-01-30 | 13 | 2 of 2 areas improved |
| Mehwish Rehman | IMSG(I-V)TAMMA | 2026-01-29 | 8 | 3 of 3 areas improved |
| Nusrat | IMSG(I-V)TAMMA | 2026-01-29 | 8 | 3 of 3 areas improved |
| Nazia Nargis | IMS(I-V) PIMS G-8/2 | 2026-01-28 | 37 | 3 of 3 areas improved |
| Muhammad Waleed Ijaz | IMSB(I-X)JAGIOT | 2026-02-02 | 16 | 0 of 2 areas improved |
| Noureen lqbal | IMSG (I-V) Sheikhp | 2026-01-16 | ? | 3 of 3 areas improved |
| Noureen lqbal | IMSG (I-V) Sheikhp | 2026-01-30 | 13 | 0 of 2 areas improved |
| Tasneem Akhtar | IMSG (I-V) Sheikhp | 2026-01-30 | 13 | 0 of 2 areas improved |
| Isra'h Liaqat | IMS (I-V) G-7/3-3 | 2026-01-29 | 13 | 2 of 3 areas improved |
| HAFSA BIBI | IMSG (I-VIII) I-9/4 | 2026-01-15 | 0 | 2 of 3 areas improved |
| HAFSA BIBI | IMSG (I-VIII) I-9/4 | 2026-01-15 | 0 | 2 of 3 areas improved |
| HAFSA BIBI | IMSG (I-VIII) I-9/4 | 2026-01-15 | 0 | 1 of 3 areas improved |

Gap "?" = previous observation for that teacher not matched (e.g. different teacher_id/name spelling).

---

## Patterns

**Who:** 18 distinct teachers. One teacher (HAFSA BIBI) has 3 re-observations; two (MUHAMMAD SHOAIB KHAN, Noureen lqbal) have 2 each; the rest have 1.

**Schools:** Mix of IMSG, IMS, IMSB across I-9/4, Dhoke S, F-7/2-4, I-10, Sihala, SUBBAN, DOHALA, CHA, G-6/1-2, Dhoke H, TAMMA, PIMS G-8/2, JAGIOT, Sheikhp, G-7/3-3. No single school dominates.

**Gap between observations (days):** Min 0, max 37, average 10.1.  
Distribution: 0 days (5), 7 (1), 8 (3), 10 (1), 13 (5), 14 (1), 16 (1), 18 (1), 37 (1). Most re-observations fall in the 7–18 day window; five are same-day (multiple observations in one day).

**Improvement text:** Mix of "0 of N", "1 of N", "2 of N", "3 of N" areas improved. Full improvement on all areas (3 of 3 or 2 of 2) in 8 of 23; no improvement (0 of N) in 7 of 23.

---

## Caveat

"feedback_incorporated" here means the field is *present* (the system produced a comparison sentence). It is not a boolean "true"; the sentence can say 0, 1, 2, or 3 areas improved.
