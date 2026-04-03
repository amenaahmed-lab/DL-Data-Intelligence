"""Explore Digital Coach for THINK vs DO: talk time, question types, AI vs human ratings."""
import psycopg2
import json

CONN_STR = "postgresql://analyst_readonly:NeonAnalyst2026!@ep-wandering-base-ad370124.c-2.us-east-1.aws.neon.tech:5432/neondb?sslmode=require"

def run():
    conn = psycopg2.connect(CONN_STR)
    cur = conn.cursor()

    # 1. Sample ai_results, human_results, metrics, evidence, indicator_details structure
    print("=" * 60)
    print("Sample structure: ai_results, human_results, metrics, indicator_details")
    print("=" * 60)
    cur.execute("""
        SELECT ai_results, human_results, metrics, indicator_details
        FROM observations
        WHERE status = 'completed' AND ai_results IS NOT NULL
        LIMIT 2
    """)
    for i, row in enumerate(cur.fetchall()):
        ar, hr, m, ind = row
        print(f"\n--- Row {i+1} ---")
        if ar:
            print("ai_results keys:", list(ar.keys()) if isinstance(ar, dict) else type(ar))
            for k, v in list(ar.items())[:15]:
                print(f"  {k}: {type(v).__name__} = {str(v)[:80]}")
        if m:
            print("metrics keys:", list(m.keys()) if isinstance(m, dict) else type(m))
        if ind:
            print("indicator_details type:", type(ind), "sample:", str(ind)[:200])

    # 2. Search for talk time / question type keys in ai_results
    print("\n" + "=" * 60)
    print("All distinct keys in ai_results (from first 50 rows)")
    print("=" * 60)
    cur.execute("""
        SELECT ai_results FROM observations
        WHERE status = 'completed' AND ai_results IS NOT NULL LIMIT 50
    """)
    all_keys = set()
    for (ar,) in cur.fetchall():
        if isinstance(ar, dict):
            all_keys.update(ar.keys())
            for v in ar.values():
                if isinstance(v, dict):
                    all_keys.update(v.keys())
                elif isinstance(v, list) and v and isinstance(v[0], dict):
                    for item in v[:3]:
                        all_keys.update(item.keys())
    print(sorted(all_keys))

    cur.close()
    conn.close()

if __name__ == "__main__":
    run()
