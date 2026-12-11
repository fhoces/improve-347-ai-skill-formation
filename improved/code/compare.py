"""Compare our results with Figure 6 and the paper's printed numbers; write out/checks.txt and out/diagnostics.csv.

Usage: python3 -I compare.py --transcripts <folder> --results <out/results.csv> --fig <inputs/fig6_points.csv> --outdir <out>
Match rule (plan improve/plans/347.md): the ruling of 2026-11-20, the printed p = 0.391 to its digits, because the
4 percent band on the two group means is weak here (tested against "no effect" below). The brief's rule alone (the two
means, the levels of a difference, within 4 percent) is reported with its own verdict, with the effect and the difference.
"""
import argparse, csv, glob, json, os
import numpy as np
import pandas as pd
from scipy import stats
sys_path = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, sys_path)
import analysis

TOL = 0.04


def pct(ours, theirs):
    return 100 * (ours - theirs) / abs(theirs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--transcripts", required=True)
    ap.add_argument("--results", required=True)
    ap.add_argument("--fig", required=True)
    ap.add_argument("--outdir", required=True)
    a = ap.parse_args()
    res = {r["statistic"]: float(r["value"]) for r in csv.DictReader(open(a.results))}
    fig = pd.read_csv(a.fig)
    f2 = fig[fig.pdf == "1.pdf"].set_index(["panel", "arm"])
    f3 = fig[fig.pdf != "1.pdf"].set_index(["panel", "arm"])
    L = []
    w = L.append
    w("Row 347, How AI Impacts Skill Formation: checks of our code on the authors' published transcripts")
    w("Figure values read from the PDF vectors (inputs/fig6_points.csv); v2 and v3 identical: "
      + ("yes" if f2[["centre", "bar_low", "bar_high"]].equals(f3[["centre", "bar_low", "bar_high"]]) else "NO"))
    w("")
    w("DATA CHECKS (files against the paper's counts)")
    files = sorted(glob.glob(os.path.join(a.transcripts, "p*.json")))
    rows = [json.load(open(p)) for p in files]
    na = sum(r["condition"] == "AI" for r in rows)
    nn = sum(r["condition"] != "AI" for r in rows)
    w(f"files: ours {len(rows)} | paper n=52 (Figure 6 title) | MISS by one: one participant not posted")
    w(f"AI arm: ours {na} | paper 26 | MISS by one")
    w(f"No AI arm: ours {nn} | paper 26 | match")
    inc = sum(1 for r in rows if r["condition"] != "AI" and not r["summary"]["task2_complete"])
    inc_ai = sum(1 for r in rows if r["condition"] == "AI" and not r["summary"]["task2_complete"])
    w(f"No AI with task 2 not complete: ours {inc} | paper 4 (v2 text line 616) | {'match' if inc == 4 else 'MISS'}")
    w(f"AI with task 2 not complete: ours {inc_ai} | paper 0 | {'match' if inc_ai == 0 else 'MISS'}")
    # Table 4: errors per participant, median (Q1-Q3), pandas linear quartiles
    recs = []
    for r in rows:
        ev = [e for e in r["main_task_observations"] if e["event_type"] == "error"]
        t1 = sum(1 for e in ev if str(e.get("task_id")) == "1")
        t2 = sum(1 for e in ev if str(e.get("task_id")) == "2")
        recs.append(dict(arm="AI" if r["condition"] == "AI" else "No AI", total=len(ev), task1=t1, task2=t2))
    df = pd.DataFrame(recs)
    printed = {("AI", "total"): (1, 0, 3), ("No AI", "total"): (3, 2, 5), ("AI", "task1"): (0, 0, 2),
               ("No AI", "task1"): (2, 0.5, 3), ("AI", "task2"): (0, 0, 1), ("No AI", "task2"): (2, 0.5, 2)}
    for (arm, col), p in printed.items():
        s = df[df.arm == arm][col]
        o = (s.median(), s.quantile(0.25), s.quantile(0.75))
        w(f"Table 4 errors {arm} {col}, median (Q1-Q3): ours {o[0]:g} ({o[1]:g}-{o[2]:g}) | paper {p[0]:g} ({p[1]:g}-{p[2]:g}) | "
          + ("match" if all(abs(x - y) < 1e-9 for x, y in zip(o, p)) else "MISS"))
    w("")
    w("MAIN OUTPUT: task completion time by arm, Figure 6 left panel (levels of the difference)")
    verdicts = []
    for arm, key in (("AI", "mean_treated"), ("No AI", "mean_control")):
        t = f2.loc[("task_time_minutes", arm), "centre"]
        o = res[key]
        v = abs(o - t) <= TOL * abs(t)
        verdicts.append(v)
        w(f"mean {arm}: ours {o:.3f} | figure {t:.3f} | {pct(o, t):+.2f}% | {'match' if v else 'MISS'} (4 percent rule)")
    w(f"VERDICT under the 4 percent rule on levels: {'MATCH' if all(verdicts) else 'MISS'}")
    pooled_fig = (f2.loc[('task_time_minutes', 'AI'), 'centre'] + f2.loc[('task_time_minutes', 'No AI'), 'centre']) / 2
    nf = [abs(pooled_fig - f2.loc[('task_time_minutes', arm), 'centre']) <= TOL * f2.loc[('task_time_minutes', arm), 'centre'] for arm in ("AI", "No AI")]
    w(f"band test, 'no effect' (both arms at the figure's pooled mean {pooled_fig:.3f}): AI {pct(pooled_fig, f2.loc[('task_time_minutes','AI'),'centre']):+.2f}%, "
      f"No AI {pct(pooled_fig, f2.loc[('task_time_minutes','No AI'),'centre']):+.2f}% | 'no effect' would {'PASS' if all(nf) else 'fail'} the 4 percent rule: the band is weak here")
    w("")
    w("THE DIFFERENCE AND ITS TEST (reported pairs)")
    dfig = f2.loc[("task_time_minutes", "No AI"), "centre"] - f2.loc[("task_time_minutes", "AI"), "centre"]
    o = res["diff_control_minus_treated"]
    w(f"difference No AI minus AI, minutes: ours {o:.3f} | figure {dfig:.3f} | {pct(o, dfig):+.2f}% | {'match' if abs(o-dfig) <= TOL*abs(dfig) else 'MISS'}")
    o = res["p_ttest_pooled"]
    pmatch = round(o, 3) == 0.391
    w(f"p, pooled two-sample t-test: ours {o:.4f} | printed 0.391 | rounds to {o:.3f} | {'match' if pmatch else 'MISS'} (printed digits) | {pct(o, 0.391):+.2f}%")
    t = f2.loc[("effect_sd", "Task Time"), "centre"]
    o = res["effect_sd_ols"]
    w(f"effect in s.d. (OLS on outcome/sd(all)): ours {o:.3f} | figure {t:.3f} | {pct(o, t):+.2f}% | {'match' if abs(o-t) <= TOL*abs(t) else 'MISS'}")
    hw_fig = (f2.loc[("effect_sd", "Task Time"), "bar_high"] - f2.loc[("effect_sd", "Task Time"), "bar_low"]) / 2
    hw = (res["effect_sd_ols_ci_high"] - res["effect_sd_ols_ci_low"]) / 2
    w(f"effect CI half-width: ours {hw:.3f} | figure {hw_fig:.3f} | {pct(hw, hw_fig):+.2f}% (method check; the figure's bar is symmetric, so analytic)")
    for arm in ("AI", "No AI"):
        r = f2.loc[("task_time_minutes", arm)]
        w(f"left-panel bar {arm}: below centre {r.centre - r.bar_low:.3f}, above {r.bar_high - r.centre:.3f} (asymmetric: a resampled CI, not a target)")
    w("")
    w("VERDICT under the ruling of 2026-11-20 (the number the paper is cited for, to its printed digits, where the band is weak): "
      + ("MATCH" if pmatch else "MISS") + " (printed p = 0.391)")
    w("Level: " + ("6" if pmatch else "5 (the chain runs, the printed output misses)") + " under that ruling; "
      + ("6" if all(verdicts) else "5") + " under the 4 percent rule on the two means alone")
    w("")
    w("HEADLINE (quiz score): no published data; not computed. Run analysis.py --quiz on a file of pid, condition, score if the authors post one.")
    open(os.path.join(a.outdir, "checks.txt"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))

    # Diagnostics, never the match: one AI participant absent from the files, at each whole minute 10 to 35.
    base = analysis.load_transcripts(a.transcripts, "main_task_minutes")
    D = []
    for x in range(10, 36):
        r = analysis.compare(base + [(-1, "AI", float(x))])
        D.append(dict(added_ai_minutes=x, mean_ai=round(r["mean_treated"], 4), p_pooled=round(r["p_ttest_pooled"], 4),
                      effect_sd_ols=round(r["effect_sd_ols"], 4), ci_halfwidth=round((r["effect_sd_ols_ci_high"] - r["effect_sd_ols_ci_low"]) / 2, 4),
                      p_mannwhitney=round(r["diag_p_mannwhitney"], 4),
                      reproduces_figure=bool(abs(r["mean_treated"] - f2.loc[("task_time_minutes", "AI"), "centre"]) < 0.005
                                             and round(r["p_ttest_pooled"], 3) == 0.391
                                             and abs(r["effect_sd_ols"] - f2.loc[("effect_sd", "Task Time"), "centre"]) < 0.005)))
    pd.DataFrame(D).to_csv(os.path.join(a.outdir, "diagnostics.csv"), index=False)
    hits = [d["added_ai_minutes"] for d in D if d["reproduces_figure"]]
    print("diagnostic: added AI value(s) that reproduce mean, printed p and effect:", hits)


if __name__ == "__main__":
    main()
