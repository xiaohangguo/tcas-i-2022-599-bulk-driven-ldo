#!/usr/bin/env python3
"""Generate clean, zero-overlap Architecture Topology Diagram (fig-01.png) for TCAS-I-2022-599."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

import os
WORKDIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(WORKDIR, "docs", "assets", "fig-01.png")

fig, ax = plt.subplots(figsize=(13.6, 7.0), dpi=180)
ax.set_xlim(0, 100)
ax.set_ylim(0, 60)
ax.axis("off")

# Title banne
ax.text(50, 57.5, "TCAS-I-2022-599 Bulk-Driven Capacitor-Less LDO — Architecture & Signal-Flow Topology",
        ha="center", va="center", fontsize=13.5, fontweight="bold", color="#1a202c")
ax.text(50, 54.7, "100% Real Open-Source 180 nm CMOS Devices (Zero Ideal R/C in DUT)  |  VIN = 0.6 V (min 0.4 V), VREF = 0.5 V, IQ,net = 5.74 nA (6.74 nA incl. 1 nA ext)",
        ha="center", va="center", fontsize=9.0, color="#4a5568")

def draw_box(x, y, w, h, title, lines, fc, ec, title_c):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=1.1",
                         facecolor=fc, edgecolor=ec, linewidth=1.8)
    ax.add_patch(box)
    ax.text(x + w/2, y + h - 1.2, title, ha="center", va="top",
            fontsize=9.8, fontweight="bold", color=title_c, linespacing=1.2)
    ax.plot([x + 0.9, x + w - 0.9], [y + h - 5.4, y + h - 5.4], color=ec, lw=0.9, alpha=0.6)
    y_cur = y + h - 6.7
    for ln in lines:
        ax.text(x + 1.1, y_cur, ln, ha="left", va="top", fontsize=8.1, color="#1f2937")
        y_cur -= 2.35

# Four main blocks (y=19.5 .. 46.5, h=27.0)
draw_box(1.8, 19.5, 20.5, 27.0, "1. Biasing Network\n(MB1 – MB7)", [
    "• Ext. IBIAS = 1.0 nA",
    "• Internal bias rails:",
    "  VBP = 0.241 V (PMOS)",
    "  VBN = 0.267 V (NMOS)",
    "  VCN = 0.337 V (N-casc)",
    "  VCP = 0.168 V (P-casc)",
    "• Sub-Vt wide W/L keeps",
    "  mirrors alive @ 0.4 V",
    "• Internal I ≈ 1.0 nA"
], "#eff6ff", "#2563eb", "#1d4ed8")

draw_box(25.5, 19.5, 23.0, 27.0, "2. EA Stage 1: BD Input\n+ Folded Cascode", [
    "• Tail MBP (IB = 1.0 nA)",
    "• BD PMOS M1B / M2B:",
    "  Gates tied to VSS;",
    "  Bulks = VOUT / VREF",
    "  (isolated N-wells)",
    "• Folded Cascode MC1–8",
    "  (IBC ≈ 1.0 nA)",
    "• DC node: Vo1 = 0.276 V",
    "• Polarity: VOUT↑ → Vo1↑"
], "#ecfdf5", "#059669", "#047857")

draw_box(51.8, 19.5, 20.6, 27.0, "3. EA Stage 2:\nNon-Inverting (MS1–4)", [
    "• PMOS input MS1 (Vo1)",
    "• NMOS mirror MS2/MS3",
    "  (8× pull-down ratio)",
    "• Active load MS4 (VBP)",
    "• IBS = 0.33 nA (small",
    "  gm,MS3 for NMC damp)",
    "• DC node: VoEA = 0.160 V",
    "• Polarity: Vo1↑ → VoEA↑",
    "• Class-AB slew assist"
], "#fefce8", "#ca8a04", "#a16207")

draw_box(75.6, 19.5, 22.6, 27.0, "4. Pass Stage & NMC\n(MP, MBout, MIM CC1)", [
    "• Pass PMOS_CORE MP:",
    "  IL,max = 876 µA @ 0.6 V",
    "• Dynamic PMOS MBout:",
    "  Gate=VREF, Src=VOUT",
    "  IBP ≈ 2.5 nA standby;",
    "  fast 1.6 µs H→L dump",
    "• Real MIM CC1 = 90 pF",
    "  (2.0 fF/µm², VOUT↔Vo1)",
    "• CC2 = intrinsic Cdg,MP"
], "#fef2f2", "#dc2626", "#b91c1c")

def arrow(x1, y1, x2, y2, color="#374151", rad=0.0, ls="-", lw=1.8):
    a = FancyArrowPatch((x1, y1), (x2, y2),
                        connectionstyle=f"arc3,rad={rad}",
                        arrowstyle="-|>,head_length=6,head_width=3.5",
                        color=color, linestyle=ls, linewidth=lw)
    ax.add_patch(a)

# Forward signal arrows
arrow(22.4, 33, 25.4, 33, color="#2563eb")
ax.text(23.9, 34.4, "VBP/N\nVCP/N", ha="center", va="bottom", fontsize=7.2, color="#1d4ed8")

arrow(48.6, 33, 51.7, 33, color="#059669")
ax.text(50.15, 34.2, "Vo1", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color="#047857")

arrow(72.5, 33, 75.5, 33, color="#ca8a04")
ax.text(74.0, 34.2, "VoEA", ha="center", va="bottom", fontsize=8.0, fontweight="bold", color="#a16207")

# Outer Nested Miller Compensation arc (top, clear above boxes)
arrow(86.5, 47.0, 50.2, 47.0, color="#7c3aed", rad=0.11, ls="--", lw=1.8)
ax.text(68.4, 51.0, "Outer Nested Miller: Real MIM CC1 (90 pF, VOUT ↔ Vo1)",
        ha="center", va="bottom", fontsize=8.4, fontweight="bold", color="#6d28d9",
        bbox=dict(boxstyle="round,pad=0.22", fc="#f5f3ff", ec="#7c3aed", lw=0.8))

# Inner Miller Compensation arc (bottom right, cleanly placed above feedback rail)
arrow(83.0, 19.0, 72.5, 19.0, color="#dc2626", rad=-0.22, ls="--", lw=1.6)
ax.text(78.2, 15.6, "Inner Miller CC2 (Intrinsic Cdg,MP)", ha="center", va="top", fontsize=7.7, fontweight="bold", color="#b91c1c")

# Unity-gain feedback loop (bottom: VOUT -> M1B bulk, beta = 1)
ax.plot([91.0, 91.0, 37.0, 37.0], [19.0, 10.6, 10.6, 19.0], color="#0f766e", lw=2.0)
arrow(37.0, 14.0, 37.0, 19.0, color="#0f766e", lw=2.0)
ax.text(56.0, 11.4, "Unity-Gain Feedback Loop (β = 1): VOUT → M1B Bulk (No Resistive Divider)",
        ha="center", va="bottom", fontsize=8.2, fontweight="bold", color="#0f766e",
        bbox=dict(boxstyle="round,pad=0.25", fc="#f0fdfa", ec="#0f766e", lw=0.9))

# Bottom summary ba
summary_box = FancyBboxPatch((1.8, 1.4), 96.4, 6.8, boxstyle="round,pad=0.35,rounding_size=0.8",
                             facecolor="#f8fafc", edgecolor="#64748b", linewidth=1.2)
ax.add_patch(summary_box)
ax.text(50, 6.4, "Standby Current Budget @ VIN = 0.6 V, IL = 0 µA:  Bias (~1.0 nA) + Stage 1 (~2.0 nA) + Stage 2 (~0.33 nA) + Pass/MBout (~2.4 nA) = 5.74 nA net (6.74 nA incl. 1 nA ext)",
        ha="center", va="center", fontsize=7.9, fontweight="bold", color="#0f172a")
ax.text(50, 3.2, "Key NMC Stability Rule (Eq. 9):  Enforcing gm,MP(IL=0) >> gm,MS3 via IBS=0.33 nA & IBP≈2.5 nA eliminates 31 Hz RHP complex-pole peaking → PM = 65.1° (0 µA) / 83.7° (500 µA)",
        ha="center", va="center", fontsize=7.9, color="#334155")

fig.tight_layout()
fig.savefig(OUT, bbox_inches="tight")
plt.close(fig)
print("REGENERATED_CLEAN_FIG01_OK")
