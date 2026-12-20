"""Draw the README's figures from the code.

Nothing in these pictures is typed by hand. The banner's seed pipeline runs the
X9.62 derivation on P-521's published seed; the verdict matrix is
``curvecheck report``'s summary table; the cost chart is ``curvecheck cost`` for
each curve; the seed diagram shows the SHA-1 blocks ``curvecheck seed P-521``
computes. Change the arithmetic and the pictures change with it.

    python tools/figures.py           # rewrite docs/assets/*.svg
    python tools/figures.py --check   # exit 1 if a committed figure is stale

``tests/test_figures.py`` runs the check, so a change that would change a
picture fails CI until the picture is regenerated.

The curve drawn in the banner is y^2 = x^3 - 3x + 3 over the real numbers, with
a = -3 as in the NIST curves and a small b so it fits the frame. It shows the
chord-and-tangent rule, which is the same rule the package runs over F_p; the
real curve is there for the shape, and the caption says so.
"""

from __future__ import annotations

import argparse
import math
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from curvecheck import criteria, ecdlp, report, seed  # noqa: E402
from curvecheck.curves import CURVES, ORDER, P521  # noqa: E402

ASSETS = ROOT / "docs" / "assets"

BG_0 = "#070b16"
BG_1 = "#0f1730"
PANEL = "#0c1428"
GRID = "#1a2644"
INK = "#eef2fb"
INK_2 = "#9aa8c7"
INK_3 = "#5f6f93"
CYAN = "#3ad1e6"
BLUE = "#4c8dff"
VIOLET = "#9b7bff"
PASS = "#22c79a"
FAIL = "#ff6b5b"
PART = "#f3b13b"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

STATUS_COLOUR = {criteria.PASS: PASS, criteria.FAIL: FAIL, criteria.PARTIAL: PART}
STATUS_MARK = {criteria.PASS: "pass", criteria.FAIL: "FAIL", criteria.PARTIAL: "part"}

COMMON_DEFS = (
    "<defs>"
    f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG_0}"/>'
    f'<stop offset="1" stop-color="{BG_1}"/></linearGradient>'
    f'<linearGradient id="flow" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/>'
    f'<stop offset="1" stop-color="{VIOLET}"/></linearGradient>'
    f'<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" '
    f'fill="none" stroke="{GRID}" stroke-width="1"/></pattern>'
    '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" '
    'result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    "</defs>"
)


def _text(x: float, y: float, body: str, *, size: int = 14, fill: str = INK, **attrs: str) -> str:
    extra = "".join(f' {key.rstrip("_").replace("_", "-")}="{value}"' for key, value in attrs.items())
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}"{extra}>{escape(body)}</text>'


def _open(width: int, height: int, label: str) -> list[str]:
    return [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">'
        ),
        f"<title>{escape(label)}</title>",
        COMMON_DEFS,
    ]


def _frame(width: int, height: int) -> list[str]:
    return [
        f'<rect width="{width}" height="{height}" rx="18" fill="url(#bg)"/>',
        f'<rect width="{width}" height="{height}" rx="18" fill="url(#grid)" opacity=".5"/>',
    ]


def _hex(value: int, digits: int, width: int = 0) -> str:
    """A long number as its first `digits` and last four hex digits, zero-padded to `width` digits."""
    text = f"{value:0{width}x}"
    return f"{text[:digits]}…{text[-4:]}"


# ---------------------------------------------------------------------- curve


def _real_curve_points(a: float, b: float, x0: float, x1: float, steps: int) -> list[tuple[float, float]]:
    out = []
    for i in range(steps + 1):
        x = x0 + (x1 - x0) * i / steps
        rhs = x**3 + a * x + b
        if rhs >= 0:
            out.append((x, math.sqrt(rhs)))
    return out


def _chord(a: float, p: tuple[float, float], q: tuple[float, float]) -> tuple[float, float]:
    """P + Q on y^2 = x^3 + ax + b over the reals, the textbook chord rule."""
    slope = (q[1] - p[1]) / (q[0] - p[0])
    x3 = slope * slope - p[0] - q[0]
    y3 = slope * (p[0] - x3) - p[1]
    return x3, y3


# ---------------------------------------------------------------------- banner


