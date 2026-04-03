"""Full AI vs human agreement across all section indicators."""
import psycopg2

CONN_STR = "postgresql://analyst_readonly:NeonAnalyst2026!@ep-wandering-base-ad370124.c-2.us-east-1.aws.neon.tech:5432/neondb?sslmode=require"

def get_scores(blob, sections=("section_b", "section_c", "section_d")):
    out = {}
    for sec in sections:
        s = blob.get(sec) if isinstance(blob, dict) else None
        if isinstance(s, dict) and "scores" in s:
            out.update(s["scores"])
    return out

conn = psycopg2.connect(CONN_STR)
cur = conn.cursor()
cur.execute("""
    SELECT ai_results, human_results FROM observations
    WHERE status = 'completed' AND ai_results IS NOT NULL AND human_results IS NOT NULL
""")
rows = cur.fetchall()
agreements = []
exact_obs = 0
total_pairs = 0
matches = 0
for ar, hr in rows:
    ai_s = get_scores(ar)
    hu_s = get_scores(hr)
    common = [k for k in ai_s if k in hu_s]
    if not common:
        continue
    n_match = sum(1 for k in common if ai_s[k] == hu_s[k])
    agreements.append(n_match / len(common))
    if n_match == len(common):
        exact_obs += 1
    total_pairs += len(common)
    matches += n_match

n = len(agreements)
print("Full indicator-level (B+C+D) AI vs human:")
print(f"Observations: {n}")
print(f"Avg agreement per observation: {100*sum(agreements)/n:.1f}%")
print(f"Observations with 100% agreement: {exact_obs} ({100*exact_obs/n:.0f}%)")
print(f"Indicator-level total: {matches}/{total_pairs} ({100*matches/total_pairs:.1f}%)")
cur.close()
conn.close()
