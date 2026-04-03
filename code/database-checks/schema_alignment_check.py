"""Compare schema across SchoolPilot, Rumi, Balochistan DB. Compare Digital Coach vs Balochistan for alignment."""
import psycopg2

SCHOOLPILOT = "postgresql://analyst_readonly_schoolpilot:readonly_schoolpilot_2026@ep-lucky-flower-af17db2g.c-2.us-west-2.aws.neon.tech:5432/neondb?sslmode=require"
RUMI = "postgresql://analyst.jlpenspfdcwxkopaidys:RumiAnalytics2026!@aws-1-ap-southeast-1.pooler.supabase.com:6543/postgres?sslmode=require"
BALOCHISTAN = "postgresql://neondb_owner:npg_RQHvjt6MOXe3@ep-divine-mode-ahm03w5x.c-3.us-east-1.aws.neon.tech:5432/neondb?sslmode=require"
DIGITAL_COACH = "postgresql://analyst_readonly:NeonAnalyst2026!@ep-wandering-base-ad370124.c-2.us-east-1.aws.neon.tech:5432/neondb?sslmode=require"

def get_tables_and_columns(conn):
    cur = conn.cursor()
    cur.execute("""
        SELECT table_name, column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'public'
        ORDER BY table_name, ordinal_position
    """)
    rows = cur.fetchall()
    cur.close()
    # Group by table
    tables = {}
    for t, c, dtype in rows:
        tables.setdefault(t, []).append((c, dtype))
    return tables

def run():
    dbs = [
        ("SchoolPilot", SCHOOLPILOT),
        ("Rumi", RUMI),
        ("Balochistan DB", BALOCHISTAN),
        ("Digital Coach", DIGITAL_COACH),
    ]
    schemas = {}
    for name, conn_str in dbs:
        try:
            conn = psycopg2.connect(conn_str)
            schemas[name] = get_tables_and_columns(conn)
            conn.close()
        except Exception as e:
            schemas[name] = None
            print(f"{name}: connection failed - {e}")

    # 1. List all table names per DB
    print("=" * 70)
    print("1. TABLES PER DATABASE")
    print("=" * 70)
    for name, tbls in schemas.items():
        if tbls is None:
            continue
        print(f"\n{name}: {len(tbls)} tables")
        print("   ", sorted(tbls.keys())[:30])
        if len(tbls) > 30:
            print("   ...", sorted(tbls.keys())[30:])

    # 2. Common table names across SchoolPilot, Rumi, Balochistan
    sp_t = set(schemas.get("SchoolPilot") or [])
    rumi_t = set(schemas.get("Rumi") or [])
    bal_t = set(schemas.get("Balochistan DB") or [])
    dc_t = set(schemas.get("Digital Coach") or [])

    print("\n" + "=" * 70)
    print("2. SHARED TABLE NAMES (SchoolPilot, Rumi, Balochistan)")
    print("=" * 70)
    common_3 = sp_t & rumi_t & bal_t
    print("In all three:", common_3 or "(none)")
    print("SchoolPilot & Balochistan:", sp_t & bal_t or "(none)")
    print("Rumi & Balochistan:", rumi_t & bal_t or "(none)")
    print("SchoolPilot & Rumi:", sp_t & rumi_t or "(none)")

    # 3. Digital Coach vs Balochistan - same schema?
    print("\n" + "=" * 70)
    print("3. DIGITAL COACH vs BALOCHISTAN DB - SCHEMA ALIGNMENT")
    print("=" * 70)
    dc_tbls = schemas.get("Digital Coach") or {}
    bal_tbls = schemas.get("Balochistan DB") or {}
    common_dc_bal = dc_t & bal_t
    print("Tables in both Digital Coach and Balochistan:", sorted(common_dc_bal) or "(none)")
    if common_dc_bal:
        for t in sorted(common_dc_bal)[:15]:
            dc_cols = {c[0]: c[1] for c in dc_tbls[t]}
            bal_cols = {c[0]: c[1] for c in bal_tbls[t]}
            same = dc_cols == bal_cols
            only_dc = set(dc_cols) - set(bal_cols)
            only_bal = set(bal_cols) - set(dc_cols)
            print(f"   {t}: columns match={same}, only in DC={len(only_dc)}, only in Bal={len(only_bal)}")
            if only_dc or only_bal:
                if only_dc:
                    print(f"      Only in DC: {list(only_dc)[:8]}")
                if only_bal:
                    print(f"      Only in Bal: {list(only_bal)[:8]}")
    # Key table: observations
    for t in ["observations", "users", "schools", "teachers"]:
        in_dc = t in dc_tbls
        in_bal = t in bal_tbls
        print(f"   Table '{t}': Digital Coach={in_dc}, Balochistan={in_bal}")
        if in_dc and in_bal:
            dc_cols = [c[0] for c in dc_tbls[t]]
            bal_cols = [c[0] for c in bal_tbls[t]]
            if dc_cols == bal_cols:
                print(f"      -> Same columns.")
            else:
                print(f"      -> DC columns: {dc_cols[:15]}...")
                print(f"      -> Bal columns: {bal_cols[:15]}...")

    # 4. Clarification: Digital Coach purpose
    print("\n" + "=" * 70)
    print("4. DIGITAL COACH vs BALOCHISTAN - CLARIFICATION")
    print("=" * 70)
    print("From DATABASE_AND_MCP_REFERENCE.md: Digital Coach (Neon) is labeled")
    print("'Classroom observation app data (FICO framework) - Islamabad'.")
    print("Balochistan DB (Neon Replit) is a separate database for Balochistan.")
    print("So: Digital Coach in this project = Islamabad deployment.")
    print("    Balochistan DB = separate Neon DB (Replit). Same product (DC) in")
    print("    Balochistan would mean same schema; different instance.")

if __name__ == "__main__":
    run()
