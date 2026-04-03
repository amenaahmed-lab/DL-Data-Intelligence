"""THINK vs DO in Digital Coach: talk time, open vs closed questions, AI vs human ratings."""
import psycopg2
from collections import defaultdict

CONN_STR = "postgresql://analyst_readonly:NeonAnalyst2026!@ep-wandering-base-ad370124.c-2.us-east-1.aws.neon.tech:5432/neondb?sslmode=require"

def get_metrics(ar):
    """Get metrics from ai_results (may be top-level or nested)."""
    if not ar:
        return None
    if isinstance(ar.get("metrics"), dict):
        return ar["metrics"]
    return ar

def get_section_scores(blob, sections=("section_b", "section_c", "section_d")):
    """Flatten section scores to {B1: 'YES', ...}."""
    out = {}
    for sec in sections:
        s = blob.get(sec) if isinstance(blob, dict) else None
        if isinstance(s, dict) and "scores" in s:
            out.update(s["scores"])
    return out

def run():
    conn = psycopg2.connect(CONN_STR)
    cur = conn.cursor()

    cur.execute("""
        SELECT id, ai_results, human_results
        FROM observations
        WHERE status = 'completed' AND ai_results IS NOT NULL
    """)
    rows = cur.fetchall()

    # 1. Teacher talk vs student talk
    teacher_pct = []
    student_pct = []
    for _, ar, _ in rows:
        m = get_metrics(ar)
        if not m:
            continue
        tp = m.get("teacher_talk_percentage")
        sp = m.get("student_talk_percentage")
        if tp is not None and sp is not None:
            try:
                teacher_pct.append(float(tp))
                student_pct.append(float(sp))
            except (TypeError, ValueError):
                pass

    print("=" * 60)
    print("1. TEACHER TALK TIME vs STUDENT TALK TIME (THINK vs DO)")
    print("=" * 60)
    n = len(teacher_pct)
    if n:
        avg_teacher = sum(teacher_pct) / n
        avg_student = sum(student_pct) / n
        print(f"Observations with talk-time data: {n}")
        print(f"Average teacher talk %: {avg_teacher:.1f}")
        print(f"Average student talk %: {avg_student:.1f}")
        print(f"Ratio (teacher/student): {avg_teacher / avg_student:.2f}" if avg_student else "N/A")
        # THINK = more student talk; DO = teacher-dominated
        above_30_student = sum(1 for s in student_pct if s >= 30)
        print(f"Observations with student talk >= 30%: {above_30_student} ({100*above_30_student/n:.0f}%)")
    else:
        print("No talk-time metrics found in ai_results.metrics.")

    # 2. Open-ended vs closed questions
    open_q = []
    closed_q = []
    total_q = []
    for _, ar, _ in rows:
        m = get_metrics(ar)
        if not m:
            continue
        oq = m.get("open_ended_questions")
        cq = m.get("closed_ended_questions")
        tq = m.get("total_questions")
        if oq is not None and cq is not None:
            try:
                open_q.append(int(oq))
                closed_q.append(int(cq))
            except (TypeError, ValueError):
                pass
        if tq is not None:
            try:
                total_q.append(int(tq))
            except (TypeError, ValueError):
                pass

    print("\n" + "=" * 60)
    print("2. OPEN-ENDED vs CLOSED QUESTIONS (THINK vs DO)")
    print("=" * 60)
    nq = len(open_q)
    if nq:
        avg_open = sum(open_q) / nq
        avg_closed = sum(closed_q) / nq
        total_open = sum(open_q)
        total_closed = sum(closed_q)
        print(f"Observations with question data: {nq}")
        print(f"Average open-ended per observation: {avg_open:.1f}")
        print(f"Average closed per observation: {avg_closed:.1f}")
        print(f"Total open-ended: {total_open}, Total closed: {total_closed}")
        if total_open + total_closed > 0:
            pct_open = 100 * total_open / (total_open + total_closed)
            print(f"Share of questions that are open-ended: {pct_open:.1f}%")
        # THINK = more open-ended; DO = mostly closed
        more_open_than_closed = sum(1 for i in range(nq) if open_q[i] > closed_q[i])
        print(f"Observations with more open than closed: {more_open_than_closed} ({100*more_open_than_closed/nq:.0f}%)")
    else:
        print("No question-type metrics found.")

    # 3. AI vs human ratings
    pairs = []
    for _, ar, hr in rows:
        if not ar or not hr:
            continue
        ai_scores = get_section_scores(ar)
        human_scores = get_section_scores(hr)
        if not ai_scores or not human_scores:
            continue
        # Compare on common keys
        common = [k for k in ai_scores if k in human_scores]
        if not common:
            continue
        pairs.append((ai_scores, human_scores, common))

    print("\n" + "=" * 60)
    print("3. AI RATINGS vs HUMAN RATINGS COMPARISON")
    print("=" * 60)
    if not pairs:
        print("No observations with both AI and human results.")
    else:
        agreements = []
        exact_match_obs = 0
        for ai_s, hu_s, common in pairs:
            match_count = sum(1 for k in common if ai_s[k] == hu_s[k])
            total = len(common)
            agreements.append(match_count / total if total else 0)
            if match_count == total:
                exact_match_obs += 1
        n_pairs = len(pairs)
        avg_agreement = sum(agreements) / n_pairs * 100
        print(f"Observations with both AI and human ratings: {n_pairs}")
        print(f"Average agreement (per observation, per indicator): {avg_agreement:.1f}%")
        print(f"Observations with 100% agreement: {exact_match_obs} ({100*exact_match_obs/n_pairs:.0f}%)")
        # By score value: do AI and human say YES/NO/PARTIAL similarly?
        all_ai = []
        all_hu = []
        for ai_s, hu_s, common in pairs:
            for k in common:
                all_ai.append(ai_s[k])
                all_hu.append(hu_s[k])
        match_total = sum(1 for a, h in zip(all_ai, all_hu) if a == h)
        total_indicators = len(all_ai)
        print(f"Indicator-level agreement (all indicators): {match_total}/{total_indicators} ({100*match_total/total_indicators:.1f}%)")

    cur.close()
    conn.close()
    print("\nDone.")

if __name__ == "__main__":
    run()
