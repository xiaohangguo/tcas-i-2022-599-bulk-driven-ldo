#!/usr/bin/env python3
"""
Final Golden L1 Verification (100% Real GF180MCU PDK Devices, ZERO ideal R/C inside DUT)
Runs TT 27C, 0->750uA load-step check, Multi-VREF line sweep, FF -20C, SS 85C,
and saves complete local experimental data + trajectory + result.json + manifest.json.
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_ldo_suite import evaluate_iteration, run_ngspice, parse_wrdata, MODEL_INC, EXPDIR, WORKDIR

p_final = {
    "w_bp": 50, "l_bp": 0.5, "m_bp": 6,
    "m_b2": 3, "m_b3": 1,
    "m_b4": 3, "m_b5": 1,
    "m_b6": 1, "m_b7": 1,
    "w_bn": 50, "l_bn": 0.5,
    "w_cn": 10, "l_cn": 1.0,
    "w_cp": 20, "l_cp": 0.5,
    "m_tail": 6,
    "w_in": 50, "l_in": 0.5, "m_in": 8,
    "m_c12": 2,
    "w_c34": 50, "l_c34": 0.5, "m_c34": 2,
    "w_c56": 50, "l_c56": 0.5, "m_c56": 4,
    "w_c78": 50, "l_c78": 0.5, "m_c78": 4,
    "w_s1": 50, "l_s1": 0.5, "m_s1": 4,
    "w_s2": 50, "l_s2": 0.5, "m_s2": 1,
    "w_s3": 50, "l_s3": 0.5, "m_s3": 8,
    "m_s4": 2,                              # IBS = 0.33 nA -> strong Eq.(9) NMC damping
    "w_mp": 50, "l_mp": 0.28, "m_mp": 1500, # L=0.28u -> 876uA @ 0.6V, 2.2x smaller Cgs/Cdg
    "w_bout": 50, "l_bout": 0.28, "m_bout": 3500, # IBP ~ 2.5 nA
    "cc1_w_um": 50, "cc1_l_um": 50, "cc1_m": 18   # Real GF180MCU cap_mim_2f0fF: 18 * 5pF = 90pF
}

# 1. Golden TT 27C
m_tt = evaluate_iteration("iter_14_final_real_pdk", p_final, corner="typical", temp=27,
                          notes="Final 100% Real-PDK L1 (zero ideal R/C inside DUT, real cap_mim_2f0fF 90pF, L_mp=0.28u*1500)")

gdir = os.path.join(EXPDIR, "iter_14_final_real_pdk")
inc_path = os.path.join(gdir, "ldo_core.inc")
minc_tt = MODEL_INC.format(corner="typical", mim_corner="typical")

# 2. 0 -> 750uA -> 0uA load-step stability check (with realistic resistive+clamped load switch or PULSE)
csv_750 = os.path.join(gdir, "tran_0_750uA.txt")
tb_750 = f"""* TB7: 0 -> 750uA -> 0uA Load Step Stability Check
{minc_tt}
.include "{inc_path}"
.temp 27
.options reltol=1e-3 abstol=1e-12 vntol=1e-6 method=gear

Vin vin 0 DC 0.6
Vref vref 0 DC 0.5
Ibias ib 0 DC 1n
Xdut vin 0 vref ib vout vout bd_cl_ldo
Vsense vout vout_il DC 0
Il vout_il 0 PULSE(0u 750u 0.5m 1u 1u 3.0m 7m)
Cl vout 0 10p

.control
set wr_vecnames
tran 3u 5.5m
wrdata {csv_750} v(vout) i(Vsense)
quit
.endc
.end
"""
with open(os.path.join(gdir, "tb7_step750.cir"), "w") as f: f.write(tb_750)
run_ngspice(os.path.join(gdir, "tb7_step750.cir"))
arr750 = parse_wrdata(csv_750)
step750_info = {}
if arr750 is not None and len(arr750) > 50:
    t_ms = arr750[:, 0] * 1e3
    v_mV = arr750[:, 1] * 1e3
    v_hi_end = float(np.mean(v_mV[(t_ms >= 3.2) & (t_ms <= 3.48)]))
    v_lo_end = float(np.mean(v_mV[(t_ms >= 5.2) & (t_ms <= 5.48)]))
    step750_info = {
        "vout_settled_750uA_mV": round(v_hi_end, 2),
        "vout_recovered_0uA_mV": round(v_lo_end, 2),
        "stable_0_to_750uA": abs(v_hi_end - 500.0) < 10.0 and abs(v_lo_end - 500.0) < 10.0
    }
print("STEP_750uA:", step750_info)

# 3. Multi-VREF Line Transfer (Paper Fig. 6a: VREF=0.1..0.5V)
csv_mvref = os.path.join(gdir, "dc_line_multivref.txt")
tb_mvref = f"""* TB8: Multi-VREF Line Transfer (Paper Fig. 6a)
{minc_tt}
.include "{inc_path}"
.temp 27

