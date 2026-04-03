"""Check feedback_incorporated and progress_comparison for Loop 2 closure."""
import psycopg2
import json

CONN_STR = "postgresql://analyst_readonly:NeonAnalyst2026!@ep-wandering-base-ad370124.c-2.us-east-1.aws.neon.tech:5432/neondb?sslmode=require"

def run():
    conn = psycopg2.connect(CONN_STR)
    cur = conn.cursor()

    # feedback_incorporated: how many non-null, sample values
    cur.execute("""
        SELECT feedback_loop_json->>'feedback_incorporated' AS fi
        FROM observations
        WHERE feedback_loop_json IS NOT NULL
    """)
    rows = cur.fetchall()
    null_count = sum(1 for (r,) in rows if r is None or (isinstance(r, str) and r.strip() == ''))
    non_null = [r for (r,) in rows if r and str(r).strip()]
    print("feedback_incorporated (in feedback_loop_json):")
    print(f"  Non-null / has value: {len(non_null)} of {len(rows)}")
    if non_null:
        from collections import Counter
        print(f"  Sample values: {Counter(non_null).most_common(10)}")

    # progress_comparison: how many non-null
    cur.execute("""
        SELECT feedback_loop_json->'progress_comparison'
        FROM observations
        WHERE feedback_loop_json IS NOT NULL
    """)
    pc_rows = cur.fetchall()
    pc_non_null = sum(1 for (r,) in pc_rows if r is not None)
    print(f"\nprogress_comparison (in feedback_loop_json) non-null: {pc_non_null} of {len(pc_rows)}")

    # is_first_observation: distribution
    cur.execute("""
        SELECT feedback_loop_json->>'is_first_observation', COUNT(*)
        FROM observations
        WHERE feedback_loop_json IS NOT NULL
        GROUP BY feedback_loop_json->>'is_first_observation'
    """)
    print("\nis_first_observation:")
    for val, cnt in cur.fetchall():
        print(f"  {val}: {cnt}")

    cur.close()
    conn.close()

if __name__ == "__main__":
    run()
