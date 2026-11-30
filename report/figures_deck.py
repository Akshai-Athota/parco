"""Deck-specific charts: how the work scales as k changes.

The headline analysis here is derived, not just reported. Passes fall with k,
but sublinearly: an episode can never be shorter than the busiest vehicle's own
trajectory, and agents that have finished or are capacity-blocked cannot take a
slot in a pass. So the realised parallelism saturates, and that is precisely why
k = 2 is the sweet spot.
"""

import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt          # noqa: E402
import numpy as np                       # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D                         # noqa: E402

NAVY, ORANGE, TEAL, PURPLE, GREY = "#12304A", "#E2561F", "#12927A", "#7E5AA8", "#8296A6"
MUTED = "#5B7085"
DPI = 200

# wall-clock seconds per training epoch, from the run logs
EPOCH_S = {"par": 603, 1: 711, 2: 508, 4: 351, 7: 340}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11,
    "axes.edgecolor": "#C2CFD9", "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.grid": True, "grid.color": "#E7EDF2", "grid.linewidth": .9,
    "axes.axisbelow": True, "figure.facecolor": "white",
})

KS = (1, 2, 4, 7)


def _fin(fig, axes, out):
    for ax in (axes if isinstance(axes, (list, tuple, np.ndarray)) else [axes]):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    return out


def passes_vs_k(outdir):
    """Measured passes against the correct ideal, A / min(k, M).

    An earlier version compared against 85.5/k and read the difference as
    saturation. That was wrong: a pass can only commit min(k, M) pairs, and the
    test sets span M in {3,5,7}, so for k = 7 the cap is 3 on a third of them.
    Against the real ideal the measured curve sits almost exactly on top.
    """
    out = os.path.join(outdir, "d_passes.png")
    meas = [D.mean_steps(D.K_TRAINED[k]) for k in KS]
    ideal = [np.mean([D.K_TRAINED[1][s][1] / min(k, s[1]) for s in D.SETS])
             for k in KS]

    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    ax.plot(KS, ideal, "--", color="#A9BBC8", lw=2.4,
            label="ideal  (actions / min(k, M))")
    ax.plot(KS, meas, "o-", color=NAVY, lw=2.6, ms=9, label="measured")
    for k, m in zip(KS, meas):
        ax.annotate(f"{m:.1f}", (k, m), textcoords="offset points", xytext=(0, 12),
                    ha="center", fontsize=11, color=NAVY, fontweight="bold")
    ax.annotate("measured sits on the ideal:\n97–99% of every pass is used",
                xy=(4.6, 22), xytext=(4.5, 50), fontsize=10.5, color=TEAL,
                ha="center", va="center", linespacing=1.4, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.4))
    ax.axhline(D.mean_steps(D.CONTROL), color=ORANGE, ls=":", lw=2.0)
    ax.annotate("parallel PARCO needs 65.6", (6.9, 68), fontsize=10.5,
                color=ORANGE, ha="right", fontweight="bold")
    ax.set_xticks(KS)
    ax.set_xlabel("k  (pairs committed per decoder pass)")
    ax.set_ylabel("decoder passes per instance")
    ax.set_ylim(0, 95)
    ax.legend(frameon=False, fontsize=10.5, loc="upper right")
    return _fin(fig, ax, out)