def banner() -> str:
    """Animated header: P-521's seed flows into its coefficient, and the curve adds points."""
    width, height = 1200, 340
    result = seed.check(P521)
    assert result.c is not None and result.seed is not None and result.derives is True
    built = report.build()
    out = _open(width, height, "curvecheck: six curves, thirteen criteria, every number computed or cited")
    out += [
        "<style>",
        "@keyframes dash{to{stroke-dashoffset:-48}}",
        "@keyframes pulse{0%,100%{opacity:.55}50%{opacity:1}}",
        "@keyframes draw{from{stroke-dashoffset:1400}to{stroke-dashoffset:0}}",
        "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}",
        "@keyframes appear{0%,30%{opacity:0}45%,100%{opacity:1}}",
        "@keyframes sweep{0%{transform:translateX(-260px)}100%{transform:translateX(1460px)}}",
        ".wire{stroke-dasharray:6 18;animation:dash 1.4s linear infinite}",
        ".node{animation:pulse 3s ease-in-out infinite}",
        ".curve{stroke-dasharray:1400;animation:draw 3.5s ease-out both}",
        ".late{animation:appear 6s ease-in-out infinite}",
        ".caret{animation:blink 1s step-end infinite}",
        ".scan{animation:sweep 7s linear infinite}",
        "@media (prefers-reduced-motion: reduce){",
        ".wire,.node,.curve,.late,.caret,.scan{animation:none}.scan{display:none}}",
        "</style>",
    ]
    out += _frame(width, height)
    out.append('<rect class="scan" x="0" y="0" width="220" height="340" opacity=".07" fill="url(#flow)"/>')
    out.append(f'<g font-family="{SANS}">')
    out.append(_text(48, 84, "curvecheck", size=56, font_weight="800", letter_spacing="-1"))
    out.append(f'<rect class="caret" x="372" y="40" width="14" height="50" fill="{CYAN}"/>')
    out.append(
        _text(
            50,
            120,
            "Curve forensics. Six curves, thirteen criteria, every number computed or cited.",
            size=18,
            fill=INK_2,
        )
    )
    out.append("</g>")

    # The seed pipeline, with P-521's real values.
    nodes = [
        ("SEED", _hex(result.seed, 8), "P-521, 160 bits"),
        ("SHA-1 ×4", f"t={result.t} s={result.s} v={result.v}", "X9.62 steps 1-6"),
        ("c", _hex(result.c, 8, (result.t + 3) // 4), "= FIPS 186-4" if result.c_matches else "≠ FIPS 186-4"),
        ("b²·c = −27", "mod p" if result.relation_holds else "FAILS", "the published b"),
    ]
    x, y, w, h, gap = 48, 176, 150, 64, 34
    out.append(f'<g font-family="{MONO}">')
    for index, (title, value, caption) in enumerate(nodes):
        left = x + index * (w + gap)
        if index:
            out.append(
                f'<line class="wire" x1="{left - gap}" y1="{y + h / 2}" x2="{left}" y2="{y + h / 2}" '
                'stroke="{CYAN}" stroke-width="3" stroke-linecap="round"/>'
            )
        out.append(
            f'<rect class="node" style="animation-delay:{index * 0.4:.1f}s" x="{left}" y="{y}" '
            f'width="{w}" height="{h}" rx="12" fill="{PANEL}" stroke="{BLUE}" stroke-width="1.5"/>'
        )
        out.append(_text(left + w / 2, y + 24, title, size=15, text_anchor="middle", font_weight="700"))
        out.append(_text(left + w / 2, y + 43, value, size=12, fill=CYAN, text_anchor="middle"))
        out.append(_text(left + w / 2, y + 58, caption, size=10, fill=INK_2, text_anchor="middle"))
    verdict_left = x + len(nodes) * (w + gap)
    out.append(
        f'<line class="wire" x1="{verdict_left - gap}" y1="{y + h / 2}" x2="{verdict_left}" '
        f'y2="{y + h / 2}" stroke="{CYAN}" stroke-width="3" stroke-linecap="round"/>'
    )
    out.append(
        f'<rect x="{verdict_left}" y="{y + 8}" width="56" height="{h - 16}" rx="10" fill="{PASS}" '
        'opacity=".18"/>'
    )
    out.append(
        _text(verdict_left + 28, y + 41, "✓", size=26, fill=PASS, text_anchor="middle", filter="url(#glow)")
    )
    out.append("</g>")

    # Verdict chips: passes out of thirteen, per curve, from the report.
    out.append(f'<g font-family="{MONO}">')
    chip_w, chip_gap = 132, 8
    for index, item in enumerate(built.verdicts):
        left = 48 + index * (chip_w + chip_gap)
        passes, fails, partial = len(item.passes), len(item.fails), len(item.partials)
        # Green when every criterion passes; amber otherwise. Red is kept for the matrix,
        # where it marks one criterion, so a chip does not read as "this curve is broken".
        colour = PASS if not fails and not partial else PART
        out.append(
            f'<rect class="late" style="animation-delay:{index * 0.25:.2f}s" x="{left}" y="270" '
            f'width="{chip_w}" height="38" rx="9" fill="{PANEL}" stroke="{colour}" stroke-width="1.2"/>'
        )
        out.append(_text(left + 10, 285, item.curve, size=11, fill=INK_2))
        detail = f"{passes}/{len(item.checks)} pass" + (f" · {partial} part" if partial else "")
        out.append(_text(left + 10, 301, detail, size=11, fill=colour, font_weight="700"))
    out.append("</g>")

    # The curve: y^2 = x^3 - 3x + 3 over the reals, with a chord adding P and Q.
    a, b = -3.0, 3.0
    ox, oy, scale = 1000.0, 190.0, 46.0
    upper = _real_curve_points(a, b, -2.1, 2.55, 160)

    def sx(value: float) -> float:
        return ox + value * scale

    def sy(value: float) -> float:
        return oy - value * scale

    path_up = " ".join(
        f"{'M' if i == 0 else 'L'}{sx(px):.1f} {sy(py):.1f}" for i, (px, py) in enumerate(upper)
    )
    path_down = " ".join(
        f"{'M' if i == 0 else 'L'}{sx(px):.1f} {sy(-py):.1f}" for i, (px, py) in enumerate(upper)
    )
    out.append(
        f'<line x1="{sx(-2.3):.1f}" y1="{oy}" x2="{sx(2.7):.1f}" y2="{oy}" stroke="{INK_3}" stroke-width="1"/>'
    )
    out.append(
        f'<line x1="{ox}" y1="{sy(3.2):.1f}" x2="{ox}" y2="{sy(-3.2):.1f}" stroke="{INK_3}" stroke-width="1"/>'
    )
    for d in (path_up, path_down):
        out.append(
            f'<path class="curve" d="{d}" fill="none" stroke="url(#flow)" stroke-width="3" '
            'stroke-linecap="round" filter="url(#glow)"/>'
        )
    p_pt = (-1.0, math.sqrt(-1 + 3 + 3))
    q_pt = (1.0, math.sqrt(1 - 3 + 3))
    r_x, r_y = _chord(a, p_pt, q_pt)
    slope = (q_pt[1] - p_pt[1]) / (q_pt[0] - p_pt[0])
    line_x0, line_x1 = -2.0, max(r_x, q_pt[0]) + 0.25
    out.append(
        f'<line class="late" x1="{sx(line_x0):.1f}" y1="{sy(p_pt[1] + slope * (line_x0 - p_pt[0])):.1f}" '
        f'x2="{sx(line_x1):.1f}" y2="{sy(p_pt[1] + slope * (line_x1 - p_pt[0])):.1f}" stroke="{INK_2}" '
        'stroke-width="1.2" stroke-dasharray="4 5"/>'
    )
    out.append(
        f'<line class="late" style="animation-delay:.6s" x1="{sx(r_x):.1f}" y1="{sy(-r_y):.1f}" '
        f'x2="{sx(r_x):.1f}" y2="{sy(r_y):.1f}" stroke="{INK_2}" stroke-width="1.2" stroke-dasharray="4 5"/>'
    )
    out.append(f'<g font-family="{MONO}">')
    out.append(
        f'<circle class="late" style="animation-delay:.45s" cx="{sx(r_x):.1f}" cy="{sy(-r_y):.1f}" r="4.5" '
        f'fill="none" stroke="{INK_2}" stroke-width="1.5"/>'
    )
    for label, (px, py), colour, delay in (
        ("P", p_pt, CYAN, 0.0),
        ("Q", q_pt, CYAN, 0.0),
        ("P+Q", (r_x, r_y), VIOLET, 0.9),
    ):
        out.append(
            f'<circle class="late" style="animation-delay:{delay}s" cx="{sx(px):.1f}" cy="{sy(py):.1f}" '
            f'r="5.5" fill="{colour}" filter="url(#glow)"/>'
        )
        out.append(
            _text(
                sx(px) + 10,
                sy(py) + (18 if label == "P+Q" else -8),
                label,
                size=13,
                fill=colour,
                font_weight="700",
                class_="late",
            )
        )
    out.append(
        _text(
            1023,
            316,
            "y² = x³ − 3x + 3 over the reals,",
            size=11,
            fill=INK_3,
            text_anchor="middle",
        )
    )
    out.append(
        _text(
            1023,
            330,
            "the lab works over F_p.",
            size=11,
            fill=INK_3,
            text_anchor="middle",
        )
    )
    out.append("</g>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------- matrix


def verdict_matrix() -> str:
    """Thirteen criteria by six curves, exactly as ``curvecheck report`` prints them."""
    built = report.build()
    keys = [check.key for check in built.verdicts[0].checks]
    # The column headings are the report's own, read off its summary table's header line.
    titles = built.summary_table().splitlines()[0].split()[1:]
    assert len(titles) == len(keys)
    cell_w, cell_h, left, top = 62, 40, 150, 96
    width = left + cell_w * len(keys) + 40
    height = top + cell_h * len(built.verdicts) + 70
    out = _open(width, height, "Verdict matrix: thirteen SafeCurves criteria for six curves")
    out += [
        "<style>",
        "@keyframes rise{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}",
        ".cell{animation:rise .5s ease-out both}",
        "@media (prefers-reduced-motion: reduce){.cell{animation:none}}",
        "</style>",
    ]
    out += _frame(width, height)
    out.append(f'<g font-family="{SANS}">')
    out.append(_text(28, 40, "Verdict matrix", size=22, font_weight="700"))
    out.append(
        _text(28, 62, "curvecheck report · computed where computable, cited where not", size=13, fill=INK_2)
    )
    out.append("</g>")
    out.append(f'<g font-family="{MONO}">')
    for col, title in enumerate(titles):
        out.append(
            _text(
                left + col * cell_w + cell_w / 2, top - 10, title, size=12, fill=INK_2, text_anchor="middle"
            )
        )
    for row, item in enumerate(built.verdicts):
        y = top + row * cell_h
        out.append(_text(28, y + cell_h / 2 + 5, item.curve, size=14, font_weight="700"))
        by_key = {check.key: check for check in item.checks}
        for col, key in enumerate(keys):
            status = by_key[key].status
            colour = STATUS_COLOUR[status]
            x = left + col * cell_w
            delay = (row * len(keys) + col) * 0.02
            out.append(
                f'<g class="cell" style="animation-delay:{delay:.2f}s">'
                f'<rect x="{x + 3}" y="{y + 4}" width="{cell_w - 6}" height="{cell_h - 8}" rx="7" '
                f'fill="{colour}" fill-opacity="{0.9 if status == criteria.FAIL else 0.22}" '
                f'stroke="{colour}" stroke-width="1"/>'
                + _text(
                    x + cell_w / 2,
                    y + cell_h / 2 + 5,
                    STATUS_MARK[status],
                    size=12,
                    fill=BG_0 if status == criteria.FAIL else colour,
                    text_anchor="middle",
                    font_weight="700",
                )
                + "<title>"
                + escape(f"{item.curve} · {by_key[key].title}: {status} ({by_key[key].how})")
                + "</title></g>"
            )
    legend_y = top + cell_h * len(built.verdicts) + 34
    for index, (status, label) in enumerate(
        (
            (criteria.PASS, "pass"),
            (criteria.FAIL, "fail"),
            (criteria.PARTIAL, "partial: cited, partly checked"),
        )
    ):
        x = 28 + index * 150
        out.append(
            f'<rect x="{x}" y="{legend_y - 12}" width="14" height="14" rx="3" fill="{STATUS_COLOUR[status]}"/>'
        )
        out.append(_text(x + 22, legend_y, label, size=12, fill=INK_2))
    out.append("</g>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------- costs


def attack_costs() -> str:
    """Pollard's rho, in log2 additions, per curve, against SafeCurves' floor."""
    costs = [ecdlp.cost(CURVES[name]) for name in ORDER]
    floor = criteria.RHO_MIN_BITS / 2  # an order of 2^200 puts rho near 2^100
    width, left, top, bar_h, gap = 960, 150, 96, 30, 14
    height = top + len(costs) * (bar_h + gap) + 64
    span = 280.0
    usable = width - left - 90

    def bx(bits: float) -> float:
        return left + usable * bits / span

    out = _open(width, height, "Cost of the best known attack, Pollard's rho, per curve")
    out += [
        "<style>",
        "@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}",
        f".bar{{transform-origin:{left}px 0;animation:grow 1.2s cubic-bezier(.2,.8,.2,1) both}}",
        "@media (prefers-reduced-motion: reduce){.bar{animation:none}}",
        "</style>",
    ]
    out += _frame(width, height)
    out.append(f'<g font-family="{SANS}">')
    out.append(_text(28, 40, "What the best known attack costs", size=22, font_weight="700"))
    out.append(
        _text(
            28,
            62,
            "curvecheck cost · Pollard's rho, 0.886·√n group additions, on a log2 scale",
            size=13,
            fill=INK_2,
        )
    )
    out.append("</g>")
    out.append(f'<g font-family="{MONO}">')
    for tick in range(0, 281, 40):
        x = bx(tick)
        out.append(
            f'<line x1="{x:.1f}" y1="{top - 8}" x2="{x:.1f}" y2="{height - 48}" stroke="{GRID}" stroke-width="1"/>'
        )
        out.append(_text(x, height - 30, f"2^{tick}", size=11, fill=INK_3, text_anchor="middle"))
    for row, item in enumerate(costs):
        y = top + row * (bar_h + gap)
        colour = BLUE if item.cofactor == 1 else VIOLET
        out.append(_text(28, y + bar_h / 2 + 5, item.curve, size=14, font_weight="700"))
        out.append(
            f'<rect class="bar" style="animation-delay:{row * 0.12:.2f}s" x="{left}" y="{y}" '
            f'width="{bx(item.rho_bits) - left:.1f}" height="{bar_h}" rx="6" fill="{colour}" fill-opacity=".85"/>'
        )
        out.append(_text(bx(item.rho_bits) + 8, y + bar_h / 2 + 5, f"2^{item.rho_bits:g}", size=13, fill=INK))
    fx = bx(floor)
    out.append(
        f'<line x1="{fx:.1f}" y1="{top - 14}" x2="{fx:.1f}" y2="{height - 48}" stroke="{PART}" '
        'stroke-width="2" stroke-dasharray="6 5"/>'
    )
    out.append(_text(fx + 6, top - 18, "SafeCurves floor: n ≥ 2^200", size=11, fill=PART))
    for index, (colour, label) in enumerate(((BLUE, "cofactor 1"), (VIOLET, "cofactor 8"))):
        lx = width - 270 + index * 125
        out.append(f'<rect x="{lx}" y="{height - 20}" width="12" height="12" rx="3" fill="{colour}"/>')
        out.append(_text(lx + 18, height - 10, label, size=11, fill=INK_2))
    out.append("</g>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------- seed


def seed_derivation() -> str:
    """The X9.62 procedure on P-521's seed: four SHA-1 blocks become c."""
    c, hashes, t, s, v = seed.derive_c(P521.seed or 0, P521.p)
    result = seed.check(P521)
    width, height = 1100, 330
    out = _open(width, height, "The X9.62 seed derivation for P-521, block by block")
    out += [
        "<style>",
        "@keyframes fill{from{opacity:0}to{opacity:1}}",
        ".blk{animation:fill .6s ease-out both}",
        ".wire{stroke-dasharray:6 14;animation:dash 1.6s linear infinite}",
        "@keyframes dash{to{stroke-dashoffset:-40}}",
        "@media (prefers-reduced-motion: reduce){.blk,.wire{animation:none}}",
        "</style>",
    ]
    out += _frame(width, height)
    out.append(f'<g font-family="{SANS}">')
    out.append(_text(28, 40, "Where P-521's coefficient comes from", size=22, font_weight="700"))
    out.append(
        _text(
            28,
            62,
            f"curvecheck seed P-521 · t = {t} bits, s = {s}, v = {v}: one {v}-bit block and {s} full SHA-1 blocks",
            size=13,
            fill=INK_2,
        )
    )
    out.append("</g>")
    out.append(f'<g font-family="{MONO}">')
    seed_value = P521.seed or 0
    out.append(_text(28, 104, f"SEED = {seed_value:040x}", size=13, fill=CYAN))
    left, usable, top = 28.0, width - 56.0, 160
    # Not to scale: the v-bit block is drawn wide enough to read. The labels carry the sizes.
    first = 200.0
    rest = (usable - first) / s
    x = left
    for index, digest in enumerate(hashes):
        w = first if index == 0 else rest
        label = "SHA-1(SEED)" if index == 0 else f"SHA-1(SEED+{index})"
        kept = int.from_bytes(digest, "big")
        if index == 0:
            kept &= (1 << (v - 1)) - 1
            note = f"low {v} bits, top one cleared"
        else:
            note = "all 160 bits"
        colour = VIOLET if index == 0 else BLUE
        out.append(
            f'<g class="blk" style="animation-delay:{index * 0.35:.2f}s">'
            f'<rect x="{x + 2:.1f}" y="{top}" width="{w - 4:.1f}" height="64" rx="10" fill="{colour}" '
            f'fill-opacity=".18" stroke="{colour}" stroke-width="1.5"/>'
            + _text(x + w / 2, top + 24, label, size=12, text_anchor="middle", font_weight="700")
            + _text(
                x + w / 2,
                top + 42,
                f"{kept:0{(v + 3) // 4}x}" if index == 0 else _hex(kept, 6),
                size=11,
                fill=CYAN,
                text_anchor="middle",
            )
            + _text(x + w / 2, top + 58, note, size=10, fill=INK_2, text_anchor="middle")
            + "</g>"
        )
        out.append(
            f'<line class="wire" x1="{x + w / 2:.1f}" y1="112" x2="{x + w / 2:.1f}" y2="{top - 4}" '
            f'stroke="{CYAN}" stroke-width="2" stroke-opacity=".7"/>'
        )
        x += w
    out.append(
        _text(left, top + 98, f"c = {_hex(c, 16, (t + 3) // 4)}  ({t} bits: {v} + {s} × 160)", size=13)
    )
    match = "matches the c printed in FIPS 186-4" if result.c_matches else "does NOT match FIPS 186-4"
    out.append(_text(left, top + 118, f"   {match}", size=12, fill=PASS if result.c_matches else FAIL))
    relation = "holds" if result.relation_holds else "FAILS"
    out.append(
        _text(
            left,
            top + 146,
            f"b² · c = −27 (mod p) {relation} for the published b, which is the {result.root_choice} of two",
            size=13,
            fill=PASS if result.relation_holds else FAIL,
        )
    )
    out.append("</g>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


FIGURES = {
    "banner.svg": banner,
    "verdict-matrix.svg": verdict_matrix,
    "attack-cost.svg": attack_costs,
    "seed-derivation.svg": seed_derivation,
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--check", action="store_true", help="fail if a committed figure is stale")
    args = parser.parse_args(argv)
    ASSETS.mkdir(parents=True, exist_ok=True)
    stale = []
    for name, draw in FIGURES.items():
        path = ASSETS / name
        wanted = draw()
        current = path.read_text(encoding="utf-8") if path.exists() else ""
        if current != wanted:
            stale.append(name)
            if not args.check:
                path.write_text(wanted, encoding="utf-8")
    if args.check and stale:
        print(f"stale figures: {', '.join(stale)}; run python tools/figures.py")
        return 1
    print("figures up to date" if not stale else f"regenerated: {', '.join(stale)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
