"""Academic conference poster — flowing columns, not a grid of slides.

    python poster/build_poster_v3.py            # A1 (594 x 841 mm)
    python poster/build_poster_v3.py --size A0

Structure follows the standard sequence: problem statement, related work,
training objective, architecture, experiments, results, conclusion.

Styling choices that keep it reading as a poster rather than a deck:
numbered section headings over a full-width rule, continuous body prose rather
than one card per thought, booktabs-style tables with horizontal rules only,
and tinted panels reserved for the two statements that must land.

Numbers come from report/data.py.
"""

from __future__ import annotations

import argparse
import os
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as pdfcanvas
from reportlab.platypus import Image, Paragraph, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "report"))
import data as D                 # noqa: E402
import figures_v2 as FV          # noqa: E402

SIZES = {"A1": (594 * mm, 841 * mm), "A0": (841 * mm, 1189 * mm)}

INK = colors.HexColor("#1A1A1A")
NAVY = colors.HexColor("#15375B")
ACCENT = colors.HexColor("#B4451F")
TEAL = colors.HexColor("#0E7C66")
MUTED = colors.HexColor("#5A6B78")
RULE = colors.HexColor("#1A1A1A")
HAIR = colors.HexColor("#BCC7D1")
EQBG = colors.HexColor("#F2F5F8")
HLBG = colors.HexColor("#EDF4F1")
HLLN = colors.HexColor("#BBD8CD")
WARNBG = colors.HexColor("#FBF3E7")
WARNLN = colors.HexColor("#E7D5B6")
GOOD = colors.HexColor("#12694A")
BAD = colors.HexColor("#A4381B")


def register_fonts():
    import matplotlib
    base = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
    faces = {"S": "DejaVuSerif.ttf", "S-B": "DejaVuSerif-Bold.ttf",
             "S-I": "DejaVuSerif-Italic.ttf",
             "N": "DejaVuSans.ttf", "N-B": "DejaVuSans-Bold.ttf",
             "N-I": "DejaVuSans-Oblique.ttf", "M": "DejaVuSansMono.ttf"}
    for n, f in faces.items():
        p = os.path.join(base, f)
        if os.path.exists(p):
            pdfmetrics.registerFont(TTFont(n, p))
    pdfmetrics.registerFontFamily("N", normal="N", bold="N-B", italic="N-I")
    pdfmetrics.registerFontFamily("S", normal="S", bold="S-B", italic="S-I")


register_fonts()
_S: list = []


def st(**kw):
    base = dict(name=f"v3_{len(_S)}", fontName="N", fontSize=21, leading=28.5,
                textColor=INK, alignment=TA_JUSTIFY)
    base.update(kw)
    s = ParagraphStyle(**base)
    _S.append(s)
    return s


S_TITLE = st(fontName="S-B", fontSize=52, leading=60, alignment=TA_CENTER, textColor=NAVY)
S_SUBT = st(fontName="S-I", fontSize=24, leading=32, alignment=TA_CENTER, textColor=MUTED)
S_AUTH = st(fontSize=22, leading=29, alignment=TA_CENTER)
S_AFF = st(fontSize=19, leading=25, alignment=TA_CENTER, textColor=MUTED)
S_SEC = st(fontName="S-B", fontSize=31, leading=38, alignment=TA_LEFT, textColor=NAVY)
S_BODY = st()
S_LEAD = st(fontName="N-B")
S_SMALL = st(fontSize=18, leading=24, textColor=MUTED)
S_CAP = st(fontName="N-I", fontSize=18, leading=24, textColor=MUTED, alignment=TA_CENTER)
S_EQ = st(fontName="M", fontSize=19, leading=26, alignment=TA_LEFT)
S_TH = st(fontName="N-B", fontSize=18, leading=23, alignment=TA_CENTER)
S_TD = st(fontSize=18.5, leading=24, alignment=TA_CENTER)
S_TDL = st(fontSize=18.5, leading=24, alignment=TA_LEFT)


def Pg(t, s=S_BODY):
    return Paragraph(t, s)


S_BUL = st(alignment=TA_LEFT, leftIndent=16, bulletIndent=0, firstLineIndent=-16)


def Bul(items, s=None):
    return [Paragraph(f"•&nbsp;&nbsp;{t}", s or S_BUL) for t in items]


