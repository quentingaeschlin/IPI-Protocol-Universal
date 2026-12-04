"""The dossier's charts (#25): where a cohort's products sit on each state's ladder, and where its receipts move.

Drawn as plain SVG by this module, with no plotting library, so the charts are deterministic and CI can check
them like the rest of the dossier. `tools/results.py` writes them into figures/ with the figures and tables.

Chart 1, the ladder: x is the impact multiple r on a log scale (the IPI, 200 r / (1 + r), runs along the top);
y is the VAT rate. The state's ladder is a step line (the rising curve of an open top tier, #23); each product
is a dot at its r and the rate it pays, coloured by its IPI bin (blues below the nominal, grey at it, oranges
above) and sized by its turnover, price times units sold.

Chart 2, the receipts: one bar per IPI bin, FMO minus CMO receipts of the products in it; bonus bins below
zero, malus bins above. The bars sum to the state's gap to neutrality, written on the panel.
"""
import math
import pathlib
import sys
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import neutral  # noqa: E402
from tools import results  # noqa: E402

COHORTS = results.COHORTS
X_MIN, X_MAX = 0.25, 32.0
TICKS = (0.25, 0.5, 1, 2, 4, 8, 16, 32)
WIDTH, LEFT, RIGHT = 720, 64, 24
LADDER_H, RECEIPTS_H, GAP, TOP = 150, 120, 52, 46
BLUES = ("#08519c", "#3182bd", "#6baed6", "#9ecae1")
ORANGES = ("#fdae6b", "#f16913", "#d94801", "#8c2d04")
NOMINAL = "#969696"
FONT = "Libertinus Sans, Helvetica, Arial, sans-serif"


def _r(ipi):
    return math.inf if ipi >= 200 else ipi / (200 - ipi)


def bin_colours(state):
    """One colour per rung: darker blues further below the nominal, grey at it, darker oranges further above."""
    nominal = state["rates"].index(state["nominal_rate"])
    below, above = nominal, len(state["rates"]) - nominal - 1
    return list(BLUES[len(BLUES) - below:]) + [NOMINAL] + list(ORANGES[:above])


def _bin(bounds, ipi):
    return next(i for i, high in enumerate(bounds) if ipi <= high or i == len(bounds) - 1)


def ladder_panel(state, cohort, code):
    bounds = state["thresholds"][code]
    steps, low = [], 0.0
    for rung, high in zip(state["rates"], bounds):
        steps.append((max(_r(low), X_MIN), min(_r(high), X_MAX), rung))
        low = high
    curve = []
    if state.get("open_top"):
        start = _r(bounds[-2])
        for k in range(41):
            r = start * (X_MAX / start) ** (k / 40)
            curve.append((r, neutral.rate(state, bounds, 200 * r / (1 + r))))
    dots = []
    for p in cohort:
        if p["ipi"] is None:
            continue
        seen = neutral.score(state, p)  # the score the state's ladder reads, after its penalty ladder (#87)
        dots.append({"name": p["name"], "r": seen / (200 - seen) if seen < 200 else X_MAX, "ipi": seen,
                     "bin": _bin(bounds, seen), "rate": neutral.rate(state, bounds, p),
                     "turnover": p["base_price_ht"] * p["sales"]})
    return {"state": state["state_name"], "steps": steps, "curve": curve, "dots": dots, "colours": bin_colours(state)}


def receipts_panel(state, cohort, code):
    bounds = state["thresholds"][code]
    bars = []
    for i, rung in enumerate(state["rates"]):
        members = [p for p in cohort if p["ipi"] is not None and _bin(bounds, neutral.score(state, p)) == i]
        delta = math.fsum(p["base_price_ht"] * p["sales"] * (neutral.rate(state, bounds, p) - state["nominal_rate"])
                          for p in members)
        bars.append({"rate": rung, "delta": delta, "products": len(members)})
    table = neutral.bins(cohort, state, cpa_code=code)
    return {"state": state["state_name"], "bars": bars, "gap_percent": table["gap_percent"], "colours": bin_colours(state)}


