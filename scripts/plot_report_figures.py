#!/usr/bin/env python3
"""Generate 4 publication-grade desensitized waveform & trajectory plots for OpenIC Gallery Report."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WORKDIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GDIR = os.path.join(WORKDIR, "experiments", "iter_14_final_real_pdk")
ASSETS = os.path.join(WORKDIR, "docs", "assets")
os.makedirs(ASSETS, exist_ok=True)

plt.rcParams.update({
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "legend.fontsize": 8.5,
    "figure.dpi": 180,
    "axes.grid": True,
    "grid.alpha": 0.3,
})

def load_txt(path):
    rows = []
    with open(path) as f:
        for line in f:
            p = line.strip().split()
            if not p: continue
            try: rows.append([float(x) for x in p])
            except ValueError: pass
    return np.array(rows)

# --- Fig 1: DC Line Transfer (Multi-VREF) & DC Load Regulation ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.3))
arrm = load_txt(os.path.join(GDIR, "dc_line_multivref.txt"))
vin = arrm[:, 0]
colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#9467bd", "#d62728"]
for idx, (col_idx, vref_lbl) in enumerate([(1,"0.1 V"), (3,"0.2 V"), (5,"0.3 V"), (7,"0.4 V"), (9,"0.5 V")]):
    ax1.plot(vin, arrm[:, col_idx], lw=1.8, color=colors[idx], label=f"VREF={vref_lbl} (100 nA)")
ax1.plot(vin, arrm[:, 11], lw=1.6, ls="--", color="#000000", label="VREF=0.5 V (500 µA)")
ax1.axvline(0.6, color="gray", ls=":", lw=1.1)
ax1.set_xlim(0.0, 1.0); ax1.set_ylim(-0.02, 0.60)
ax1.set_xlabel("Input Supply Voltage VIN (V)")
ax1.set_ylabel("Output Voltage VOUT (V)")
ax1.set_title("(a) DC Line Transfer Characteristic (Multi-VREF)")
ax1.legend(loc="lower right", frameon=True)

arr_lr = load_txt(os.path.join(GDIR, "dc_load_0p6v.txt"))
il_uA = arr_lr[:, 0] * 1e6
vout_mV = arr_lr[:, 1] * 1e3
ax2.plot(il_uA, vout_mV, lw=2.0, color="#1f77b4", label="VIN=0.6 V, VREF=0.5 V (TT 27°C)")
ax2.axhline(500.38, color="gray", ls=":", lw=1.0)
ax2.axvline(876.0, color="#d62728", ls="--", lw=1.2, label="IL,max = 876 µA (±2% band)")
ax2.set_xlim(0, 950); ax2.set_ylim(470, 515)
ax2.set_xlabel("Load Current IL (µA)")
ax2.set_ylabel("Output Voltage VOUT (mV)")
ax2.set_title("(b) DC Load Regulation (LR = 0.796 mV/mA)")
ax2.legend(loc="lower left", frameon=True)

fig.suptitle("L1 DC Characterization — 180 nm Open-Source CMOS CL-LDO (TT 27°C)", fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(ASSETS, "fig-01.png"), bbox_inches="tight")
plt.close(fig)

# --- Fig 2: Open-Loop Stability Bode Plot (IL=0 and IL=500uA, CL=10pF) ---
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.8, 5.8), sharex=True)
for tag, lbl, col in [("0uA", "IL = 0 µA (Worst Case: UGF=13.5 Hz, PM=65.1°)", "#d62728"),
                      ("500uA", "IL = 500 µA (UGF=9.3 Hz, PM=83.7°)", "#1f77b4")]:
    arr = load_txt(os.path.join(GDIR, f"loop_{tag}.txt"))
    f = arr[:, 0]
    h = arr[:, 1] + 1j * arr[:, 3]
    gdb = 20.0 * np.log10(np.maximum(np.abs(h), 1e-20))
    ph = np.degrees(np.unwrap(np.angle(h)))
    ph = ph - 360.0 * np.round(ph[0] / 360.0)
    ax1.semilogx(f, gdb, lw=2.0, color=col, label=lbl)
    ax2.semilogx(f, ph, lw=2.0, color=col, label=lbl)

ax1.axhline(0, color="black", ls="--", lw=1.0)
ax1.set_ylabel("Loop Gain |LG| (dB)")
ax1.set_ylim(-60, 75)
ax1.set_title("Open-Loop Stability Analysis (VIN=0.6 V, VREF=0.5 V, CL=10 pF, Real MIM CC1)")
ax1.legend(loc="upper right", frameon=True)

ax2.axhline(-180, color="black", ls="--", lw=1.0, label="-180° Stability Limit")
ax2.set_xlabel("Frequency (Hz)")
ax2.set_ylabel("Loop Phase (deg)")
ax2.set_ylim(-210, 20)
ax2.set_xlim(1e-2, 1e5)
ax2.legend(loc="lower left", frameon=True)

fig.tight_layout()
fig.savefig(os.path.join(ASSETS, "fig-02.png"), bbox_inches="tight")
plt.close(fig)

# --- Fig 3: Load Transient (10uA <-> 500uA) & PSR Spectrum ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.4))
arr_tr = load_txt(os.path.join(GDIR, "tran_10_500uA.txt"))
t_ms = arr_tr[:, 0] * 1e3
v_mV = arr_tr[:, 1] * 1e3
il_tr = arr_tr[:, 3] * 1e6

ax1.plot(t_ms, v_mV, lw=1.8, color="#1f77b4", label="VOUT (mV)")
ax1.axhline(500.0, color="gray", ls=":", lw=1.0)
ax1.set_xlabel("Time (ms)")
ax1.set_ylabel("Output Voltage VOUT (mV)", color="#1f77b4")
ax1.set_title("(a) Load Transient Response (10 µA ↔ 500 µA, t_edge=1 µs)")
ax1b = ax1.twinx()
ax1b.plot(t_ms, il_tr, lw=1.2, ls="--", color="#d62728", alpha=0.8, label="IL (µA)")
ax1b.set_ylabel("Load Current IL (µA)", color="#d62728")
ax1b.set_ylim(-50, 620)
ax1.grid(True, alpha=0.3)

arr_psr = load_txt(os.path.join(GDIR, "psr.txt"))
f_psr = arr_psr[:, 0]
ax2.semilogx(f_psr, arr_psr[:, 1], lw=2.0, color="#1f77b4", label="IL = 0 µA (10 kHz: -14.8 dB)")
ax2.semilogx(f_psr, arr_psr[:, 3], lw=2.0, color="#ff7f0e", label="IL = 500 µA")
ax2.set_xlabel("Frequency (Hz)")
ax2.set_ylabel("PSR = 20 log10(|vout/vin|) (dB)")
ax2.set_title("(b) Power Supply Rejection (CL = 10 pF)")
ax2.set_xlim(1e-1, 1e6)
ax2.legend(loc="lower right", frameon=True)

fig.suptitle("Dynamic Performance — Load Transient & PSR (VIN=0.6 V, VREF=0.5 V)", fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(ASSETS, "fig-03.png"), bbox_inches="tight")
plt.close(fig)

# --- Fig 4: Engineering Optimization Trajectory & PVT Summary ---
with open(os.path.join(WORKDIR, "results", "trajectory.json")) as f:
    traj = json.load(f)

# Filter TT 27C design iterations
tt_iters = [t for t in traj if t.get("corner") == "typical" and t.get("temp_C") == 27 and t["iter"].startswith("iter_")]
# Deduplicate by iter name keeping latest
seen = {}
for t in tt_iters:
    seen[t["iter"]] = t
tt_list = list(seen.values())

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3))
xs = np.arange(1, len(tt_list) + 1)
iqs = [t.get("iq_total_with_ext1n_nA", np.nan) for t in tt_list]
pms = [t.get("pm_0uA_deg", np.nan) for t in tt_list]
ax1.plot(xs, pms, marker="o", lw=2.0, color="#2ca02c", label="PM @ IL=0 µA (deg)")
ax1.axhline(60.0, color="#2ca02c", ls=":", lw=1.1, label="60° Target")
ax1.set_xlabel("Design Iteration Index")
ax1.set_ylabel("Phase Margin @ 0 µA (deg)", color="#2ca02c")
ax1.set_title("(a) L1 Sizing Trajectory (Stability & IQ Convergence)")
ax1b = ax1.twinx()
ax1b.plot(xs, iqs, marker="s", lw=1.8, ls="--", color="#d62728", label="Total IQ incl. 1nA ext (nA)")
ax1b.axhline(7.0, color="#d62728", ls=":", lw=1.0)
ax1b.set_ylabel("Total Quiescent Current (nA)", color="#d62728")
ax1b.set_ylim(0, 12)
ax1.legend(loc="lower right", fontsize=8)

# Panel (b): PVT comparison (TT 27C, FF -20C, SS 85C)
with open(os.path.join(WORKDIR, "results", "result.json")) as f:
    res = json.load(f)
corners = ["TT 27°C", "FF -20°C", "SS 85°C"]
c_objs = [res["nominal_tt_27C"], res["pvt_ff_m20C"], res["pvt_ss_85C"]]
vouts = [c.get("vout_1uA_mV", 0) for c in c_objs]
ilmaxs = [c.get("dc_ilmax_2pct_uA", 0) for c in c_objs]
iqs_c = [c.get("iq_net_nA", 0) for c in c_objs]

x = np.arange(len(corners))
w = 0.28
ax2.bar(x - w, vouts, width=w, color="#1f77b4", label="VOUT @ 1 µA (mV)")
ax2.bar(x, ilmaxs, width=w, color="#ff7f0e", label="DC IL,max (µA)")
ax2.bar(x + w, [q * 100 for q in iqs_c], width=w, color="#2ca02c", label="Net IQ × 100 (nA)")
ax2.set_xticks(x); ax2.set_xticklabels(corners)
ax2.set_ylabel("Metric Value (see legend units)")
ax2.set_title("(b) Final Real-PDK PVT Corner Summary")
ax2.legend(loc="upper right", fontsize=8)

fig.suptitle("L1 Design Trajectory & PVT Corner Verification (100% Real Open-Source 180 nm Devices)", fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(ASSETS, "fig-04.png"), bbox_inches="tight")
plt.close(fig)
print("GENERATED_4_PLOTS_OK")