def Eq(lines, w):
    rows = [[Paragraph(ln.replace(" ", "&nbsp;") or "&nbsp;", S_EQ)] for ln in lines]
    t = Table(rows, colWidths=[w])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), EQBG),
        ("LEFTPADDING", (0, 0), (-1, -1), 16), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def Book(header, rows, widths, foot=None):
    """Booktabs-style: horizontal rules only, no grid. Reads as a paper table."""
    data = [[Paragraph(h, S_TH) for h in header]]
    for r in rows:
        data.append([Paragraph(str(c), S_TDL if i == 0 else S_TD)
                     for i, c in enumerate(r)])
    t = Table(data, colWidths=widths)
    style = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEABOVE", (0, 0), (-1, 0), 1.9, RULE),
        ("LINEBELOW", (0, 0), (-1, 0), 0.9, RULE),
        ("LINEBELOW", (0, -1), (-1, -1), 1.9, RULE),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    if foot is not None:
        style.append(("LINEABOVE", (0, foot), (-1, foot), 0.7, HAIR))
    t.setStyle(TableStyle(style))
    return t


def Panel(items, w, kind="hl"):
    bg, ln = {"hl": (HLBG, HLLN), "warn": (WARNBG, WARNLN)}[kind]
    t = Table([[items]], colWidths=[w])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEABOVE", (0, 0), (-1, 0), 1.6, ln),
        ("LINEBELOW", (0, 0), (-1, -1), 1.6, ln),
        ("LEFTPADDING", (0, 0), (-1, -1), 16), ("RIGHTPADDING", (0, 0), (-1, -1), 16),
        ("TOPPADDING", (0, 0), (-1, -1), 13), ("BOTTOMPADDING", (0, 0), (-1, -1), 11),
    ]))
    return t


def Img(path, width):
    from PIL import Image as PILImage
    with PILImage.open(path) as im:
        w, h = im.size
    return Image(path, width=width, height=width * h / w)


class Col:
    """Flowing cursor: sections run on, separated by rules, not boxed."""

    def __init__(self, c, x, top, w, bottom):
        self.c, self.x, self.y, self.w, self.bottom = c, x, top, w, bottom

    def room(self):
        return self.y - self.bottom

    def gap(self, h):
        self.y -= h

    def flow(self, fl, gap=10):
        _, h = fl.wrapOn(self.c, self.w, 10000)
        fl.drawOn(self.c, self.x, self.y - h)
        self.y -= h + gap

    def section(self, num, title, gap_before=20):
        self.y -= gap_before
        p = Pg(f'<font color="#{ACCENT.hexval()[2:]}">{num}</font>&nbsp;&nbsp;{title}',
               S_SEC)
        _, h = p.wrapOn(self.c, self.w, 10000)
        p.drawOn(self.c, self.x, self.y - h)
        self.y -= h + 5
        self.c.setStrokeColor(RULE)
        self.c.setLineWidth(1.7)
        self.c.line(self.x, self.y, self.x + self.w, self.y)
        self.y -= 13


