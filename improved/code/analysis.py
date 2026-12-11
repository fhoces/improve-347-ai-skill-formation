"""Two-arm comparison of Figure 6 (Shen and Tamkin, "How AI Impacts Skill Formation"), written from the paper.

Usage:
  python3 -I analysis.py --transcripts <folder of pN.json> --out <csv>            (task time, the scored output)
  python3 -I analysis.py --quiz <csv with pid,condition,score> --out <csv>        (headline, if the authors post scores)
Switches:
  --outcome  field of each transcript to compare (default main_task_minutes)
  --treated  label of the AI arm (default "AI"); every other label is the control arm
Output: one row per statistic (name, value). Main statistics: n, mean and s.d. per arm, difference in means
(control minus AI), pooled two-sample t-test p (two-sided, the pre-registered test), effect in s.d. as the
OLS slope of outcome/sd(all) on the control indicator with a t-based 95% CI (choice C3), pooled Cohen's d.
Diagnostics: Welch t-test p, Mann-Whitney U p (two-sided, asymptotic with continuity correction).
"""
import argparse, csv, glob, json, os, math
import numpy as np
from scipy import stats
import statsmodels.api as sm


def load_transcripts(folder, outcome):
    rows = []
    for f in sorted(glob.glob(os.path.join(folder, "p*.json"))):
        with open(f) as fh:
            d = json.load(fh)
        rows.append((d["pid"], d["condition"], float(d[outcome])))
    return rows


def load_quiz(path):
    with open(path) as fh:
        lines = [l for l in fh if not l.startswith("MADE UP")]
    return [(int(r["pid"]), r["condition"], float(r["score"])) for r in csv.DictReader(lines)]


def compare(rows, treated="AI"):
    a = np.array([v for _, c, v in rows if c == treated])
    n = np.array([v for _, c, v in rows if c != treated])
    if len(a) < 2 or len(n) < 2:
        raise SystemExit("each arm needs at least two participants")
    na, nn = len(a), len(n)
    sp = math.sqrt(((na - 1) * a.var(ddof=1) + (nn - 1) * n.var(ddof=1)) / (na + nn - 2))
    y = np.r_[a, n]
    ctrl = np.r_[np.zeros(na), np.ones(nn)]
    z = y / y.std(ddof=1)
    fit = sm.OLS(z, sm.add_constant(ctrl)).fit()
    ci = fit.conf_int(alpha=0.05)[1]
    out = {
        "n_treated": na, "n_control": nn,
        "mean_treated": a.mean(), "mean_control": n.mean(),
        "sd_treated": a.std(ddof=1), "sd_control": n.std(ddof=1),
        "diff_control_minus_treated": n.mean() - a.mean(),
        "p_ttest_pooled": stats.ttest_ind(a, n, equal_var=True).pvalue,
        "effect_sd_ols": fit.params[1], "effect_sd_ols_se": fit.bse[1],
        "effect_sd_ols_ci_low": ci[0], "effect_sd_ols_ci_high": ci[1],
        "cohen_d_pooled": (n.mean() - a.mean()) / sp,
        "diag_p_welch": stats.ttest_ind(a, n, equal_var=False).pvalue,
        "diag_p_mannwhitney": stats.mannwhitneyu(a, n, alternative="two-sided").pvalue,
    }
    return out


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--transcripts")
    g.add_argument("--quiz")
    ap.add_argument("--outcome", default="main_task_minutes")
    ap.add_argument("--treated", default="AI")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    rows = load_transcripts(args.transcripts, args.outcome) if args.transcripts else load_quiz(args.quiz)
    res = compare(rows, args.treated)
    with open(args.out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["statistic", "value"])
        for k, v in res.items():
            w.writerow([k, f"{v:.6f}" if isinstance(v, float) else v])
    return res


if __name__ == "__main__":
    for k, v in main().items():
        print(k, v)
