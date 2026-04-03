"""THINK vs DO: talk time, questions, AI vs human - using SQL where possible."""
import psycopg2

CONN_STR = "postgresql://analyst_readonly:NeonAnalyst2026!@ep-wandering-base-ad370124.c-2.us-east-1.aws.neon.tech:5432/neondb?sslmode=require"

def run():
    conn = psycopg2.connect(CONN_STR)
    cur = conn.cursor()

    # 1. Teacher vs student talk time (metrics inside ai_results)
    print("=" * 60)
    print("1. TEACHER TALK TIME vs STUDENT TALK TIME (THINK vs DO)")
    print("=" * 60)
    cur.execute("""
        SELECT
            COUNT(*) FILTER (WHERE (ai_results->'metrics'->>'teacher_talk_percentage') IS NOT NULL) AS n,
            ROUND(AVG((ai_results->'metrics'->>'teacher_talk_percentage')::numeric), 1) AS avg_teacher_pct,
            ROUND(AVG((ai_results->'metrics'->>'student_talk_percentage')::numeric), 1) AS avg_student_pct
        FROM observations
        WHERE status = 'completed' AND ai_results IS NOT NULL
    """)
    row = cur.fetchone()
    n, avg_t, avg_s = row
    print(f"Observations with talk-time data: {n}")
    if n and avg_t is not None:
        print(f"Average teacher talk %: {avg_t}")
        print(f"Average student talk %: {avg_s}")
        if avg_s and float(avg_s) > 0:
            print(f"Ratio (teacher/student): {float(avg_t)/float(avg_s):.2f}")
        cur.execute("""
            SELECT COUNT(*) FROM observations
            WHERE status = 'completed' AND ai_results IS NOT NULL
            AND (ai_results->'metrics'->>'student_talk_percentage')::numeric >= 30
        """)
        above30 = cur.fetchone()[0]
        print(f"Observations with student talk >= 30%: {above30} ({100*above30/n:.0f}%)")
    else:
        print("No talk-time metrics in ai_results.metrics.")

    # 2. Open-ended vs closed questions
    print("\n" + "=" * 60)
    print("2. OPEN-ENDED vs CLOSED QUESTIONS (THINK vs DO)")
    print("=" * 60)
    cur.execute("""
        SELECT
            COUNT(*) FILTER (WHERE (ai_results->'metrics'->>'open_ended_questions') IS NOT NULL) AS n,
            ROUND(SUM((ai_results->'metrics'->>'open_ended_questions')::numeric), 0) AS total_open,
            ROUND(SUM((ai_results->'metrics'->>'closed_ended_questions')::numeric), 0) AS total_closed,
            ROUND(AVG((ai_results->'metrics'->>'open_ended_questions')::numeric), 1) AS avg_open,
            ROUND(AVG((ai_results->'metrics'->>'closed_ended_questions')::numeric), 1) AS avg_closed
        FROM observations
        WHERE status = 'completed' AND ai_results IS NOT NULL
    """)
    row = cur.fetchone()
    n, to, tc, ao, ac = row
    print(f"Observations with question data: {n}")
    if n and (to or tc):
        print(f"Average open-ended per observation: {ao}")
        print(f"Average closed per observation: {ac}")
        print(f"Total open-ended: {int(to) if to else 0}, Total closed: {int(tc) if tc else 0}")
        tot = (float(to) if to else 0) + (float(tc) if tc else 0)
        if tot > 0:
            print(f"Share of questions that are open-ended: {100*(float(to) if to else 0)/tot:.1f}%")
        cur.execute("""
            SELECT COUNT(*) FROM observations
            WHERE status = 'completed' AND ai_results IS NOT NULL
            AND (ai_results->'metrics'->>'open_ended_questions')::numeric > (ai_results->'metrics'->>'closed_ended_questions')::numeric
        """)
        more_open = cur.fetchone()[0]
        print(f"Observations with more open than closed: {more_open} ({100*more_open/n:.0f}%)")
    else:
        print("No question-type metrics found.")

    # 3. AI vs human ratings - count observations with both, then agreement per indicator (sample in SQL)
    print("\n" + "=" * 60)
    print("3. AI RATINGS vs HUMAN RATINGS COMPARISON")
    print("=" * 60)
    cur.execute("""
        SELECT COUNT(*) FROM observations
        WHERE status = 'completed' AND ai_results IS NOT NULL AND human_results IS NOT NULL
    """)
    n_both = cur.fetchone()[0]
    print(f"Observations with both AI and human ratings: {n_both}")

    # Agreement: compare section scores. In PostgreSQL we can expand and compare.
    # Simpler: for each observation, count matching keys. Use jsonb_each or compare known keys.
    # Get one sample to list keys
    cur.execute("""
        SELECT ai_results->'section_b'->'scores', human_results->'section_b'->'scores'
        FROM observations
        WHERE status = 'completed' AND ai_results IS NOT NULL AND human_results IS NOT NULL
        LIMIT 1
    """)
    sample = cur.fetchone()
    if sample and sample[0] and sample[1]:
        # Keys are B1, B2, ... C1, ... D1, ...
        pass
    # Count exact agreement on section_b scores (as a proxy - full comparison needs pl/pgsql or app code)
    cur.execute("""
        WITH obs AS (
            SELECT id,
                   ai_results->'section_b'->'scores' AS ai_b,
                   human_results->'section_b'->'scores' AS hu_b
            FROM observations
            WHERE status = 'completed' AND ai_results IS NOT NULL AND human_results IS NOT NULL
        )
        SELECT COUNT(*),
               COUNT(*) FILTER (WHERE ai_b = hu_b) AS exact_match_b
        FROM obs
        WHERE ai_b IS NOT NULL AND hu_b IS NOT NULL
    """)
    row = cur.fetchone()
    if row and row[0]:
        n_comp, exact_b = row
        print(f"Section B only: observations with comparable scores: {n_comp}")
        print(f"Section B exact match (AI = human): {exact_b} ({100*exact_b/n_comp:.1f}%)")

    cur.close()
    conn.close()
    print("\nDone.")

if __name__ == "__main__":
    run()
