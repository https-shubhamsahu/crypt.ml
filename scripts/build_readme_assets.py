#!/usr/bin/env python3
"""Build the README SVGs in assets/readme/ (stdlib only).

    python scripts/build_readme_assets.py

The wordmark is redrawn from assets/architecture_flow.png: square strokes with
violet corner notches. Every score in the hero, the pipeline and
the graph board comes from a real local run of OrchestratorAgent.analyze() on
three transfers in a fresh process (acct_A -> acct_B 49,000, acct_B -> acct_C
48,500, acct_C -> acct_A 48,000), with CRYPT_ML_LLM_ENABLED=false and the
committed model in artifacts/. database.insert_case was stubbed for that run
because it raises KeyError('risk_score') on any non-ALLOW verdict.
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets" / "readme"

PAPER = "#f3f0ea"     # wordmark background
INK = "#141317"       # wordmark strokes
GRAPHITE = "#5b5862"  # supporting text on paper
RULE = "#d6d0c4"      # hairlines on paper
VIOLET = "#c46ee6"    # wordmark notch colour, used only for shapes
RED = "#d1342a"       # BLOCK / cycle hit
INK_RULE = "#34313a"  # hairlines on ink
INK_MUTED = "#a8a3ad" # supporting text on ink

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

# Values captured from the real run described in the module docstring.
RUN = {
    "hero": {  # third transfer, the one that closes the loop
        "src": "acct_C", "dst": "acct_A", "amount": "48,000",
        "RAW": "40.0", "NLP": "0.0", "ML": "61.86", "Graph": "32.32",
        "score": "43.87", "verdict": "REVIEW",
    },
    "loop": {  # GraphAgent contributions for acct_C on that third transfer
        "ab": "49,000", "bc": "48,500", "ca": "48,000",
        "path": "0.00", "cent": "17.32", "trust": "0.00", "score": "32.32",
    },
}


def svg(w: int, h: int, title: str, desc: str, body: str, bg: str, style: str = "",
        stroke: str | None = None) -> str:
    style_block = f"<style>{style}</style>" if style else ""
    edge = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">'
        f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>'
        f"{style_block}"
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="22" fill="{bg}"{edge}/>'
        f"{body}</svg>\n"
    )


def text(x: float, y: float, s: str, size: int, fill: str, weight: str = "400",
         family: str = SANS, anchor: str = "start", extra: str = "") -> str:
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{escape(s)}</text>'
    )


def poly(points: list[tuple[float, float]], fill: str, extra: str = "") -> str:
    pts = " ".join(f"{x:g},{y:g}" for x, y in points)
    return f'<polygon points="{pts}" fill="{fill}"{extra}/>'


def rect(x: float, y: float, w: float, h: float, fill: str, extra: str = "") -> str:
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}"{extra}/>'


def notch(x: float, y: float, size: float, corner: str, fill: str = VIOLET, extra: str = "") -> str:
    """Violet half-square on a stroke corner, the motif from the crypt.ml wordmark."""
    s = size
    pts = {
        "tl": [(x, y), (x + s, y), (x, y + s)],
        "tr": [(x, y), (x - s, y), (x, y + s)],
        "bl": [(x, y), (x + s, y), (x, y - s)],
        "br": [(x, y), (x - s, y), (x, y - s)],
    }[corner]
    return poly(pts, fill, extra)


# ---------------------------------------------------------------- wordmark
# Cap height 100, stroke 24. Y and M drop a centre stem below the baseline,
# like the original lettering.
S = 24
GLYPHS: dict[str, tuple[int, list, list]] = {
    "C": (84, [("r", 0, 0, 84, S), ("r", 0, 0, S, 100), ("r", 0, 76, 84, S)],
          [(0, 0, "tl"), (0, 100, "bl")]),
    "R": (88, [("r", 0, 0, S, 100), ("r", 0, 0, 84, S), ("r", 60, 0, S, 62), ("r", 0, 38, 84, S),
               ("p", [(38, 62), (64, 62), (90, 100), (64, 100)])],
          [(0, 0, "tl"), (84, 0, "tr")]),
    "Y": (96, [("p", [(0, 0), (28, 0), (60, 46), (36, 46)]),
               ("p", [(96, 0), (68, 0), (36, 46), (60, 46)]), ("r", 36, 40, S, 90)],
          []),
    "P": (84, [("r", 0, 0, S, 100), ("r", 0, 0, 84, S), ("r", 60, 0, S, 62), ("r", 0, 38, 84, S)],
          [(0, 0, "tl"), (84, 0, "tr"), (84, 62, "br")]),
    "T": (88, [("r", 0, 0, 88, S), ("r", 32, 0, S, 100)],
          [(32, 0, "tl")]),
    ".": (26, [("r", 0, 74, 26, 26)],
          [(0, 100, "bl")]),
    "M": (112, [("r", 0, 0, S, 100), ("r", 88, 0, S, 100),
                ("p", [(0, 0), (26, 0), (68, 48), (44, 48)]),
                ("p", [(112, 0), (86, 0), (44, 48), (68, 48)]), ("r", 44, 44, S, 86)],
          []),
    "L": (84, [("r", 0, 0, S, 100), ("r", 0, 76, 84, S)],
          [(0, 100, "bl")]),
}


def wordmark(x: float, y: float, scale: float, ink: str = INK, gap: int = 18) -> str:
    parts = []
    cx = 0.0
    for ch in "CRYPT.ML":
        w, shapes, notches = GLYPHS[ch]
        for sh in shapes:
            if sh[0] == "r":
                _, rx, ry, rw, rh = sh
                parts.append(rect(cx + rx, ry, rw, rh, ink))
            else:
                parts.append(poly([(cx + px, py) for px, py in sh[1]], ink))
        for nx, ny, corner in notches:
            n = S if ch != "." else 26
            parts.append(notch(cx + nx, ny, n, corner))
        cx += w + gap
    return f'<g transform="translate({x} {y}) scale({scale})">{"".join(parts)}</g>'


def wordmark_width(scale: float, gap: int = 18) -> float:
    return (sum(g[0] for g in GLYPHS.values()) + gap * (len(GLYPHS) - 1)) * scale


# ---------------------------------------------------------------- hero
def hero() -> str:
    W, H = 1200, 440
    r = RUN["hero"]
    b = [wordmark(64, 64, 0.78)]
    b.append(text(64, 240, "Four agents score a UPI transfer.", 38, INK, "700"))
    b.append(text(64, 286, "A fifth drafts the SAR.", 38, INK, "700"))
    b.append(text(64, 340, "Rules, note text, XGBoost and the money-flow graph", 21, GRAPHITE))
    b.append(text(64, 370, "fold into one verdict: ALLOW, REVIEW, ESCALATE or BLOCK.", 21, GRAPHITE))
    b.append(text(64, 404, "FastAPI \u00b7 NetworkX \u00b7 SQLite \u00b7 React \u00b7 runs on one machine", 18, GRAPHITE, family=MONO))

    # receipt: agent scores for the transfer that closes the loop
    rx, ry, rw, rh = 772, 48, 364, 344
    L, R = rx + 28, rx + rw - 28
    b.append(rect(rx, ry, rw, rh, INK, ' rx="4"'))
    b.append(notch(rx, ry, 30, "tl"))
    b.append(text(L, ry + 44, f"{r['src']} \u2192 {r['dst']}", 22, PAPER, "700", MONO))
    b.append(text(R, ry + 44, f"\u20b9{r['amount']}", 22, PAPER, "700", MONO, "end"))
    b.append(text(L, ry + 76, "third transfer, closes a loop", 20, INK_MUTED))
    b.append(f'<line x1="{L}" y1="{ry + 96}" x2="{R}" y2="{ry + 96}" stroke="{INK_RULE}" stroke-width="2"/>')
    rows = [("RAWAgent", r["RAW"]), ("NLPAgent", r["NLP"]), ("MLAgent", r["ML"]), ("GraphAgent", r["Graph"])]
    for i, (name, val) in enumerate(rows):
        yy = ry + 130 + i * 32
        b.append(text(L, yy, name, 20, PAPER, family=MONO))
        b.append(text(R, yy, val, 20, PAPER, family=MONO, anchor="end"))
    b.append(f'<line x1="{L}" y1="{ry + 248}" x2="{R}" y2="{ry + 248}" stroke="{INK_RULE}" stroke-width="2"/>')
    b.append(text(L, ry + 280, "final_score", 20, INK_MUTED, family=MONO))
    b.append(text(R, ry + 280, r["score"], 22, PAPER, "700", MONO, "end"))
    hot = r["verdict"] == "BLOCK"
    b.append(text(L, ry + 321, "final_decision", 20, INK_MUTED, family=MONO))
    b.append(rect(R - 130, ry + 296, 130, 38, RED if hot else PAPER, ' rx="3"'))
    b.append(text(R - 65, ry + 322, r["verdict"], 20, PAPER if hot else INK, "700", MONO, "middle"))
    return svg(W, H, "crypt.ml",
               "crypt.ml wordmark. Four agents score a UPI transfer and a fifth drafts the SAR. Rules, note text, "
               f"XGBoost and the money-flow graph fold into one verdict: ALLOW, REVIEW, ESCALATE or BLOCK. A receipt shows "
               f"real agent scores for {r['src']} to {r['dst']}, rupees {r['amount']}: RAW {r['RAW']}, NLP {r['NLP']}, "
               f"ML {r['ML']}, Graph {r['Graph']}, final score {r['score']}, decision {r['verdict']}.",
               "".join(b), PAPER, stroke=RULE)


# ---------------------------------------------------------------- pipeline (animated)
# One 6 s loop. Every element's base style is its settled, lit state, so a
# renderer without animation and prefers-reduced-motion both get the full board.
LOOP = 7.0


def lit_keyframes(name: str, on: float, low: float = 0.22) -> str:
    """Dim until `on` (fraction of the loop), lit through the hold, dim again at the end."""
    a = round(on * 100, 1)
    b = round(on * 100 + 7, 1)
    return (
        f"@keyframes {name}{{0%,{a}%{{opacity:{low:g}}}{b}%,90%{{opacity:1}}97%,100%{{opacity:{low:g}}}}}"
        f".{name}{{animation:{name} {LOOP}s linear infinite}}"
    )


def pipeline() -> str:
    W, H = 1200, 704
    r = RUN["hero"]
    b: list[str] = []
    st: list[str] = []

    def block(x, y, w, h, title, lines, cls, accent=False):
        g = [rect(x, y, w, h, "none", f' rx="4" stroke="{PAPER}" stroke-width="2"')]
        if accent:
            g.append(notch(x, y, 22, "tl"))
        g.append(text(x + 24, y + 40, title, 24, PAPER, "700"))
        for i, ln in enumerate(lines):
            g.append(text(x + 24, y + 74 + i * 28, ln, 20, INK_MUTED))
        return f'<g class="{cls}">{"".join(g)}</g>'

    def arrow(x1, y1, x2, y2):
        return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2 - 10}" stroke="{INK_MUTED}" stroke-width="2"/>'
                + poly([(x2 - 7, y2 - 12), (x2 + 7, y2 - 12), (x2, y2)], INK_MUTED))

    # side labels: the real order of the orchestrator
    side = [(92, "in"), (238, "tier 1"), (408, "tier 2"), (572, "score"), (670, "file")]
    for y, s in side:
        b.append(text(48, y, s, 20, INK_MUTED, "600", MONO))

    # transfer
    b.append(f'<g class="k0">{rect(170, 58, 982, 54, "none", f" rx=\"4\" stroke=\"{INK_RULE}\" stroke-width=\"2\"")}'
             + text(196, 93, f"{r['src']} → {r['dst']}   ₹{r['amount']}", 22, PAPER, "600", MONO)
             + text(1128, 93, "OrchestratorAgent.analyze()", 20, INK_MUTED, family=MONO, anchor="end")
             + "</g>")
    b.append(arrow(661, 112, 661, 158))

    # tier 1 and tier 2, two agents each, run with asyncio.gather
    b.append(block(170, 160, 476, 140, f"RAWAgent  {r['RAW']}", ["6 rules, R001 to R006: watchlist, velocity,", "amount, round sums, missing UPI, note"], "k1", True))
    b.append(block(676, 160, 476, 140, f"NLPAgent  {r['NLP']}", ["10-term risk lexicon on the note,", "plus local Ollama (phi3.5) if running"], "k1", True))
    b.append(arrow(661, 300, 661, 328))
    b.append(block(170, 330, 476, 140, f"MLAgent  {r['ML']}", ["XGBoost on amount, 1 h velocity,", "UPI present, note signal"], "k2", True))
    b.append(block(676, 330, 476, 140, f"GraphAgent  {r['Graph']}", ["path to flagged accounts, centrality,", "TrustRank, +15 inside a money loop"], "k2", True))
    b.append(arrow(661, 470, 661, 498))

    # consensus ruler 0..100: the verdict zone the score lands in fills in
    x0, x1, ry = 170, 1152, 566
    span = x1 - x0
    score = float(r["score"])
    zones = [(0, 30, "ALLOW", "< 30"), (30, 60, "REVIEW", "30 to 60"), (60, 100, "ESCALATE", "60+")]
    z, hit = [], []
    for lo, hi, name, rng in zones:
        zx = x0 + span * lo / 100
        zw = span * (hi - lo) / 100 - 4
        z.append(rect(zx, ry - 20, zw, 40, "none", f' rx="3" stroke="{INK_RULE}" stroke-width="2"'))
        z.append(text(zx + 16, ry + 7, name, 20, INK_MUTED, "600", MONO))
        z.append(text(zx + zw - 14, ry + 7, rng, 18, INK_MUTED, family=MONO, anchor="end"))
        if lo <= score < hi or (hi == 100 and score >= 100):
            hit.append(rect(zx, ry - 20, zw, 40, PAPER, ' rx="3"'))
            hit.append(text(zx + 16, ry + 7, name, 20, INK, "700", MONO))
            hit.append(text(zx + zw - 14, ry + 7, rng, 18, INK, family=MONO, anchor="end"))
    b.append("".join(z))
    b.append(f'<g class="k3">{"".join(hit)}</g>')
    mx = x0 + span * score / 100
    b.append(f'<g class="mk"><g transform="translate({mx:.1f} 0)">'
             + poly([(-9, ry - 44), (9, ry - 44), (0, ry - 28)], VIOLET)
             + text(14, ry - 30, f"{r['score']}", 22, PAPER, "700", MONO)
             + "</g></g>")
    b.append(text(170, ry + 52, "RAW, ML or Graph BLOCK \u2192 BLOCK", 20, INK_MUTED, family=MONO))
    b.append(text(x1, ry + 52, "0.35 RAW + 0.30 ML + 0.35 Graph", 20, PAPER, "600", MONO, "end"))

    # file: SAR + SQLite
    b.append(f'<g class="k4">'
             + rect(170, 636, 982, 54, "none", f' rx="4" stroke="{PAPER}" stroke-width="2"')
             + notch(170, 636, 22, "tl")
             + text(196, 671, "SARAgent drafts the report", 22, PAPER, "700")
             + text(1128, 671, "SQLite: the run and 5 agent decisions", 20, INK_MUTED, family=MONO, anchor="end")
             + "</g>")

    # token that carries the transfer down the stages
    st.append(
        "@keyframes tok{0%,3%{opacity:0;transform:translate(0,0)}"
        "5%{opacity:1;transform:translate(0,0)}12%{opacity:1;transform:translate(0,56px)}"
        "14%,21%{opacity:0;transform:translate(0,196px)}23%{opacity:1;transform:translate(0,196px)}"
        "29%{opacity:1;transform:translate(0,226px)}31%,100%{opacity:0;transform:translate(0,226px)}}"
        f".tok{{animation:tok {LOOP}s linear infinite}}"
    )
    b.append(f'<g class="tok" opacity="0">{rect(651, 104, 20, 20, VIOLET)}</g>')
    st.append(lit_keyframes("k1", 0.13))
    st.append(lit_keyframes("k2", 0.30))
    shift = f"{mx - x0:.0f}"
    st.append(
        f"@keyframes mk{{0%,39%{{opacity:0;transform:translateX(-{shift}px)}}"
        f"41%{{opacity:1;transform:translateX(-{shift}px)}}"
        f"50%,90%{{opacity:1;transform:translateX(0)}}97%,100%{{opacity:0;transform:translateX(0)}}}}"
        f".mk{{animation:mk {LOOP}s cubic-bezier(.2,.7,.3,1) infinite}}"
    )
    st.append(lit_keyframes("k3", 0.47, 0))
    st.append(lit_keyframes("k4", 0.52))
    st.append("@media (prefers-reduced-motion: reduce){*{animation:none !important}}")
    body = f'<g transform="translate(0 -16)">{"".join(b)}</g>'
    return svg(W, H, "How crypt.ml scores one transfer",
               "A transfer enters. RAWAgent and NLPAgent form tier 1, then MLAgent and GraphAgent form tier 2. "
               "Their scores combine as 0.35 RAW plus 0.30 ML plus 0.35 Graph on a 0 to 100 scale: below 30 is "
               "ALLOW, 30 to 60 is REVIEW, 60 and above is ESCALATE, and a BLOCK from RAW, ML or Graph blocks. SARAgent then "
               "drafts the report, and the run and its five agent decisions are written to SQLite.",
               body, INK, "".join(st), stroke=INK_RULE)


# ---------------------------------------------------------------- money loop (animated)
def loop_board() -> str:
    W, H = 1200, 470
    g = RUN["loop"]
    b: list[str] = []
    st: list[str] = []
    nodes = {"acct_A": (150, 120), "acct_B": (520, 120), "acct_C": (335, 380)}
    edges = [("acct_A", "acct_B", g["ab"], (335, 98)), ("acct_B", "acct_C", g["bc"], (520, 266)),
             ("acct_C", "acct_A", g["ca"], (150, 266))]
    # the loop trace, drawn under the edges
    pts = [nodes["acct_C"], nodes["acct_A"], nodes["acct_B"], nodes["acct_C"]]
    d = "M" + " L".join(f"{x} {y}" for x, y in pts)
    b.append(f'<path class="trace" d="{d}" fill="none" stroke="{VIOLET}" stroke-width="16" '
             f'stroke-linejoin="round"/>')
    # straight edges with arrowheads that stop at the node square
    for a, c, amt, (lx, ly) in edges:
        (ax, ay), (cx, cy) = nodes[a], nodes[c]
        dx, dy = cx - ax, cy - ay
        ln = (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / ln, dy / ln
        sx, sy = ax + ux * 34, ay + uy * 34
        ex, ey = cx - ux * 40, cy - uy * 40
        b.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex - ux * 12:.1f}" y2="{ey - uy * 12:.1f}" '
                 f'stroke="{INK}" stroke-width="3"/>')
        px, py = -uy, ux
        b.append(poly([(ex, ey), (ex - ux * 16 + px * 8, ey - uy * 16 + py * 8),
                       (ex - ux * 16 - px * 8, ey - uy * 16 - py * 8)], INK))
        b.append(text(lx, ly, f"\u20b9{amt}", 20, INK, "600", MONO, "middle"))
    for name, (x, y) in nodes.items():
        hit = name == "acct_C"
        b.append(rect(x - 26, y - 26, 52, 52, INK, ' rx="3"'))
        if hit:  # turns red when the loop closes
            red = rect(x - 26, y - 26, 52, 52, RED, ' rx="3"')
            b.append(f'<g class="hit">{red}</g>')
        b.append(notch(x - 26, y - 26, 18, "tl"))
        ty = y - 42 if y < 200 else y + 56
        b.append(text(x, ty, name, 22, INK, "700", MONO, "middle"))

    # GraphAgent score for acct_C, as returned by the run
    x0, x1 = 680, 1140
    b.append(text(x0, 92, "GraphAgent on acct_C", 26, INK, "700"))
    b.append(text(x0, 124, "once acct_C \u2192 acct_A closes the loop", 20, GRAPHITE))
    rows = [("path to flagged  \u00d7 50", g["path"]), ("centrality       \u00d7 30", g["cent"]),
            ("TrustRank        \u00d7 20", g["trust"])]
    y = 178
    for label, val in rows:
        b.append(text(x0, y, label, 20, INK, family=MONO, extra=' xml:space="preserve"'))
        b.append(text(x1, y, val, 20, INK, "600", MONO, "end"))
        b.append(f'<line x1="{x0}" y1="{y + 16}" x2="{x1}" y2="{y + 16}" stroke="{RULE}" stroke-width="2"/>')
        y += 50
    b.append(f'<g class="hit">{text(x0, y, "inside a money loop", 20, RED, "700", MONO)}'
             f'{text(x1, y, "+15.00", 20, RED, "700", MONO, "end")}</g>')
    b.append(f'<line x1="{x0}" y1="{y + 16}" x2="{x1}" y2="{y + 16}" stroke="{INK}" stroke-width="2"/>')
    y += 56
    b.append(f'<g class="hit">{text(x0, y, "graph score", 22, INK, "700", MONO)}'
             f'{text(x1, y, g["score"], 26, INK, "700", MONO, "end")}</g>')

    st.append(
        "@keyframes trace{0%,8%{stroke-dashoffset:1000}42%,90%{stroke-dashoffset:0}"
        "97%,100%{stroke-dashoffset:1000}}"
        ".trace{stroke-dasharray:1000;animation:trace 6s cubic-bezier(.4,0,.2,1) infinite}"
        "@keyframes hit{0%,42%{opacity:0}50%,90%{opacity:1}97%,100%{opacity:0}}"
        ".hit{animation:hit 6s linear infinite}"
        "@media (prefers-reduced-motion: reduce){*{animation:none !important}}"
    )
    return svg(W, H, "A money loop raises the graph score",
               "Three transfers: acct_A to acct_B, acct_B to acct_C, acct_C to acct_A. The third one closes a loop. "
               "GraphAgent finds the cycle with NetworkX simple_cycles and adds 15 points to acct_C's graph score, "
               "on top of path distance to flagged accounts, eigenvector centrality and TrustRank.",
               "".join(b), PAPER, "".join(st), stroke=RULE)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("hero", hero), ("pipeline", pipeline), ("money-loop", loop_board)):
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", OUT / f"{name}.svg")


if __name__ == "__main__":
    main()
