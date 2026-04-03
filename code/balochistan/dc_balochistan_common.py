"""What is common between Islamabad Digital Coach and Balochistan DB (Digital Coach)."""
import psycopg2

DC = "postgresql://analyst_readonly:NeonAnalyst2026!@ep-wandering-base-ad370124.c-2.us-east-1.aws.neon.tech:5432/neondb?sslmode=require"
BAL = "postgresql://neondb_owner:npg_RQHvjt6MOXe3@ep-divine-mode-ahm03w5x.c-3.us-east-1.aws.neon.tech:5432/neondb?sslmode=require"

def get_columns(conn, table):
    cur = conn.cursor()
    cur.execute("""
        SELECT column_name, data_type, is_nullable
        FROM information_schema.columns
        WHERE table_schema = 'public' AND table_name = %s
        ORDER BY ordinal_position
    """, (table,))
    rows = cur.fetchall()
    cur.close()
    return [(r[0], r[1], r[2]) for r in rows]

def run():
    conn_dc = psycopg2.connect(DC)
    conn_bal = psycopg2.connect(BAL)
    cur_dc = conn_dc.cursor()
    cur_bal = conn_bal.cursor()

    # Tables in both
    cur_dc.execute("""
        SELECT table_name FROM information_schema.tables
        WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
        ORDER BY table_name
    """)
    dc_tables = set(r[0] for r in cur_dc.fetchall())
    cur_bal.execute("""
        SELECT table_name FROM information_schema.tables
        WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
        ORDER BY table_name
    """)
    bal_tables = set(r[0] for r in cur_bal.fetchall())
    common_tables = sorted(dc_tables & bal_tables)
    print("Tables in both Islamabad DC and Balochistan DB:", common_tables)

    # Per-table: same name+type, DC-only, Bal-only, semantic pairs
    for table in common_tables:
        dc_cols = {c[0]: (c[1], c[2]) for c in get_columns(conn_dc, table)}
        bal_cols = {c[0]: (c[1], c[2]) for c in get_columns(conn_bal, table)}
        dc_names = set(dc_cols.keys())
        bal_names = set(bal_cols.keys())
        same_name = dc_names & bal_names
        same_name_and_type = [c for c in same_name if dc_cols[c][0] == bal_cols[c][0]]
        only_dc = dc_names - bal_names
        only_bal = bal_names - dc_names

        print("\n" + "=" * 70)
        print("TABLE:", table)
        print("=" * 70)
        print("Columns with SAME name AND type (truly common):", len(same_name_and_type))
        for c in same_name_and_type:
            print("   ", c, dc_cols[c][0])
        print("Columns with same name but different type:", sorted(same_name - set(same_name_and_type)))
        for c in sorted(same_name):
            if dc_cols[c][0] != bal_cols[c][0]:
                print("   ", c, "-> DC:", dc_cols[c][0], "| Bal:", bal_cols[c][0])
        print("Only in Islamabad DC:", len(only_dc))
        for c in sorted(only_dc)[:20]:
            print("   ", c, dc_cols[c][0])
        if len(only_dc) > 20:
            print("   ...", len(only_dc) - 20, "more")
        print("Only in Balochistan:", len(only_bal))
        for c in sorted(only_bal)[:20]:
            print("   ", c, bal_cols[c][0])
        if len(only_bal) > 20:
            print("   ...", len(only_bal) - 20, "more")

    # Semantic mapping for observations (suggested equivalents)
    print("\n" + "=" * 70)
    print("OBSERVATIONS – suggested semantic mapping (DC <-> Balochistan)")
    print("=" * 70)
    dc_cols = {c[0]: c[1] for c in get_columns(conn_dc, "observations")}
    bal_cols = {c[0]: c[1] for c in get_columns(conn_bal, "observations")}
    # Pairs that likely mean the same thing
    pairs = [
        ("id", "id"),
        ("lesson_plan_id", "lesson_plan_id"),
        ("audio_url", "audio_url"),
        ("task_id", "task_id"),
        ("status", "status"),
        ("created_at", "created_at"),
        ("feedback", "feedback_text"),
        ("metrics", "metrics_json"),
        ("evidence", "evidence_json"),
        ("ai_results", "scores_json"),  # both hold scores/analysis
    ]
    print("DC column              -> Balochistan column")
    for dc_c, bal_c in pairs:
        in_dc = dc_c in dc_cols
        in_bal = bal_c in bal_cols
        print(f"  {dc_c:<22} -> {bal_c:<20}  (DC={in_dc}, Bal={in_bal})")

    conn_dc.close()
    conn_bal.close()
    print("\nDone.")

if __name__ == "__main__":
    run()