def figure_data(root=ROOT):
    """CPA code -> {"ladder": [one panel per state], "receipts": [one panel per state]}."""
    states = [results.load(name) for _, name, _ in results.STATES]
    out = {}
    for code, _ in COHORTS:
        # The charts show the compliant declarations, whose receipts the thresholds balance; the others pay the
        # non-declaration rate, above the ladder (#87).
        cohort = [p for p in results.cohort_for(code) if p.get("compliant", True)]
        out[code] = {"ladder": [ladder_panel(s, cohort, code) for s in states],
                     "receipts": [receipts_panel(s, cohort, code) for s in states]}
    return out


def _x(r):
    r = min(max(r, X_MIN), X_MAX)
    return LEFT + (WIDTH - LEFT - RIGHT) * math.log(r / X_MIN) / math.log(X_MAX / X_MIN)


def _f(v):
    return f"{v:.1f}"


def _text(x, y, s, size=11, anchor="start", weight="normal", fill="#333333"):
    return (f'<text x="{_f(x)}" y="{_f(y)}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
            f'fill="{fill}">{escape(s)}</text>')


def _pct(v):
    return f"{round(v * 100, 1):g} %"


def ladder_svg(code, label, panels):
    y_max = math.ceil(max(max(r for *_, r in p["steps"]) for p in panels) * 10 + 0.5) / 10
    y_max = max(y_max, math.ceil(max([r for p in panels for _, r in p["curve"]] or [0]) * 10) / 10)
    height = TOP + len(panels) * (LADDER_H + GAP)
    turnover_max = max(d["turnover"] for p in panels for d in p["dots"])
    n = len(panels[0]["dots"])
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" '
             f'font-family="{FONT}">',
             f"<title>Where the {n} products of the {label} cohort sit on each state's VAT ladder</title>",
             f"<desc>For each of five states, the {n} products of the {label} cohort ({code}) are drawn at their "
             f"impact multiple (horizontal, log scale) and the VAT rate they pay (vertical), on the state's IPI bins; "
             f"colour is the bin, size is turnover. Generated by tools/plots.py.</desc>",
             '<rect width="100%" height="100%" fill="#ffffff"/>']
    for k, panel in enumerate(panels):
        y0 = TOP + k * (LADDER_H + GAP)

        def y(rate):
            return y0 + LADDER_H - LADDER_H * rate / y_max
        parts.append(_text(LEFT, y0 - 10, panel["state"], 12, weight="bold"))
        if k == 0:
            for t in TICKS:
                parts.append(_text(_x(t), y0 - 26, f"IPI {200 * t / (1 + t):.0f}", 9, "middle", fill="#777777"))
        for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
            yy = y(y_max * frac)
            parts.append(f'<line x1="{LEFT}" y1="{_f(yy)}" x2="{WIDTH - RIGHT}" y2="{_f(yy)}" stroke="#e6e6e6"/>')
            parts.append(_text(LEFT - 6, yy + 3, _pct(y_max * frac), 9, "end", fill="#777777"))
        for t in TICKS:
            parts.append(f'<line x1="{_f(_x(t))}" y1="{y0}" x2="{_f(_x(t))}" y2="{y0 + LADDER_H}" stroke="#f0f0f0"/>')
            parts.append(_text(_x(t), y0 + LADDER_H + 13, f"{t:g}x", 9, "middle", fill="#777777"))
        path = []
        for i, (lo, hi, rate) in enumerate(panel["steps"]):
            if hi <= lo:
                continue
            if panel["curve"] and i == len(panel["steps"]) - 1:
                path += [f"{_f(_x(r))},{_f(y(v))}" for r, v in panel["curve"]]
            else:
                path += [f"{_f(_x(lo))},{_f(y(rate))}", f"{_f(_x(hi))},{_f(y(rate))}"]
        parts.append(f'<polyline points="{" ".join(path)}" fill="none" stroke="#444444" stroke-width="1.5"/>')
        for dot in sorted(panel["dots"], key=lambda d: -d["turnover"]):
            radius = 1.5 + 6.5 * math.sqrt(dot["turnover"] / turnover_max)
            parts.append(f'<circle cx="{_f(_x(dot["r"]))}" cy="{_f(y(dot["rate"]))}" r="{_f(radius)}" '
                         f'fill="{panel["colours"][dot["bin"]]}" fill-opacity="0.75" stroke="#ffffff" stroke-width="0.5"/>')
    parts.append(_text(WIDTH - RIGHT, height - 12, "Impact multiple r: the product's impact over its cohort's 100 "
                       "(log scale). Dot size: turnover.", 9, "end", fill="#555555"))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _money(v):
    if round(v) == 0:
        return "€0"
    sign = "+" if v > 0 else "-" if v < 0 else ""
    v = abs(v)
    return f"{sign}€{v / 1e6:.2f}M" if v >= 1e6 else f"{sign}€{v / 1e3:.0f}k"