def parallelism(outdir):
    """How many vehicles each scheme actually advances per decoder pass.

    Replaces an earlier 'the speedup saturates' chart, which was wrong: it
    compared the 12-set mean against 85.5/k, but a pass can only commit
    min(k, M) pairs and the sets span M in {3,5,7}. Measured against the real
    cap the masking scheme is 97-99% efficient. The finding that survives is
    about PARCO, not about k.
    """
    out = os.path.join(outdir, "d_parallelism.png")
    ms = (3, 5, 7)
    parco, masked = [], []
    for m in ms:
        sub = [(n, m) for n in (40, 60, 80, 100)]
        A = [D.K_TRAINED[1][s][1] for s in sub]
        parco.append(np.mean([a / D.CONTROL[s][1] for a, s in zip(A, sub)]))
        masked.append(np.mean([a / D.K_TRAINED[7][s][1] for a, s in zip(A, sub)]))

    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    x = np.arange(len(ms))
    w = .34
    b1 = ax.bar(x - w / 2, parco, w, color=NAVY, label="parallel PARCO")
    b2 = ax.bar(x + w / 2, masked, w, color=TEAL, label="masked, k = M")
    for xi, m in enumerate(ms):
        ax.plot([xi - .48, xi + .48], [m, m], ls="--", lw=2.0, color=ORANGE,
                zorder=3)
    ax.plot([], [], ls="--", lw=2.0, color=ORANGE, label="ceiling = M")
    for b, v, m in zip(b1, parco, ms):
        ax.annotate(f"{v:.2f}\n{100*v/m:.0f}% of M",
                    (b.get_x() + b.get_width() / 2, v), xytext=(0, 5),
                    textcoords="offset points", ha="center", fontsize=10,
                    color=NAVY, fontweight="bold", linespacing=1.3)
    for b, v, m in zip(b2, masked, ms):
        ax.annotate(f"{v:.2f}\n{100*v/m:.0f}% of M",
                    (b.get_x() + b.get_width() / 2, v), xytext=(0, 5),
                    textcoords="offset points", ha="center", fontsize=10,
                    color=TEAL, fontweight="bold", linespacing=1.3)
    ax.set_xticks(x)
    ax.set_xticklabels([f"M = {m} vehicles" for m in ms])
    ax.set_ylabel("vehicles advanced\nper decoder pass")
    ax.set_ylim(0, 8.6)
    ax.legend(frameon=False, fontsize=10.5, loc="upper left")
    return _fin(fig, ax, out)


def cost_of_speed(outdir):
    """Pair the speedup with what it costs in quality -- the whole argument."""
    out = os.path.join(outdir, "d_tradeoff.png")
    p1 = D.mean_steps(D.K_TRAINED[1])
    speed = [p1 / D.mean_steps(D.K_TRAINED[k]) for k in KS]
    gap = [D.gap(D.K_TRAINED[k]) for k in KS]

    fig, ax = plt.subplots(figsize=(6.8, 3.6))
    ax2 = ax.twinx()
    x = np.arange(len(KS))
    ax.bar(x - .19, speed, .38, color=NAVY, label="speedup vs k = 1")
    ax2.bar(x + .19, gap, .38, color=ORANGE, label="cost gap vs PARCO (%)")
    ax.set_xticks(x)
    ax.set_xticklabels([f"k = {k}" for k in KS])
    ax.set_ylabel("decoder-pass speedup\nover k = 1", color=NAVY)
    ax2.set_ylabel("cost gap vs PARCO (%)", color=ORANGE)
    ax.tick_params(axis="y", colors=NAVY)
    ax2.tick_params(axis="y", colors=ORANGE)
    ax.set_ylim(0, 5.2)
    ax2.set_ylim(-6.5, 6.5)
    ax2.axhline(0, color=MUTED, lw=1.2)
    ax2.grid(False)
    for xi, (s, g) in enumerate(zip(speed, gap)):
        ax.annotate(f"{s:.1f}×", (xi - .19, s), textcoords="offset points",
                    xytext=(0, 4), ha="center", fontsize=10.5, color=NAVY,
                    fontweight="bold")
        ax2.annotate(f"{g:+.1f}", (xi + .19, g), textcoords="offset points",
                     xytext=(0, 5 if g > 0 else -13), ha="center", fontsize=10.5,
                     color=ORANGE, fontweight="bold")
    ax.spines[["top"]].set_visible(False)
    ax2.spines[["top"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    return out


ALL = [passes_vs_k, parallelism, cost_of_speed]


def build(outdir):
    os.makedirs(outdir, exist_ok=True)
    return {fn.__name__: fn(outdir) for fn in ALL}


if __name__ == "__main__":
    o = sys.argv[1] if len(sys.argv) > 1 else "_figs_deck"
    for n, p in build(o).items():
        print(f"  {n:14} {p}")
