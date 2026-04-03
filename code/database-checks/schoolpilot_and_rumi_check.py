"""SchoolPilot: list tables, lesson plan, training, assessment. Rumi: list tables, interactions, lesson plan, training."""
import psycopg2

SCHOOLPILOT = "postgresql://analyst_readonly_schoolpilot:readonly_schoolpilot_2026@ep-lucky-flower-af17db2g.c-2.us-west-2.aws.neon.tech:5432/neondb?sslmode=require"
RUMI = "postgresql://analyst.jlpenspfdcwxkopaidys:RumiAnalytics2026!@aws-1-ap-southeast-1.pooler.supabase.com:6543/postgres?sslmode=require"

def list_tables_and_counts(conn, db_name):
    cur = conn.cursor()
    cur.execute("""
        SELECT table_name FROM information_schema.tables
        WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
        ORDER BY table_name
    """)
    tables = [r[0] for r in cur.fetchall()]
    counts = {}
    for t in tables:
        try:
            cur.execute(f'SELECT COUNT(*) FROM "{t}"')
            counts[t] = cur.fetchone()[0]
        except Exception:
            counts[t] = "error"
    cur.close()
    return tables, counts

def search_columns(conn, pattern):
    cur = conn.cursor()
    cur.execute("""
        SELECT table_name, column_name
        FROM information_schema.columns
        WHERE table_schema = 'public'
        AND (table_name ILIKE %s OR column_name ILIKE %s)
        ORDER BY table_name, ordinal_position
    """, (f"%{pattern}%", f"%{pattern}%"))
    rows = cur.fetchall()
    cur.close()
    return rows

def run():
    # ---- SCHOOLPILOT ----
    print("=" * 70)
    print("SCHOOLPILOT DATABASE")
    print("=" * 70)
    conn_sp = psycopg2.connect(SCHOOLPILOT)
    cur = conn_sp.cursor()

    print("\n1. ALL TABLES (public schema)")
    cur.execute("""
        SELECT table_name FROM information_schema.tables
        WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
        ORDER BY table_name
    """)
    sp_tables = [r[0] for r in cur.fetchall()]
    for t in sp_tables:
        try:
            cur.execute(f'SELECT COUNT(*) FROM "{t}"')
            n = cur.fetchone()[0]
            print(f"   {t}: {n} rows")
        except Exception as e:
            print(f"   {t}: error - {e}")

    print("\n2. LESSON PLAN DATA?")
    lp = search_columns(conn_sp, "lesson")
    lp += search_columns(conn_sp, "plan")
    if lp:
        seen = set()
        for t, c in lp:
            if (t, c) not in seen:
                print(f"   {t}.{c}")
                seen.add((t, c))
    else:
        print("   No table/column names matching 'lesson' or 'plan'.")
    # Also quick content check
    for t in sp_tables:
        if "lesson" in t.lower() or "plan" in t.lower():
            cur.execute(f'SELECT * FROM "{t}" LIMIT 1')
            print(f"   Sample columns for {t}:", [d[0] for d in cur.description])

    print("\n3. TRAINING OR ASSESSMENT DATA?")
    tr = search_columns(conn_sp, "training")
    tr += search_columns(conn_sp, "assessment")
    tr += search_columns(conn_sp, "score")
    tr += search_columns(conn_sp, "exam")
    tr += search_columns(conn_sp, "test")
    if tr:
        seen = set()
        for t, c in tr:
            if (t, c) not in seen:
                print(f"   {t}.{c}")
                seen.add((t, c))
    else:
        print("   No table/column names matching training/assessment/score/exam/test.")
    cur.close()
    conn_sp.close()

    # ---- RUMI ----
    print("\n" + "=" * 70)
    print("RUMI DATABASE")
    print("=" * 70)
    conn_r = psycopg2.connect(RUMI)
    cur = conn_r.cursor()

    print("\n1. ALL TABLES (public schema)")
    cur.execute("""
        SELECT table_name FROM information_schema.tables
        WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
        ORDER BY table_name
    """)
    rumi_tables = [r[0] for r in cur.fetchall()]
    for t in rumi_tables:
        try:
            cur.execute(f'SELECT COUNT(*) FROM "{t}"')
            n = cur.fetchone()[0]
            print(f"   {t}: {n} rows")
        except Exception as e:
            print(f"   {t}: error")

    print("\n2. WHAT KIND OF INTERACTIONS ARE LOGGED?")
    # Tables that look like interaction / event logs
    interaction_like = [t for t in rumi_tables if any(x in t.lower() for x in [
        "session", "message", "conversation", "chat", "event", "log", "conversation",
        "coaching", "audio", "attendance", "broadcast", "ama_", "reading", "video", "lesson"
    ])]
    for t in interaction_like:
        try:
            cur.execute(f'SELECT COUNT(*) FROM "{t}"')
            n = cur.fetchone()[0]
            cur.execute(f"""SELECT column_name FROM information_schema.columns
                            WHERE table_schema = 'public' AND table_name = %s ORDER BY ordinal_position LIMIT 12""", (t,))
            cols = [r[0] for r in cur.fetchall()]
            print(f"   {t} ({n} rows): {cols}")
        except Exception as e:
            print(f"   {t}: {e}")

    print("\n3. LESSON PLAN OR TRAINING DATA IN RUMI?")
    lp_r = search_columns(conn_r, "lesson")
    lp_r += search_columns(conn_r, "plan")
    tr_r = search_columns(conn_r, "training")
    tr_r += search_columns(conn_r, "coaching")
    seen = set()
    for t, c in lp_r + tr_r:
        if (t, c) not in seen:
            print(f"   {t}.{c}")
            seen.add((t, c))
    # Key tables that might hold LP/training
    for t in ["lesson_plans", "lesson_plan_requests", "coaching_sessions", "teacher_progress"]:
        if t in rumi_tables:
            cur.execute(f'SELECT COUNT(*) FROM "{t}"')
            n = cur.fetchone()[0]
            cur.execute(f"""SELECT column_name FROM information_schema.columns
                            WHERE table_schema = 'public' AND table_name = %s ORDER BY ordinal_position""", (t,))
            cols = [r[0] for r in cur.fetchall()]
            print(f"   Table {t}: {n} rows, columns: {cols[:15]}{'...' if len(cols) > 15 else ''}")
    cur.close()
    conn_r.close()
    print("\nDone.")

if __name__ == "__main__":
    run()