def build(out_path, size="A1"):
    PW, PH = SIZES[size]
    W, H = SIZES["A1"]
    figs = FV.build(os.path.join(HERE, "_figs_v2"))
    import figures_deck as FD
    dfigs = FD.build(os.path.join(HERE, "..", "report", "_figs_deck"))
    A = os.path.join(HERE, "assets")

    c = pdfcanvas.Canvas(out_path, pagesize=(PW, PH))
    c.setTitle("Extending PARCO — SRP Group 9")
    c.setAuthor("SRP Group 9, Universität Hildesheim")
    if size != "A1":
        c.scale(PW / W, PH / H)

    M = 20 * mm
    inner = W - 2 * M

    # ------------------------------------------------------------- title
    y = H - 16 * mm
    for p, g in ((Pg("Extending PARCO", S_TITLE), 4 * mm),
                 (Pg("Does parallel decoding cost solution quality? "
                     "Controlled experiments on min-max HCVRP", S_SUBT), 7 * mm),
                 (Pg("Akshai Athota &nbsp;·&nbsp; Charitha Yetukuri &nbsp;·&nbsp; "
                     "Nitin Sharma &nbsp;·&nbsp; Shehroz Khan &nbsp;·&nbsp; "
                     "Mina George Soliman Hanna", S_AUTH), 3 * mm),
                 (Pg("Student Research Project · Group 9 · Universität Hildesheim",
                     S_AFF), 6 * mm)):
        _, h = p.wrapOn(c, inner, 10000)
        p.drawOn(c, M, y - h)
        y -= h + g
    c.setStrokeColor(RULE)
    c.setLineWidth(2.6)
    c.line(M, y, W - M, y)
    y -= 8 * mm

    GUT = 13 * mm
    cw = (inner - 2 * GUT) / 3
    c1 = Col(c, M, y, cw, 20 * mm)
    c2 = Col(c, M + cw + GUT, y, cw, 20 * mm)
    c3 = Col(c, M + 2 * (cw + GUT), y, cw, 20 * mm)

    # ====================================================== COLUMN 1 =====
    c1.section("1", "Problem statement", gap_before=0)
    c1.flow(Eq(["minimise   max   L_m / f_m",
                "            m"], cw))
    c1.flow(Pg("<b>M</b> vehicles, <b>N</b> customers, one depot. Each vehicle has its "
               "own capacity and its own speed."), gap=5)
    for b in Bul([
        "<b>min-max, not min-sum</b>: we minimise when the <i>last</i> van finishes",
        "so the problem is about <b>balance</b>, not total distance",
        "the reported cost is decided by a <b>single vehicle</b>",
    ]):
        c1.flow(b, gap=4)
    c1.gap(7)
    c1.flow(Book(["Quantity", "Range"],
                 [["Customers N", "U(60, 100)"],
                  ["Vehicles M", "U(3, 7)"],
                  ["Demand", "integers 1 … 9"],
                  ["Capacity, speed", "U(20, 41),  U(0.5, 1.0)"]],
                 [cw * .42, cw * .58]))
    c1.flow(Panel(Pg("PARCO lets all M vehicles choose at once and repairs collisions "
                     "with a fixed rule. <b>It measures the speed this buys, never the "
                     "quality it costs.</b>", S_BODY), cw, "warn"))

    c1.section("2", "Related work")
    c1.flow(Book(["Method", "Decoding", "Relation"],
                 [["AM, POMO", "one tour, min-sum", "different objective"],
                  ["2D-Ptr", "one vehicle at a time", "same instance setup"],
                  ["PARCO", "all M per pass + priority rule", "our baseline"],
                  ["MACSIM", "masked assignment, wait token", "concurrent work"]],
                 [cw * .20, cw * .44, cw * .36]))
    c1.flow(Pg("MACSIM reaches collision-free masking independently. Our contribution "
               "is the <b>controlled measurement</b> of the spectrum between sequential "
               "and joint decoding, and the budget-fairness analysis."))

    c1.section("3", "Training objective")
    c1.flow(Pg("REINFORCE with a shared baseline over SymNCO-augmented rollouts. "
               "<b>ã</b> are the proposed actions, <b>ψ</b> the conflict handler.",
               S_BODY), gap=5)
    c1.flow(Eq(["∇J = E [ (R(ψ(ã)) − b)",
                "            × Σ_t ∇ log π(ã_t | s_t) ]"], cw))
    for b in Bul([
        "Reward uses ψ(ã) but the gradient uses ã — this looks like bias",
        "<b>It is not.</b> ψ is a fixed deterministic map, so the score-function "
        "identity holds. Verified to 6.9×10⁻¹⁷",
        "The biased option is the <i>other</i> one: dropping overruled agents",
    ]):
        c1.flow(b, gap=4)
    c1.gap(7)
    c1.flow(Panel(Pg("The real defect is <b>variance</b>: ψ is many-to-one, so different "
                     "proposals earn identical reward but different gradients. Avoidable "
                     "share <b>0 / 11.0 / 24.5%</b> at M = 2 / 3 / 4. Masking makes ψ "
                     "the identity.", S_BODY), cw))

    # ====================================================== COLUMN 2 =====
    c2.section("4", "Architecture and conditioning", gap_before=0)
    c2.flow(Img(os.path.join(A, "architecture.jpg"), cw))
    c2.flow(Pg("Encoder runs once; the decoder loops with the environment.", S_CAP),
            gap=8)
    for b in Bul([
        "The encoder reads only <b>static</b> features, so re-running it mid-episode "
        "is a provable no-op",
        "Logits are <b>[B, M, M+N]</b>: the depot is replicated per agent, or no van "
        "could return home or stay put",
        "<b>PARCO conditions every agent on the same pre-pass state</b>, so agents "
        "2…M act on stale information",
        "We commit <b>k</b> pairs per pass, masking the chosen row and column after "
        "each pick",
    ]):
        c2.flow(b, gap=4)
    c2.gap(8)
    c2.flow(Img(figs["decoding"], cw))
    c2.flow(Pg("One decoder step. Top: PARCO — van 2 collides, is overruled and stays "
               "put, yet its gradient still credits the move. Bottom: masking makes the "
               "collision impossible.", S_CAP), gap=8)
    c2.flow(Panel(Pg("k = 1 is fully sequential, k = M one-shot joint. The k picks reuse "
                     "the <b>same</b> logits tensor, so a pass costs one decoder forward "
                     "at any k — which makes decoder passes a fair unit of compute.",
                     S_BODY), cw))

    c2.section("5", "Experiments")
    c2.flow(Book(["#", "Experiment", "What it answers"],
                 [["E1", "The parameter k, 1 … M", "cost of parallelism"],
                  ["E2", "φ(z) = g·tanh(z/τ)", "is the inherited clip helping?"],
                  ["E3", "Equal pass budget", "is the gain bought?"],
                  ["E4", "Homogeneous CVRP", "does this need heterogeneity?"]],
                 [cw * .10, cw * .42, cw * .48]))
    c2.flow(Book(["Setting", "Ours", "Paper"],
                 [["Epochs", "100", "100"],
                  ["Instances / epoch", "100 000", "400 000"],
                  ["GPUs", "6 (every run)", "8"],
                  ["Effective batch", "768", "512"]],
                 [cw * .44, cw * .31, cw * .25]))
    for b in Bul([
        "12 test sets, N ∈ {40…100} × M ∈ {3,5,7}, 1 280 instances each, greedy",
        "Gaps measured against <b>our own</b> PARCO on the same recipe, not the paper",
        "Pipeline check: the released checkpoint reproduces 10.98 as <b>10.977</b>",
    ]):
        c2.flow(b, gap=4)

    # ====================================================== COLUMN 3 =====
    c3.section("6", "Results", gap_before=0)
    rows = []
    for lab, d in (("Parallel PARCO", D.CONTROL), ("k = 1", D.K_TRAINED[1]),
                   ("k = 2", D.K_TRAINED[2]), ("k = 4", D.K_TRAINED[4]),
                   ("k = 7", D.K_TRAINED[7])):
        if d is D.CONTROL:
            g, w = "—", "—"
        else:
            v = D.gap(d)
            col = GOOD if v < 0 else BAD
            g = f'<font color="#{col.hexval()[2:]}"><b>{v:+.2f}</b></font>'
            w = f"{D.wins(d)}/12"
        rows.append([lab, f"{D.mean_cost(d):.4f}", g, w, f"{D.mean_steps(d):.1f}"])
    c3.flow(Book(["Method", "Cost", "Gap %", "Wins", "Passes"], rows,
                 [cw * .27, cw * .20, cw * .20, cw * .16, cw * .17], foot=1))
    c3.flow(Img(figs["pareto"], cw))
    c3.flow(Pg("Parallel PARCO lies inside the shaded region: slower <i>and</i> worse "
               "than k = 2.", S_CAP), gap=8)
    c3.flow(Panel(Pg("<b>k = 2 dominates:</b> better on all 12 sets, 34% fewer decoder "
                     "passes, 16% less training time — better on every axis at once.",
                     S_BODY), cw))
    c3.flow(Img(dfigs["parallelism"], cw))
    c3.flow(Pg("Both schemes may commit M agents per pass; only one does.", S_CAP),
            gap=8)
    for b in Bul([
        "<b>Scales with fleet size</b>: −3.0% at M = 3 rising to −6.2% at M = 7",
        "<b>E2.</b> The textbook clip has gain 1 where PARCO's has 10. <b>−0.93% on "
        "12/12</b>, reversing our own earlier confounded result",
        "<b>E3.</b> At <b>32×</b> the budget PARCO still never reaches one greedy "
        "k = 1 rollout",
        "<b>E4.</b> CVRP transfers unchanged, so heterogeneity is not required",
    ]):
        c3.flow(b, gap=4)

    c3.section("7", "Conclusion")
    c3.flow(Panel(Pg("<b>The conflict handler costs twice.</b> It loses solution "
                     "quality, and it discards most of the parallelism it exists to "
                     "provide.", S_BODY), cw))
    for b in Bul([
        "Committing <b>two</b> agents per pass beats PARCO on every test set while "
        "using less compute",
        "The gain grows with fleet size",
        "Not bought with compute: 32× the budget does not close it",
    ]):
        c3.flow(b, gap=4)
    c3.gap(7)
    c3.flow(Pg("<b>Limitations.</b> One seed per configuration; budget spent only via "
               "temperature-1 sampling; training and decoding effects not yet separated. "
               "Two further ideas exceeded the 72-hour job limit.", S_SMALL))
    c3.flow(Pg("<b>Next.</b> Decoding-only k sweep; a learned conflict handler; a "
               "permutation-invariant likelihood for k > 1; OMDCPDP and FFSP.", S_SMALL))

    # ------------------------------------------------------------ footer
    c.setStrokeColor(HAIR)
    c.setLineWidth(1.0)
    c.line(M, 15 * mm, W - M, 15 * mm)
    c.setFillColor(MUTED)
    c.setFont("N", 16)
    c.drawString(M, 9.5 * mm, "Base work: Berto et al., PARCO, NeurIPS 2025")
    c.drawRightString(W - M, 9.5 * mm,
                      "Code, report and interactive simulator:  github.com/Akshai-Athota/parco")

    c.showPage()
    c.save()
    return out_path, (c1.room() / mm, c2.room() / mm, c3.room() / mm)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", choices=list(SIZES), default="A1")
    ap.add_argument("--out", default=None)
    o = ap.parse_args()
    out = o.out or os.path.join(HERE, f"PARCO_SRP_Poster_v3_{o.size}.pdf")
    path, room = build(out, o.size)
    print(f"wrote {path}  ({os.path.getsize(path)//1024} KB)")
    print("remaining room (mm): " + ", ".join(f"{r:.0f}" for r in room))
