"""What's happening in Islamabad DC vs Balochistan DC: observations, who's involved, audios, events. Layman-friendly."""
import psycopg2

DC = "postgresql://analyst_readonly:NeonAnalyst2026!@ep-wandering-base-ad370124.c-2.us-east-1.aws.neon.tech:5432/neondb?sslmode=require"
BAL = "postgresql://neondb_owner:npg_RQHvjt6MOXe3@ep-divine-mode-ahm03w5x.c-3.us-east-1.aws.neon.tech:5432/neondb?sslmode=require"

def run():
    conn_dc = psycopg2.connect(DC)
    conn_bal = psycopg2.connect(BAL)
    cur_dc = conn_dc.cursor()
    cur_bal = conn_bal.cursor()

    # ----- ISLAMABAD DC -----
    print("=" * 70)
    print("ISLAMABAD DIGITAL COACH (Coach-led)")
    print("=" * 70)
    cur_dc.execute("SELECT COUNT(*) FROM observations")
    dc_total = cur_dc.fetchone()[0]
    cur_dc.execute("SELECT status, COUNT(*) FROM observations GROUP BY status ORDER BY COUNT(*) DESC")
    dc_status = cur_dc.fetchall()
    print("\nTotal observations:", dc_total)
    print("By status:", dc_status)
    # Who is involved: user_id (likely coach/observer), teacher_id, teacher_name, school_name
    cur_dc.execute("""
        SELECT user_id, teacher_id, teacher_name, school_name, region, status, created_at,
               CASE WHEN audio_url IS NOT NULL AND audio_url != '' THEN 'yes' ELSE 'no' END AS has_audio,
               CASE WHEN feedback IS NOT NULL AND feedback != '' THEN 'yes' ELSE 'no' END AS has_feedback
        FROM observations
        WHERE status = 'completed'
        ORDER BY created_at DESC
        LIMIT 5
    """)
    cols = [d[0] for d in cur_dc.description]
    rows = cur_dc.fetchall()
    print("\nSample completed observations (last 5):")
    for r in rows:
        print(dict(zip(cols, r)))
    # Do we have user_id vs teacher_id distinct? (coach vs teacher)
    cur_dc.execute("SELECT COUNT(DISTINCT user_id), COUNT(DISTINCT teacher_id) FROM observations WHERE status = 'completed'")
    print("\nDistinct user_id (likely observers/coaches) vs distinct teacher_id:", cur_dc.fetchone())
    cur_dc.execute("SELECT COUNT(*) FROM observations WHERE status = 'completed' AND audio_url IS NOT NULL AND audio_url != ''")
    print("Completed with audio URL:", cur_dc.fetchone()[0])
    cur_dc.execute("SELECT COUNT(*) FROM observations WHERE status = 'completed' AND transcription IS NOT NULL AND LENGTH(transcription) > 10")
    print("Completed with transcription text:", cur_dc.fetchone()[0])

    # ----- BALOCHISTAN -----
    print("\n" + "=" * 70)
    print("BALOCHISTAN DIGITAL COACH (Teacher-led / self-observe)")
    print("=" * 70)
    cur_bal.execute("SELECT COUNT(*) FROM observations")
    bal_total = cur_bal.fetchone()[0]
    cur_bal.execute("SELECT status, COUNT(*) FROM observations GROUP BY status ORDER BY COUNT(*) DESC")
    bal_status = cur_bal.fetchall()
    print("\nTotal observations:", bal_total)
    print("By status:", bal_status)
    # Who: teacher_id (likely the one who recorded), method (might say self-observe?)
    cur_bal.execute("""
        SELECT teacher_id, grade, subject, status, created_at, method,
               CASE WHEN audio_url IS NOT NULL AND audio_url != '' THEN 'yes' ELSE 'no' END AS has_audio,
               CASE WHEN feedback_text IS NOT NULL AND feedback_text != '' THEN 'yes' ELSE 'no' END AS has_feedback
        FROM observations
        ORDER BY created_at DESC
        LIMIT 5
    """)
    cols_bal = [d[0] for d in cur_bal.description]
    rows_bal = cur_bal.fetchall()
    print("\nSample observations (last 5):")
    for r in rows_bal:
        print(dict(zip(cols_bal, r)))
    cur_bal.execute("SELECT method, COUNT(*) FROM observations GROUP BY method ORDER BY COUNT(*) DESC")
    print("\nBy 'method' (how observation was done):", cur_bal.fetchall())
    cur_bal.execute("SELECT COUNT(DISTINCT teacher_id) FROM observations")
    print("Distinct teachers:", cur_bal.fetchone()[0])
    cur_bal.execute("SELECT COUNT(*) FROM observations WHERE audio_url IS NOT NULL AND audio_url != ''")
    print("With audio URL:", cur_bal.fetchone()[0])
    # Balochistan: coach_observations table?
    cur_bal.execute("""
        SELECT table_name FROM information_schema.tables
        WHERE table_schema = 'public' AND table_name LIKE '%observe%' OR table_name LIKE '%coach%'
        ORDER BY table_name
    """)
    print("Tables with observe/coach:", [r[0] for r in cur_bal.fetchall()])
    cur_bal.execute("SELECT COUNT(*) FROM coach_observations")
    print("coach_observations row count:", cur_bal.fetchone()[0])
    cur_bal.execute("SELECT column_name FROM information_schema.columns WHERE table_schema = 'public' AND table_name = 'coach_observations' ORDER BY ordinal_position")
    print("coach_observations columns:", [r[0] for r in cur_bal.fetchall()])

    conn_dc.close()
    conn_bal.close()
    print("\nDone.")

if __name__ == "__main__":
    run()
