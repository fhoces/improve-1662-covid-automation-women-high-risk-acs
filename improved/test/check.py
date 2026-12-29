"""Compare the outputs of code/run_all.py with the printed targets; writes out/checks.txt.

Usage: python3 -I test/check.py <out folder> [variant]
Match rule (log/frozen.txt): within 4 percent in levels and the same direction; when the diagnostic D1 (unmatched occupations kept
with a zero indicator) also falls in the band, the cell must round to the printed three decimals too.
Table 1 counts: within 4 percent each. Exit code 1 when a main check or more than a third of the Table 1 checks fail.
"""
import os, sys
import pandas as pd

here = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1]
variant = sys.argv[2] if len(sys.argv) > 2 else "frozen"
tg = pd.read_csv(os.path.join(here, "targets.tsv"), sep="\t")
t1 = pd.read_csv(os.path.join(here, "table1_counts.tsv"), sep="\t")
res = pd.read_csv(os.path.join(out, f"results_{variant}.csv")).set_index("name").value
cnt = pd.read_csv(os.path.join(out, f"counts_{variant}.csv")).set_index("occ").weighted_count
d1_path = os.path.join(out, "results_D1_unmatched_zero.csv")
d1 = pd.read_csv(d1_path).set_index("name").value if os.path.exists(d1_path) else None

lines, main_fail = [], 0
for _, r in tg.iterrows():
    v, x = res[r["name"]], r.target
    ok = abs(v - x) <= 0.04 * x
    if r.kind == "side_below":
        ok = ok and v < x
    note = ""
    if r.kind == "main":
        if d1 is None:
            note = " (D1 not run: rounding condition not checked)"
        elif abs(d1[r["name"]] - x) <= 0.04 * x:
            ok = ok and round(v, 3) == round(x, 3)
            note = f" (D1 {d1[r['name']]:.4f} in band: must round to {x:.3f})"
        main_fail += not ok
    lines.append(f"{'PASSED' if ok else 'FAILED'}\t{r.kind}\t{r['name']}\tours {v:.4f}\tprinted {x}\t{r.place}{note}")

t1_fail = 0
for _, r in t1.iterrows():
    v = float(cnt.get(r.occ, float("nan")))
    ok = abs(v - r.printed_count) <= 0.04 * r.printed_count
    t1_fail += not ok
    lines.append(f"{'PASSED' if ok else 'FAILED'}\ttable1\t{r.title_in_table1}\tours {v:,.0f}\tprinted {r.printed_count:,}\tTable 1 (printed page 17)")

lines.append(f"SUMMARY variant={variant}: main failed {main_fail} of 2; Table 1 counts failed {t1_fail} of {len(t1)}")
name = "checks.txt" if variant == "frozen" else f"checks_{variant}.txt"
open(os.path.join(out, name), "w").write("\n".join(lines) + "\n")
print(lines[-1])
sys.exit(1 if (main_fail or t1_fail > len(t1) / 3) else 0)
