"""Read Figure 6 (main study, page 10) of Shen and Tamkin from the PDF's vector drawings.

Usage: python3 -I read_fig6.py <pdf> [<pdf> ...] --out <csv>
Writes one row per (pdf, panel, arm): marker centre and error-bar ends, in data units.
Each panel is calibrated on its own tick labels and grid lines (least squares, value = a + b*y).
Left panel: task time in minutes. Right panel: treatment effect in s.d.
The text layer drops the minus sign of the right panel's lower ticks: labels below the "0.0" tick are negated.
"""
import sys, csv, argparse
import fitz

PAGE = 9  # 0-based index of PDF page 10
GREY = (0.8, 0.8, 0.8)


def near(c, ref, tol=0.01):
    return c is not None and all(abs(a - b) < tol for a, b in zip(c, ref))


def panels(page):
    """White background rectangles of the plot areas, left to right."""
    out = []
    for d in page.get_drawings():
        r = d["rect"]
        if d.get("fill") == (1.0, 1.0, 1.0) and r.width > 80 and r.height > 100 and 140 < r.y0 < 170:
            out.append(r)
    return sorted(out, key=lambda r: r.x0)


def tick_labels(page, panel):
    """Numeric text spans just left of the panel, within its height: (value as text, centre y)."""
    labs = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                t = s["text"].strip()
                x0, y0, x1, y1 = s["bbox"]
                try:
                    v = float(t)
                except ValueError:
                    continue
                if panel.x0 - 20 < x1 <= panel.x0 + 1 and panel.y0 - 5 < (y0 + y1) / 2 < panel.y1 + 5:
                    labs.append((v, (y0 + y1) / 2))
    labs.sort(key=lambda p: p[1])  # top to bottom
    # Axis values rise upward. Labels below the 0.0 tick lost their minus sign.
    zero = [i for i, (v, _) in enumerate(labs) if v == 0.0]
    if zero:
        labs = [(-v if i > zero[0] else v, y) for i, (v, y) in enumerate(labs)]
    return labs


def grid_lines(page, panel):
    ys = []
    for d in page.get_drawings():
        r = d["rect"]
        if near(d.get("color"), GREY) and r.height < 0.01 and abs(r.x0 - panel.x0) < 0.5 and abs(r.x1 - panel.x1) < 0.5:
            ys.append(r.y0)
    for d in page.get_drawings():  # the right panel's zero line is drawn in colour
        r = d["rect"]
        if d.get("color") is not None and not near(d.get("color"), GREY) and r.height < 0.01 \
                and abs(r.x0 - panel.x0) < 0.5 and abs(r.x1 - panel.x1) < 0.5:
            ys.append(r.y0)
    return sorted(set(round(y, 3) for y in ys))


def calibrate(labs, grids):
    pairs = []
    for v, yc in labs:
        g = min(grids, key=lambda y: abs(y - yc))
        if abs(g - yc) > 6:
            raise SystemExit(f"tick {v} has no grid line near y={yc:.2f}")
        pairs.append((v, g))
    n = len(pairs)
    my = sum(g for _, g in pairs) / n
    mv = sum(v for v, _ in pairs) / n
    b = sum((g - my) * (v - mv) for v, g in pairs) / sum((g - my) ** 2 for _, g in pairs)
    a = mv - b * my
    resid = max(abs(a + b * g - v) for v, g in pairs)
    return a, b, resid, n


def marks(page, panel):
    """Markers (small filled shapes) and vertical error-bar segments inside the panel."""
    mk, bars = [], []
    for d in page.get_drawings():
        r = d["rect"]
        if not (panel.x0 < r.x0 and r.x1 < panel.x1 and panel.y0 <= r.y0 and r.y1 <= panel.y1):
            continue
        col = d.get("color") or d.get("fill")
        if col is None or near(col, GREY) or near(col, (0.2, 0.2, 0.2)):
            continue
        if d.get("fill") is not None and 3 < r.width < 8 and 3 < r.height < 8:
            mk.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2, col))
        for it in d["items"]:
            if it[0] == "l":
                p, q = it[1], it[2]
                if abs(p.x - q.x) < 0.01 and abs(p.y - q.y) > 10:
                    bars.append((p.x, min(p.y, q.y), max(p.y, q.y)))
    return sorted(mk), bars


def arm_names(page, panel):
    """Category labels under the panel, by x centre."""
    names = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"]).strip()
            x0, y0, x1, y1 = l["bbox"]
            if panel.y1 < y0 < panel.y1 + 8 and panel.x0 < (x0 + x1) / 2 < panel.x1:
                names.append(((x0 + x1) / 2, t))
    return sorted(names)


def read(pdf):
    page = fitz.open(pdf)[PAGE]
    ps = panels(page)
    if len(ps) != 3:
        raise SystemExit(f"{pdf}: expected 3 panels, found {len(ps)}")
    rows = []
    for name, panel in (("task_time_minutes", ps[0]), ("effect_sd", ps[2])):
        a, b, resid, n = calibrate(tick_labels(page, panel), grid_lines(page, panel))
        mk, bars = marks(page, panel)
        names = arm_names(page, panel)
        for x, y, _ in mk:
            arm = min(names, key=lambda t: abs(t[0] - x))[1]
            bar = min(bars, key=lambda t: abs(t[0] - x))
            if abs(bar[0] - x) > 0.5:
                raise SystemExit(f"no error bar under marker at x={x:.2f}")
            lo, hi = a + b * bar[2], a + b * bar[1]
            rows.append(dict(pdf=pdf.split("/")[-1], panel=name, arm=arm, centre=round(a + b * y, 4),
                             bar_low=round(lo, 4), bar_high=round(hi, 4), ticks_used=n,
                             calib_max_resid=f"{resid:.2e}"))
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pdfs", nargs="+")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    allrows = [r for p in args.pdfs for r in read(p)]
    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(allrows[0]), delimiter=",")
        w.writeheader()
        w.writerows(allrows)
    for r in allrows:
        print(r)
