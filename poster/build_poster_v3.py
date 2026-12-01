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
    base = dict(name=f"v3_{len(_S)}", fontName="N", fontSize=17.5, leading=23.5,
                textColor=INK, alignment=TA_JUSTIFY)
    base.update(kw)
    s = ParagraphStyle(**base)
    _S.append(s)
    return s


S_TITLE = st(fontName="S-B", fontSize=52, leading=60, alignment=TA_CENTER, textColor=NAVY)
S_SUBT = st(fontName="S-I", fontSize=24, leading=32, alignment=TA_CENTER, textColor=MUTED)
S_AUTH = st(fontSize=22, leading=29, alignment=TA_CENTER)
S_AFF = st(fontSize=19, leading=25, alignment=TA_CENTER, textColor=MUTED)
S_SEC = st(fontName="S-B", fontSize=26, leading=32, alignment=TA_LEFT, textColor=NAVY)
S_BODY = st()
S_LEAD = st(fontName="N-B")
S_SMALL = st(fontSize=15.5, leading=20.5, textColor=MUTED)
S_CAP = st(fontName="N-I", fontSize=15.5, leading=20.5, textColor=MUTED, alignment=TA_CENTER)
S_EQ = st(fontName="M", fontSize=16, leading=22.5, alignment=TA_LEFT)
S_TH = st(fontName="N-B", fontSize=15.5, leading=20, alignment=TA_CENTER)
S_TD = st(fontSize=16, leading=21, alignment=TA_CENTER)
S_TDL = st(fontSize=16, leading=21, alignment=TA_LEFT)


def Pg(t, s=S_BODY):
    return Paragraph(t, s)


