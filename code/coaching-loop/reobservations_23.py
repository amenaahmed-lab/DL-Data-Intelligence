"""23 re-observations: who, when, feedback_incorporated text, and gap from prior observation."""
import psycopg2
from datetime import datetime

CONN_STR = "postgresql://analyst_readonly:NeonAnalyst2026!@ep-wandering-base-ad370124.c-2.us-east-1.aws.neon.tech:5432/neondb?sslmode=require"

def run():
    conn = psycopg2.connect(CONN_STR)
    cur = conn.cursor()

    # All observations with feedback_incorporated (the 23), with teacher and date
    cur.execute("""
        SELECT
            id,
            teacher_id,
            teacher_name,
            school_name,
            school_emis,
            region,
            created_at,
            feedback_loop_json->>'feedback_incorporated' AS feedback_incorporated,
            feedback_loop_json->>'is_first_observation' AS is_first
        FROM observations
        WHERE feedback_loop_json IS NOT NULL
          AND feedback_loop_json->>'feedback_incorporated' IS NOT NULL
          AND (feedback_loop_json->>'feedback_incorporated') != ''
        ORDER BY teacher_id, created_at
    """)
    rows = cur.fetchall()
    cols = ["id", "teacher_id", "teacher_name", "school_name", "school_emis", "region",
            "created_at", "feedback_incorporated", "is_first"]
    reobs = [dict(zip(cols, r)) for r in rows]

    # For each teacher, get all their observation dates to compute gap
    cur.execute("""
        SELECT teacher_id, teacher_name, created_at
        FROM observations
        WHERE status = 'completed'
          AND teacher_id IS NOT NULL
          AND (teacher_id) != ''
        ORDER BY teacher_id, created_at
    """)
    by_teacher = {}
    for tid, tname, created in cur.fetchall():
        by_teacher.setdefault((tid or "", tname or ""), []).append(created)

    # Build output: for each re-obs, find previous observation and gap
    print("Re-observations with feedback_incorporated (23)\n")
    print(f"{'Teacher':<25} {'School':<20} {'Date':<12} {'Gap (days)':<10} feedback_incorporated")
    print("-" * 100)

    for r in reobs:
        tid, tname = r["teacher_id"] or "", r["teacher_name"] or ""
        key = (tid, tname)
        dates = sorted(by_teacher.get(key, []))
        created = r["created_at"]
        idx = dates.index(created) if created in dates else None
        if idx is not None and idx > 0:
            prev = dates[idx - 1]
            gap = (created - prev).days
        else:
            prev = None
            gap = None
        school = (r["school_name"] or "")[:18]
        date_str = created.strftime("%Y-%m-%d") if created else ""
        fi = (r["feedback_incorporated"] or "")[:55]
        gap_str = str(gap) if gap is not None else "?"
        print(f"{tname[:24]:<25} {school:<20} {date_str:<12} {gap_str:<10} {fi}")

    # Patterns: teacher counts, gap distribution
    print("\n" + "=" * 60)
    print("Patterns")
    print("=" * 60)

    teacher_counts = {}
    gaps = []
    for r in reobs:
        tname = r["teacher_name"] or "?"
        teacher_counts[tname] = teacher_counts.get(tname, 0) + 1
        tid, tname_key = r["teacher_id"] or "", r["teacher_name"] or ""
        dates = sorted(by_teacher.get((tid, tname_key), []))
        created = r["created_at"]
        idx = dates.index(created) if created in dates else None
        if idx is not None and idx > 0:
            gap = (created - dates[idx - 1]).days
            gaps.append(gap)

    print("\nTeachers with re-observations (name -> count):")
    for t, c in sorted(teacher_counts.items(), key=lambda x: -x[1]):
        print(f"  {t}: {c}")

    if gaps:
        print(f"\nGap between observations (days): min={min(gaps)}, max={max(gaps)}, avg={sum(gaps)/len(gaps):.1f}")
        from collections import Counter
        gap_dist = Counter(gaps)
        print("  Distribution:", dict(sorted(gap_dist.items())))

    cur.close()
    conn.close()

if __name__ == "__main__":
    run()
