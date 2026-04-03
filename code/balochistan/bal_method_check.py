import psycopg2
BAL = "postgresql://neondb_owner:npg_RQHvjt6MOXe3@ep-divine-mode-ahm03w5x.c-3.us-east-1.aws.neon.tech:5432/neondb?sslmode=require"
conn = psycopg2.connect(BAL)
cur = conn.cursor()
cur.execute("SELECT method, status, COUNT(*) FROM observations GROUP BY method, status ORDER BY method, status")
print("Balochistan observations by method and status:")
for r in cur.fetchall():
    print(r)
cur.execute("SELECT COUNT(*) FROM observations WHERE method = 'uploaded' AND status = 'completed'")
print("\nCompleted with method=uploaded:", cur.fetchone()[0])
cur.execute("SELECT COUNT(*) FROM coach_observations")
print("coach_observations total:", cur.fetchone()[0])
cur.execute("SELECT coach_id, teacher_id, school_name, created_at FROM coach_observations ORDER BY created_at DESC LIMIT 3")
print("Sample coach_observations:", cur.fetchall())
conn.close()