def receipts_svg(code, label, panels):
    height = TOP + len(panels) * (RECEIPTS_H + GAP)
    span = max(abs(b["delta"]) for p in panels for b in p["bars"]) or 1.0
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" '
             f'font-family="{FONT}">',
             f"<title>Where the receipts move: the {label} cohort, by IPI bin and state</title>",
             f"<desc>For each of five states, one bar per IPI bin of the {label} cohort ({code}): receipts by IPI bins "
             f"(FMO) minus receipts at today's nominal rate (CMO) for the products in that bin. Bonus bins fall below "
             f"zero, malus bins rise above it; the bars sum to the state's gap to neutrality. Generated by "
             f"tools/plots.py.</desc>",
             '<rect width="100%" height="100%" fill="#ffffff"/>']
    for k, panel in enumerate(panels):
        y0 = TOP + k * (RECEIPTS_H + GAP)
        mid = y0 + RECEIPTS_H / 2
        parts.append(_text(LEFT, y0 - 10, f"{panel['state']}: gap to neutrality {results.pct(panel['gap_percent'])}",
                           12, weight="bold"))
        parts.append(f'<line x1="{LEFT}" y1="{_f(mid)}" x2="{WIDTH - RIGHT}" y2="{_f(mid)}" stroke="#999999"/>')
        slot = (WIDTH - LEFT - RIGHT) / len(panel["bars"])
        for i, bar in enumerate(panel["bars"]):
            h = (RECEIPTS_H / 2 - 14) * bar["delta"] / span
            x = LEFT + i * slot + slot * 0.2
            top = mid - h if h > 0 else mid
            parts.append(f'<rect x="{_f(x)}" y="{_f(top)}" width="{_f(slot * 0.6)}" height="{_f(abs(h))}" '
                         f'fill="{panel["colours"][i]}"/>')
            value_y = mid - h - 4 if h > 0 else mid - h + 11
            parts.append(_text(x + slot * 0.3, value_y, _money(bar["delta"]), 9, "middle"))
            parts.append(_text(x + slot * 0.3, y0 + RECEIPTS_H + 13, f"{_pct(bar['rate'])} ({bar['products']})", 9,
                               "middle", fill="#555555"))
    parts.append(_text(WIDTH - RIGHT, height - 12, "Bar: FMO minus CMO receipts in the bin. Below each bar: its VAT "
                       "value and number of products.", 9, "end", fill="#555555"))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def files(root=ROOT):
    """Relative path -> SVG text, two charts per cohort."""
    data = figure_data(root)
    out = {}
    for code, label in COHORTS:
        tag = code.replace(".", "_")
        out[f"figures/ladder_{tag}.svg"] = ladder_svg(code, label, data[code]["ladder"])
        out[f"figures/receipts_{tag}.svg"] = receipts_svg(code, label, data[code]["receipts"])
    return out


def main():
    (ROOT / "figures").mkdir(exist_ok=True)
    for path, text in files().items():
        (ROOT / path).write_text(text, encoding="utf-8")
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
