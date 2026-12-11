"""Unit tests on made-up toy files (MADE UP, FOR EXECUTION ONLY). No random draws: every expected value is exact
or computed by hand, so a correct program cannot fail by chance. Writes test/RESULT.txt with passed or failed only."""
import json, math, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "code"))
import analysis, read_fig6
from scipy import stats
import statsmodels.stats.weightstats as ws

NOTE = "MADE UP, FOR EXECUTION ONLY"
checks = []


def ok(name, cond):
    checks.append((name, bool(cond)))


def write_toy(folder, values):
    for i, (cond, v) in enumerate(values, 1):
        with open(os.path.join(folder, f"p{i}.json"), "w") as f:
            json.dump({"_note": NOTE, "pid": i, "condition": cond, "main_task_minutes": v,
                       "warmup_task_minutes": 0, "main_task_observations": [], "summary": {}}, f)


with tempfile.TemporaryDirectory() as d:
    # Toy 1: AI {1,2,3}, control {4,5,6}: planted gap of exactly 3.
    write_toy(d, [("AI", 1), ("AI", 2), ("AI", 3), ("No-AI", 4), ("No-AI", 5), ("No-AI", 6)])
    r = analysis.compare(analysis.load_transcripts(d, "main_task_minutes"))
    ok("arm sizes", r["n_treated"] == 3 and r["n_control"] == 3)
    ok("means", abs(r["mean_treated"] - 2) < 1e-12 and abs(r["mean_control"] - 5) < 1e-12)
    ok("difference", abs(r["diff_control_minus_treated"] - 3) < 1e-12)
    ok("pooled d (sp = 1)", abs(r["cohen_d_pooled"] - 3) < 1e-12)
    t = 3 / math.sqrt(2 / 3)
    ok("pooled t p, closed form t and df 4", abs(r["p_ttest_pooled"] - 2 * stats.t.sf(t, 4)) < 1e-12)
    ok("pooled t p, second implementation", abs(r["p_ttest_pooled"] - ws.ttest_ind([1, 2, 3], [4, 5, 6])[1]) < 1e-12)
    ok("OLS effect = diff / sd(all)", abs(r["effect_sd_ols"] - 3 / math.sqrt(3.5)) < 1e-12)
    half = stats.t.ppf(0.975, 4) * r["effect_sd_ols_se"]
    ok("OLS CI t-based and symmetric", abs(r["effect_sd_ols_ci_high"] - r["effect_sd_ols"] - half) < 1e-9
       and abs(r["effect_sd_ols"] - r["effect_sd_ols_ci_low"] - half) < 1e-9)
    ok("Welch equals pooled when sds and sizes are equal", abs(r["diag_p_welch"] - r["p_ttest_pooled"]) < 1e-12)

with tempfile.TemporaryDirectory() as d:
    # Toy 2: no effect: both arms {2,4}.
    write_toy(d, [("AI", 2), ("AI", 4), ("No-AI", 2), ("No-AI", 4)])
    r = analysis.compare(analysis.load_transcripts(d, "main_task_minutes"))
    ok("no effect: difference 0", abs(r["diff_control_minus_treated"]) < 1e-12)
    ok("no effect: p = 1", abs(r["p_ttest_pooled"] - 1) < 1e-12)
    ok("no effect: OLS effect 0", abs(r["effect_sd_ols"]) < 1e-12)

with tempfile.TemporaryDirectory() as d:
    # Toy 3: the quiz switch reads a CSV whose first line is the made-up note.
    q = os.path.join(d, "quiz.csv")
    with open(q, "w") as f:
        f.write(NOTE + "\npid,condition,score\n1,AI,10\n2,AI,12\n3,No-AI,14\n4,No-AI,16\n")
    r = analysis.compare(analysis.load_quiz(q))
    ok("quiz switch: difference 4", abs(r["diff_control_minus_treated"] - 4) < 1e-12)

# Figure reader: calibration on hand pairs, and sign repair of ticks below zero.
a, b, resid, n = read_fig6.calibrate([(0.0, 100.0), (1.0, 80.0), (2.0, 60.0)], [60.0, 80.0, 100.0])
ok("calibration exact on a line", abs(a - 5.0) < 1e-12 and abs(b + 0.05) < 1e-12 and resid < 1e-12)


class FakePage:  # minimal stand-in for a PyMuPDF page: only get_text("dict") is used
    def get_text(self, kind):
        spans = [("1.0", 10), ("0.0", 30), ("1.0", 50)]
        return {"blocks": [{"lines": [{"spans": [{"text": t, "bbox": (0, y - 2, 9, y + 2)}]} for t, y in spans]}]}


class R:
    x0, y0, x1, y1 = 10, 0, 100, 60


labs = read_fig6.tick_labels(FakePage(), R())
ok("tick below zero negated", [v for v, _ in labs] == [1.0, 0.0, -1.0])

failed = [n for n, c in checks if not c]
with open(os.path.join(HERE, "RESULT.txt"), "w") as f:
    f.write("MADE UP, FOR EXECUTION ONLY: results of the unit tests on toy files\n")
    for name, c in checks:
        f.write(f"{'passed' if c else 'failed'}\t{name}\n")
    f.write(f"overall\t{'passed' if not failed else 'failed'}\n")
print("overall", "passed" if not failed else "failed", failed)