def Bul(items, s=S_BODY):
    return [Paragraph(f"—&nbsp;&nbsp;{t}", s) for t in items]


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

    def flow(self, fl, gap=7):
        _, h = fl.wrapOn(self.c, self.w, 10000)
        fl.drawOn(self.c, self.x, self.y - h)
        self.y -= h + gap

    def section(self, num, title, gap_before=13):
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
    c1.flow(Pg("A fleet of <b>M</b> vehicles serves <b>N</b> customers from a single "
               "depot. The fleet is <i>heterogeneous</i>: each vehicle has its own "
               "capacity and its own speed. Every customer is visited exactly once; a "
               "vehicle that exhausts its capacity returns to the depot and reloads."))
    c1.flow(Eq(["minimise   max   L_m / f_m",
                "            m",
                "",
                "L_m  distance driven by vehicle m",
                "f_m  its speed  →  L_m/f_m = finish time"], cw))
    c1.flow(Pg("The objective is <b>min-max</b>, not min-sum: we minimise the moment "
               "the <i>last</i> vehicle finishes. The problem is therefore about "
               "<b>balance</b> — an idle van beside an overloaded one scores badly even "
               "when total distance is small — and the reported cost is decided by a "
               "single vehicle."))
    c1.flow(Book(["Quantity", "Range"],
                 [["Customers N", "U(60, 100) in training"],
                  ["Vehicles M", "U(3, 7)"],
                  ["Demand", "integers 1 … 9"],
                  ["Capacity, speed", "U(20, 41),  U(0.5, 1.0)"]],
                 [cw * .40, cw * .60]))
    c1.flow(Panel(Pg("PARCO accelerates this by letting all M vehicles choose at the "
                     "same decoder step and repairing the resulting collisions with a "
                     "fixed priority rule. <b>The paper measures the speed this buys, "
                     "never the solution quality it costs.</b>", S_BODY), cw, "warn"))

    c1.section("2", "Related work")
    c1.flow(Pg("<b>Single-agent construction.</b> The Attention Model (Kool et al., "
               "2019) and POMO (Kwon et al., 2020) build one tour autoregressively and "
               "minimise total distance. They are not comparable with a min-max "
               "objective over M routes.", S_BODY))
    c1.flow(Pg("<b>Heterogeneous fleets.</b> 2D-Ptr introduces the capacity and speed "
               "ranges used here, decoding one vehicle at a time. <b>PARCO</b> (Berto "
               "et al., NeurIPS 2025) is the basis of this work: communication layers, "
               "a multiple pointer mechanism and a priority-based conflict handler let "
               "all agents act in one decoder pass."))
    c1.flow(Pg("<b>MACSIM</b> (ICLR 2026) independently adopts collision-free masked "
               "assignment and an explicit wait action on the same benchmarks, with a "
               "permutation-invariant set loss. Our contribution is therefore not "
               "priority on masking, but the <b>controlled measurement</b> of the "
               "spectrum between sequential and joint decoding, and the budget-fairness "
               "analysis."))

    c1.section("3", "Training objective")
    c1.flow(Pg("REINFORCE with a shared baseline: several SymNCO-augmented copies of "
               "each instance are rolled out and their mean reward serves as the "
               "baseline, so no critic is required."))
    c1.flow(Eq(["J(θ)  = E   [ R(ψ(ã)) ]",
                "         ã~π",
                "",
                "∇J(θ) = E [ (R(ψ(ã)) − b) Σ ∇ log π(ã_t|s_t) ]",
                "                           t"], cw))
    c1.flow(Pg("<b>ã</b> are the <i>proposed</i> actions and <b>ψ</b> the conflict "
               "handler mapping them to those actually executed. Reward is computed on "
               "ψ(ã) while the gradient is taken on ã — which looks like bias."))
    c1.flow(Panel(Pg("<b>It is not biased.</b> Only ã is random; ψ and the "
                     "environment are fixed deterministic maps, so R∘ψ is a fixed "
                     "function of the proposals and the score-function identity applies "
                     "unchanged — verified numerically to 6.9×10⁻¹⁷. The biased option "
                     "is the <i>other</i> one: dropping overruled agents from the loss.",
                     S_BODY), cw))
    c1.flow(Pg("The real defect is <b>variance</b>. Because ψ is many-to-one, different "
               "proposals collapse to the same executed plan and earn identical reward "
               "while receiving different gradients. The avoidable share is 0% at "
               "M = 2, 11.0% at M = 3 and 24.5% at M = 4. Masking removes it at source: "
               "if collisions cannot occur, ψ is the identity."))

    # ====================================================== COLUMN 2 =====
    c2.section("4", "Architecture and conditioning", gap_before=0)
    c2.flow(Img(os.path.join(A, "architecture.jpg"), cw))
    c2.flow(Pg("Encoder runs once; the decoder loops with the environment until every "
               "customer is served.", S_CAP), gap=6)
    c2.flow(Pg("The encoder reads only <b>static</b> features — coordinates, demands, "
               "capacities, speeds. It never sees a vehicle's current position, so "
               "re-running it mid-episode is a provable no-op. Decoder-only sequential "
               "decoding therefore loses nothing."))
    c2.flow(Pg("One pass produces logits of shape <b>[B, M, M+N]</b>. The action space "
               "is M+N rather than N because the depot is replicated once per agent: "
               "without private depot copies the first van home would mark the depot "
               "visited for everyone, and no agent could express “stay”."))
    c2.flow(Pg("<b>What each decision is conditioned on</b> is the crux of this work. "
               "In PARCO all M agents read one logits tensor computed <i>before any of "
               "them moved</i>, so agents 2…M act on stale information and may collide. "
               "We instead commit <b>k</b> pairs per pass, masking the chosen agent's "
               "row and the chosen node's column after each pick."))
    c2.flow(Img(figs["decoding"], cw))
    c2.flow(Pg("One decoder step. Top: PARCO — van 2 collides, is overruled, stays put, "
               "yet its gradient still credits the move. Bottom: ours — masking makes a "
               "collision impossible.", S_CAP), gap=6)
    c2.flow(Pg("k = 1 conditions every decision on all previous ones; k = M assigns the "
               "whole fleet from a single tensor. Collisions are impossible at every k, "
               "so the conflict handler never runs. Crucially the k picks reuse the "
               "<i>same</i> logits tensor, so one pass costs one decoder forward "
               "whatever k is — which makes decoder passes a fair unit of compute."))

    c2.section("5", "Experiments")
    c2.flow(Pg("All six finished runs share one recipe: 6 GPUs, effective batch 768, "
               "Adam 1e-4, 100 epochs, 100k instances per epoch. Evaluation uses 12 test "
               "sets, N ∈ {40,60,80,100} × M ∈ {3,5,7}, 1 280 instances each, greedy "
               "decoding. Every gap is measured against a PARCO we trained ourselves "
               "under the identical recipe, not against the published number."))
    c2.flow(Pg("<b>Pipeline validation.</b> The paper reports 10.98 at N = 100, M = 3; "
               "running the authors' released checkpoint through our evaluation code "
               "gives 10.977.", S_SMALL))
    c2.flow(Book(["#", "Experiment", "What it answers"],
                 [["E1", "The parameter k, 1 … M", "cost of parallelism"],
                  ["E2", "φ(z) = g·tanh(z/τ)", "is the inherited clip helping?"],
                  ["E3", "Equal pass budget", "is the gain bought?"],
                  ["E4", "Homogeneous CVRP", "does this need heterogeneity?"]],
                 [cw * .10, cw * .42, cw * .48]))
    c2.flow(Pg("Our per-epoch budget is a quarter of the paper's, which is why our "
               "PARCO sits 6–12% above the published numbers — a budget difference, "
               "not a method difference, and precisely why the control matters."))
    c2.flow(Book(["Setting", "Ours", "Paper"],
                 [["Epochs", "100", "100"],
                  ["Instances / epoch", "100 000", "400 000"],
                  ["GPUs", "6 (every run)", "8"],
                  ["Effective batch", "768", "512"],
                  ["SymNCO augmentations", "4", "10"],
                  ["Optimizer", "Adam 1e-4", "same"]],
                 [cw * .44, cw * .31, cw * .25]))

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
    c3.flow(Img(figs["pareto"], cw * .92))
    c3.flow(Pg("A monotone quality–speed front. Parallel PARCO lies inside the shaded "
               "region: slower <i>and</i> worse than k = 2.", S_CAP), gap=6)
    c3.flow(Panel(Pg("<b>k = 2 dominates.</b> Better on all 12 test sets, 34% fewer "
                     "decoder passes and 16% less wall-clock per training epoch — an "
                     "improvement on every axis at once, not a trade-off.", S_BODY), cw))
    c3.flow(Pg("<b>The advantage scales with fleet size</b>, from −3.0% at M = 3 to "
               "−6.2% at M = 7 for k = 1: more agents per pass means more decisions "
               "taken on stale logits for sequencing to recover."))
    c3.flow(Img(dfigs["parallelism"], cw * .92))
    c3.flow(Pg("Both schemes may commit M agents per pass; only one does. PARCO "
               "advances ≈1.3 vehicles per step whatever its fleet size.", S_CAP),
            gap=6)
    c3.flow(Pg("<b>E2.</b> The textbook clip φ(z)=10·tanh(z/10) has gain 1 at the "
               "origin where PARCO's has gain 10 — an effective tenfold temperature "
               "drop. It is <b>0.93% better on 12/12 sets</b> at identical cost, "
               "reversing our own earlier result, which had been confounded by clipping "
               "the encoder as well and by an 8-GPU run against a 6-GPU baseline."))
    c3.flow(Pg("<b>E3.</b> Given up to <b>32×</b> the inference budget, parallel PARCO "
               "never reaches a single greedy k = 1 rollout. The caveat: surplus budget "
               "was spent only as temperature-1 sampling, weak for <i>all</i> models."))
    c3.flow(Pg("<b>E4.</b> CVRP transfers with zero model changes, so parallel decoding "
               "does not require heterogeneity. Zero-shot at N = 200, M = 7 holds "
               "(4.898) while M = 3 collapses (28.487): the axis is customers per "
               "vehicle — 28.6 is in range, 66.7 is double anything seen."))

    c3.section("7", "Conclusion")
    c3.flow(Pg("<b>The conflict handler costs twice.</b> It loses solution quality, and "
               "it discards most of the parallelism it exists to provide. Replacing it "
               "with explicit masking and committing two agents per pass beats PARCO on "
               "every test set while using less compute, and the gain grows with fleet "
               "size."))
    c3.flow(Pg("<b>Limitations.</b> One seed per configuration — the k results sit well "
               "outside seed noise, the 0.93% clipping effect does not. Budget was "
               "spent only through temperature-1 sampling. Training and decoding effects "
               "are not yet separated. Two further ideas, an explicit wait action and a "
               "dynamic re-encoding variant, exceeded the 72-hour job limit without "
               "producing an evaluation.", S_SMALL))
    c3.flow(Pg("<b>Next.</b> A decoding-only k sweep separating training-at-k from "
               "decoding-at-k; a learned, parametric conflict handler; a "
               "permutation-invariant likelihood for k > 1; and extending k to OMDCPDP "
               "and FFSP.", S_SMALL))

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