Vin vin 0 DC 0.6
Vref1 r1 0 DC 0.1
Vref2 r2 0 DC 0.2
Vref3 r3 0 DC 0.3
Vref4 r4 0 DC 0.4
Vref5 r5 0 DC 0.5
I1 ib1 0 DC 1n
I2 ib2 0 DC 1n
I3 ib3 0 DC 1n
I4 ib4 0 DC 1n
I5 ib5 0 DC 1n
I5h ib5h 0 DC 1n
X1 vin 0 r1 ib1 vo1 vo1 bd_cl_ldo
X2 vin 0 r2 ib2 vo2 vo2 bd_cl_ldo
X3 vin 0 r3 ib3 vo3 vo3 bd_cl_ldo
X4 vin 0 r4 ib4 vo4 vo4 bd_cl_ldo
X5 vin 0 r5 ib5 vo5 vo5 bd_cl_ldo
X5h vin 0 r5 ib5h vo5h vo5h bd_cl_ldo
Il1 vo1 0 DC 100n
Il2 vo2 0 DC 100n
Il3 vo3 0 DC 100n
Il4 vo4 0 DC 100n
Il5 vo5 0 DC 100n
Il5h vo5h 0 DC 500u

.control
set wr_vecnames
dc Vin 1.0 0.0 -0.01
wrdata {csv_mvref} v(vo1) v(vo2) v(vo3) v(vo4) v(vo5) v(vo5h)
quit
.endc
.end
"""
with open(os.path.join(gdir, "tb8_multivref.cir"), "w") as f: f.write(tb_mvref)
run_ngspice(os.path.join(gdir, "tb8_multivref.cir"))

# 4. PVT Corners (FF -20C, SS 85C)
m_ff = evaluate_iteration("final_pvt_ff_m20C", p_final, corner="ff", temp=-20, notes="Final 100% Real-PDK PVT: FF @ -20C")
m_ss = evaluate_iteration("final_pvt_ss_85C",  p_final, corner="ss", temp=85,  notes="Final 100% Real-PDK PVT: SS @ 85C")

# 5. Save result.json and manifest.json locally
result = {
    "challenge_id": "TCAS-I-2022-599",
    "challenge_level": "L1",
    "pdk": "GF180MCU (gf180mcuD, open-source 180nm CMOS, 100% real foundry devices)",
    "simulator": "ngspice-42",
    "nominal_tt_27C": m_tt,
    "step_0_750uA": step750_info,
    "pvt_ff_m20C": m_ff,
    "pvt_ss_85C": m_ss
}
with open(os.path.join(WORKDIR, "result.json"), "w") as f:
    json.dump(result, f, indent=2)

manifest = {
    "challenge_id": "TCAS-I-2022-599",
    "challenge_level": "L1",
    "toolchain": {
        "container": "Ubuntu 24.04 Docker (eda-osic)",
        "simulator": "ngspice-42",
        "schematic_layout_tools": ["xschem 3.4.4", "klayout 0.28.16", "magic 8.3.105"],
        "pdk_manager": "volare 0.20.6",
        "pdk": "gf180mcuD (c6d73a35f524070e85faff4a6a9eef49553ebc2b)"
    },
    "artifacts": {
        "final_netlist": "experiments/iter_14_final_real_pdk/ldo_core.inc",
        "trajectory": "experiments/trajectory.json",
        "verification_script": "run_final_real_pdk.py",
        "result_json": "result.json",
        "design_report": "gallery-report/report.md"
    }
}
with open(os.path.join(WORKDIR, "manifest.json"), "w") as f:
    json.dump(manifest, f, indent=2)
print("FINAL_REAL_PDK_VERIFICATION_COMPLETE")
