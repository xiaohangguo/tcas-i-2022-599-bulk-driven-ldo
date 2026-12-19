#!/usr/bin/env python3
"""
TCAS-I-2022-599 (0.6V-VIN 7.0nA-IQ 0.75mA-IL CL-LDO)
Automated L1 Ngspice Verification & Trajectory Logger for GF180MCU.
"""
import json, os, re, subprocess, sys, time
import numpy as np

WORKDIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPDIR = os.path.join(WORKDIR, "experiments")
os.makedirs(EXPDIR, exist_ok=True)

PDK_ROOT = os.environ.get("PDK_ROOT", "/pdks")
MODEL_INC = f""".include "{PDK_ROOT}/gf180mcuD/libs.tech/ngspice/design.ngspice"
.lib "{PDK_ROOT}/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" {{corner}}
.lib "{PDK_ROOT}/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" cap_mim
.lib "{PDK_ROOT}/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" mimcap_{{mim_corner}}
"""

def build_ldo_subckt(p):
    """Exact Fig. 3 topology using 100% REAL GF180MCU PDK devices (ZERO ideal R/C/sources inside DUT):
    Biasing(MB1-MB7) + BD-EA(MBP,M1B-M2B,MC1-MC8) + Non-inv 2nd stage(MS1-MS4) + Pass(MP,MBout) + Real MIM CC1 + intrinsic Cdg_MP."""
    return f"""* TCAS-I-2022-599 Fig.3 Bulk-Driven CL-LDO (100% Real GF180MCU PDK Devices, Zero Ideal Elements)
.subckt bd_cl_ldo vin vss vref vbp vout fb_in
* --- Biasing branches (MB1-MB7) ---
* External IBIAS=1nA sinks from vbp (=ibias_ref) to vss
Xmb1 vbp vbp vin vin pfet_03v3 W={p['w_bp']}u L={p['l_bp']}u m={p['m_bp']}

* VBN generation (MB2 mirrors into MB3)
Xmb2 vbn vbp vin vin pfet_03v3 W={p['w_bp']}u L={p['l_bp']}u m={p['m_b2']}
Xmb3 vbn vbn vss vss nfet_03v3 W={p['w_bn']}u L={p['l_bn']}u m={p['m_b3']}

* VCN generation (MB4 mirrors into MB5, higher VGS for NMOS cascode)
Xmb4 vcn vbp vin vin pfet_03v3 W={p['w_bp']}u L={p['l_bp']}u m={p['m_b4']}
Xmb5 vcn vcn vss vss nfet_03v3 W={p['w_cn']}u L={p['l_cn']}u m={p['m_b5']}

* VCP generation (MB6 diode-connected PMOS biased by MB7 NMOS)
Xmb6 vcp vcp vin vin pfet_03v3 W={p['w_cp']}u L={p['l_cp']}u m={p['m_b6']}
Xmb7 vcp vbn vss vss nfet_03v3 W={p['w_bn']}u L={p['l_bn']}u m={p['m_b7']}

* --- Error Amplifier Stage 1: Bulk-Driven PMOS Diff Pair + Folded Cascode ---
Xmbp vtail vbp vin vin pfet_03v3 W={p['w_bp']}u L={p['l_bp']}u m={p['m_tail']}
Xm1b nc1 vss vtail fb_in pfet_03v3 W={p['w_in']}u L={p['l_in']}u m={p['m_in']}
Xm2b nc2 vss vtail vref  pfet_03v3 W={p['w_in']}u L={p['l_in']}u m={p['m_in']}

Xmc1 nc1 vbn vss vss nfet_03v3 W={p['w_bn']}u L={p['l_bn']}u m={p['m_c12']}
Xmc2 nc2 vbn vss vss nfet_03v3 W={p['w_bn']}u L={p['l_bn']}u m={p['m_c12']}
Xmc3 nc5 vcn nc1 vss nfet_03v3 W={p['w_c34']}u L={p['l_c34']}u m={p['m_c34']}
Xmc4 vo1 vcn nc2 vss nfet_03v3 W={p['w_c34']}u L={p['l_c34']}u m={p['m_c34']}

Xmc7 nc7 nc5 vin vin pfet_03v3 W={p['w_c78']}u L={p['l_c78']}u m={p['m_c78']}
Xmc8 nc8 nc5 vin vin pfet_03v3 W={p['w_c78']}u L={p['l_c78']}u m={p['m_c78']}
Xmc5 nc5 vcp nc7 vin pfet_03v3 W={p['w_c56']}u L={p['l_c56']}u m={p['m_c56']}
Xmc6 vo1 vcp nc8 vin pfet_03v3 W={p['w_c56']}u L={p['l_c56']}u m={p['m_c56']}

* --- Error Amplifier Stage 2: Non-Inverting Gain Stage (MS1-MS4) ---
Xms1 ns2  vo1 vin vin pfet_03v3 W={p['w_s1']}u L={p['l_s1']}u m={p['m_s1']}
Xms2 ns2  ns2 vss vss nfet_03v3 W={p['w_s2']}u L={p['l_s2']}u m={p['m_s2']}
Xms3 voea ns2 vss vss nfet_03v3 W={p['w_s3']}u L={p['l_s3']}u m={p['m_s3']}
Xms4 voea vbp vin vin pfet_03v3 W={p['w_bp']}u L={p['l_bp']}u m={p['m_s4']}

* --- Pass Branch (MP + MBout) & Real GF180MCU MIM Nested Miller Compensation ---
Xmp    vout voea vin  vin  pfet_03v3 W={p['w_mp']}u L={p['l_mp']}u m={p['m_mp']}
Xmbout vss  vref vout vout pfet_03v3 W={p['w_bout']}u L={p['l_bout']}u m={p['m_bout']}

* Real GF180MCU 2.0 fF/um^2 MIM capacitor (CC1); CC2 realized purely by intrinsic Cdg of MP
XC_cc1 vout vo1 cap_mim_2f0fF c_width={p['cc1_w_um']}e-6 c_length={p['cc1_l_um']}e-6 m={p['cc1_m']}
.ends bd_cl_ldo
"""

def run_ngspice(cir_path):
    res = subprocess.run(["ngspice", "-b", cir_path], capture_output=True, text=True, timeout=180)
    return res.returncode, res.stdout + "\n" + res.stderr

def parse_wrdata(path):
    if not os.path.exists(path):
        return None
    rows = []
    with open(path) as f:
        for line in f:
            parts = line.strip().split()
            if not parts:
                continue
            try:
                rows.append([float(x) for x in parts])
            except ValueError:
                pass
    return np.array(rows) if rows else None

def evaluate_iteration(iter_name, p, corner="typical", temp=27, notes=""):
    idir = os.path.join(EXPDIR, iter_name)
    os.makedirs(idir, exist_ok=True)
    subckt = build_ldo_subckt(p)
    inc_path = os.path.join(idir, "ldo_core.inc")
    with open(inc_path, "w") as f:
        f.write(subckt)

    mim_corner = "ff" if corner == "ff" else ("ss" if corner == "ss" else "typical")
    minc = MODEL_INC.format(corner=corner, mim_corner=mim_corner)
    metrics = {"iter": iter_name, "corner": corner, "temp_C": temp, "notes": notes, "params": p}

    # --- TB1: Nominal OP (IL=0 for IQ, IL=1uA for Vout) + Min Supply (0.4V, VREF=0.3V) ---
    tb1 = f"""* TB1: Nominal DC & IQ + Min Supply
{minc}
.include "{inc_path}"
.temp {temp}

* Instance A: Nominal unloaded (VIN=0.6V, VREF=0.5V, IL=0)
VinA vinA 0 DC 0.6
VrefA vrefA 0 DC 0.5
IbiasA ibA 0 DC 1n
XdutA vinA 0 vrefA ibA voutA voutA bd_cl_ldo
ClA voutA 0 10p

* Instance B: Nominal 1uA load (VIN=0.6V, VREF=0.5V, IL=1uA)
VinB vinB 0 DC 0.6
VrefB vrefB 0 DC 0.5
IbiasB ibB 0 DC 1n
XdutB vinB 0 vrefB ibB voutB voutB bd_cl_ldo
IlB voutB 0 DC 1u
ClB voutB 0 10p

* Instance C: Minimum supply (VIN=0.4V, VREF=0.3V, IL=1uA)
VinC vinC 0 DC 0.4
VrefC vrefC 0 DC 0.3
IbiasC ibC 0 DC 1n
XdutC vinC 0 vrefC ibC voutC voutC bd_cl_ldo
IlC voutC 0 DC 1u
ClC voutC 0 10p

.control
op
let iq_total_nA = -i(VinA)*1e9
let iq_internal_nA = (-i(VinA) - 1e-9)*1e9
let vout_nom_mV = v(voutB)*1e3
let vout_unloaded_mV = v(voutA)*1e3
let iref_pA = -i(VrefB)*1e12
let vout_min_mV = v(voutC)*1e3
let iq_min_nA = (-i(VinC) - 1e-6)*1e9
echo "RESULT_TB1" $&iq_total_nA $&iq_internal_nA $&vout_nom_mV $&vout_unloaded_mV $&iref_pA $&vout_min_mV $&iq_min_nA
quit
.endc
.end
"""
    tb1_path = os.path.join(idir, "tb1_nom.cir")
    with open(tb1_path, "w") as f: f.write(tb1)
    rc, out = run_ngspice(tb1_path)
    m = re.search(r"RESULT_TB1\s+([^\n]+)", out)
    if m:
        vals = [float(x) for x in m.group(1).split()]
        metrics["iq_total_with_ext1n_nA"] = round(vals[0], 3)
        metrics["iq_net_nA"] = round(vals[1], 3)
        metrics["vout_1uA_mV"] = round(vals[2], 3)
        metrics["vout_0uA_mV"] = round(vals[3], 3)
        metrics["iref_pA"] = round(vals[4], 4)
        metrics["min_supply_vout_1uA_mV"] = round(vals[5], 3)
        metrics["min_supply_iq_nA"] = round(vals[6], 3)
    else:
        metrics["tb1_error"] = out[-500:]

    # --- TB2: Stability (Open-Loop AC Loop Gain at IL=0 and IL=500uA) ---
    for tag, il_val in [("0uA", "0"), ("500uA", "500u")]:
        csv_p = os.path.join(idir, f"loop_{tag}.txt")
        tb2 = f"""* TB2: Stability Loop Gain (IL={tag})
{minc}
.include "{inc_path}"
.temp {temp}

Vin vin 0 DC 0.6
Vref vref 0 DC 0.5
Ibias ib 0 DC 1n
Xdut vin 0 vref ib vout fb_in bd_cl_ldo
Lbrk vout fb_in 1e12
Cinj fb_in vac 1e12
Vac vac 0 DC 0 AC 1
Il vout 0 DC {il_val}
Cl vout 0 10p
.nodeset v(vout)=0.5 v(fb_in)=0.5 v(xdut.voea)=0.1

.control
set wr_vecnames
ac dec 40 0.01 10meg
let h_re = real(-v(vout)/v(fb_in))
let h_im = imag(-v(vout)/v(fb_in))
wrdata {csv_p} h_re h_im
quit
.endc
.end
"""
        tb2_path = os.path.join(idir, f"tb2_stab_{tag}.cir")
        with open(tb2_path, "w") as f: f.write(tb2)
        run_ngspice(tb2_path)
        arr = parse_wrdata(csv_p)
        if arr is not None and len(arr) > 5:
            freq = arr[:, 0]
            h = arr[:, 1] + 1j * arr[:, 3]
            gdb = 20.0 * np.log10(np.maximum(np.abs(h), 1e-20))
            ph = np.degrees(np.unwrap(np.angle(h)))
            # Shift DC phase to 0 deg reference (for inverting loop -Vout/Vfb, DC phase ~ 0 deg)
            ph = ph - 360.0 * np.round(ph[0] / 360.0)
            dc_gain = float(gdb[0])
            ugf = None
            pm = None
            for i in range(len(gdb) - 1):
                if gdb[i] >= 0 and gdb[i+1] < 0:
                    frac = gdb[i] / (gdb[i] - gdb[i+1])
                    ugf = float(freq[i] * ((freq[i+1]/freq[i]) ** frac))
                    ph_cross = float(ph[i] + frac * (ph[i+1] - ph[i]))
                    pm = 180.0 + ph_cross
                    break
            metrics[f"dc_gain_{tag}_dB"] = round(dc_gain, 2)
            metrics[f"ugf_{tag}_Hz"] = round(ugf, 2) if ugf else None
            metrics[f"pm_{tag}_deg"] = round(pm, 2) if pm else None

    # --- TB3: DC Load Regulation & IL_max (0.6V & 0.4V) ---
    csv_lr = os.path.join(idir, "dc_load_0p6v.txt")
    csv_lr4 = os.path.join(idir, "dc_load_0p4v.txt")
    tb3 = f"""* TB3: DC Load Sweep (0.6V and 0.4V)
{minc}
.include "{inc_path}"
.temp {temp}

Vin vin 0 DC 0.6
Vref vref 0 DC 0.5
Ibias ib 0 DC 1n
Xdut vin 0 vref ib vout vout bd_cl_ldo
Il vout 0 DC 1u
Cl vout 0 10p

Vin4 vin4 0 DC 0.4
Vref4 vref4 0 DC 0.3
Ibias4 ib4 0 DC 1n
Xdut4 vin4 0 vref4 ib4 vout4 vout4 bd_cl_ldo
Il4 vout4 0 DC 1u
Cl4 vout4 0 10p

.control
set wr_vecnames
dc Il 1u 1000u 5u
wrdata {csv_lr} v(vout) -i(Vin)
dc Il4 1u 100u 1u
wrdata {csv_lr4} v(vout4)
quit
.endc
.end
"""
    tb3_path = os.path.join(idir, "tb3_dcload.cir")
    with open(tb3_path, "w") as f: f.write(tb3)
    run_ngspice(tb3_path)
    arr = parse_wrdata(csv_lr)
    if arr is not None and len(arr) > 5:
        il_uA = arr[:, 0] * 1e6
        vout_mV = arr[:, 1] * 1e3
        v0 = vout_mV[0]
        # Regulation band: within 10 mV (2%) of vout(1uA)
        in_reg = np.where(np.abs(vout_mV - v0) <= 10.0)[0]
        il_max = float(il_uA[in_reg[-1]]) if len(in_reg) > 0 else 0.0
        # LR slope from 1uA to 500uA (or il_max if smaller)
        idx_500 = np.argmin(np.abs(il_uA - min(500.0, il_max)))
        lr = abs(vout_mV[idx_500] - vout_mV[0]) / ((il_uA[idx_500] - il_uA[0]) * 1e-3) if idx_500 > 0 else 999.0
        metrics["dc_ilmax_2pct_uA"] = round(il_max, 1)
        metrics["vout_at_500uA_mV"] = round(float(vout_mV[np.argmin(np.abs(il_uA - 500.0))]), 3)
        metrics["vout_at_750uA_mV"] = round(float(vout_mV[np.argmin(np.abs(il_uA - 750.0))]), 3)
        metrics["load_reg_mV_per_mA"] = round(float(lr), 3)

    arr4 = parse_wrdata(csv_lr4)
    if arr4 is not None and len(arr4) > 5:
        il4_uA = arr4[:, 0] * 1e6
        v4_mV = arr4[:, 1] * 1e3
        v4_0 = v4_mV[0]
        in_reg4 = np.where(np.abs(v4_mV - v4_0) <= 10.0)[0]
        metrics["min_supply_ilmax_uA"] = round(float(il4_uA[in_reg4[-1]]) if len(in_reg4) > 0 else 0.0, 1)

    # --- TB4: DC Line Sensitivity (VIN sweep 0..1.0V at IL=100nA and IL=500uA) ---
    csv_ls = os.path.join(idir, "dc_line.txt")
    tb4 = f"""* TB4: DC Line Sensitivity
{minc}
.include "{inc_path}"
.temp {temp}

Vin vin 0 DC 0.6
Vref vref 0 DC 0.5
Ibias1 ib1 0 DC 1n
Xdut1 vin 0 vref ib1 vout1 vout1 bd_cl_ldo
Il1 vout1 0 DC 100n

Ibias2 ib2 0 DC 1n
Xdut2 vin 0 vref ib2 vout2 vout2 bd_cl_ldo
Il2 vout2 0 DC 500u

.control
set wr_vecnames
dc Vin 0.0 1.2 0.01
wrdata {csv_ls} v(vout1) v(vout2)
quit
.endc
.end
"""
    tb4_path = os.path.join(idir, "tb4_dcline.cir")
    with open(tb4_path, "w") as f: f.write(tb4)
    run_ngspice(tb4_path)
    arr = parse_wrdata(csv_ls)
    if arr is not None and len(arr) > 5:
        vin_v = arr[:, 0]
        v1_mV = arr[:, 1] * 1e3
        v2_mV = arr[:, 3] * 1e3
        # Fit LS in 0.6V..1.2V (and 0.55V..0.8V)
        i_a = np.argmin(np.abs(vin_v - 0.60))
        i_b = np.argmin(np.abs(vin_v - 1.20))
        ls_light = abs(v1_mV[i_b] - v1_mV[i_a]) / (vin_v[i_b] - vin_v[i_a])
        ls_heavy = abs(v2_mV[i_b] - v2_mV[i_a]) / (vin_v[i_b] - vin_v[i_a])
        metrics["line_sens_100nA_mV_per_V"] = round(float(ls_light), 3)
        metrics["line_sens_500uA_mV_per_V"] = round(float(ls_heavy), 3)

    # --- TB5: PSR (AC 0.1Hz..1MHz at IL=0 and IL=500uA) ---
    csv_psr = os.path.join(idir, "psr.txt")
    tb5 = f"""* TB5: PSR (IL=0 and IL=500uA)
{minc}
.include "{inc_path}"
.temp {temp}

Vin vin 0 DC 0.6 AC 1
Vref vref 0 DC 0.5
Ibias1 ib1 0 DC 1n
Xdut1 vin 0 vref ib1 vout1 vout1 bd_cl_ldo
Cl1 vout1 0 10p

Ibias2 ib2 0 DC 1n
Xdut2 vin 0 vref ib2 vout2 vout2 bd_cl_ldo
Il2 vout2 0 DC 500u
Cl2 vout2 0 10p

.control
set wr_vecnames
ac dec 20 0.1 1meg
let psr0 = db(v(vout1))
let psr500 = db(v(vout2))
wrdata {csv_psr} psr0 psr500
quit
.endc
.end
"""
    tb5_path = os.path.join(idir, "tb5_psr.cir")
    with open(tb5_path, "w") as f: f.write(tb5)
    run_ngspice(tb5_path)
    arr = parse_wrdata(csv_psr)
    if arr is not None and len(arr) > 5:
        f_hz = arr[:, 0]
        p0 = arr[:, 1]
        p500 = arr[:, 3]
        metrics["psr_10Hz_0A_dB"] = round(float(p0[np.argmin(np.abs(f_hz - 10.0))]), 2)
        metrics["psr_10Hz_500uA_dB"] = round(float(p500[np.argmin(np.abs(f_hz - 10.0))]), 2)
        metrics["psr_10kHz_0A_dB"] = round(float(p0[np.argmin(np.abs(f_hz - 1e4))]), 2)
        metrics["psr_10kHz_500uA_dB"] = round(float(p500[np.argmin(np.abs(f_hz - 1e4))]), 2)

    # --- TB6: Load Transient (10uA <-> 500uA, edge=1us; plus 0 <-> 750uA check) ---
    csv_tr = os.path.join(idir, "tran_10_500uA.txt")
    tb6 = f"""* TB6: Load Transient 10uA <-> 500uA (edge=1us)
{minc}
.include "{inc_path}"
.temp {temp}
.options reltol=1e-3 abstol=1e-12 vntol=1e-6 method=gear

Vin vin 0 DC 0.6
Vref vref 0 DC 0.5
Ibias ib 0 DC 1n
Xdut vin 0 vref ib vout vout bd_cl_ldo
Vsense vout vout_il DC 0
Il vout_il 0 PULSE(10u 500u 0.5m 1u 1u 1.5m 4m)
Cl vout 0 10p

.control
set wr_vecnames
tran 2u 3.5m
wrdata {csv_tr} v(vout) i(Vsense)
quit
.endc
.end
"""
    tb6_path = os.path.join(idir, "tb6_tran.cir")
    with open(tb6_path, "w") as f: f.write(tb6)
    run_ngspice(tb6_path)
    arr = parse_wrdata(csv_tr)
    if arr is not None and len(arr) > 50:
        t_ms = arr[:, 0] * 1e3
        v_mV = arr[:, 1] * 1e3
        # Pre-step steady state (0.3ms..0.49ms)
        m_pre = (t_ms >= 0.3) & (t_ms <= 0.49)
        v_pre = float(np.mean(v_mV[m_pre])) if np.any(m_pre) else 500.0
        # High-load window (0.5ms..2.0ms)
        m_hi = (t_ms >= 0.5) & (t_ms <= 2.0)
        m_hi_ss = (t_ms >= 1.7) & (t_ms <= 1.99)
        v_hi_ss = float(np.mean(v_mV[m_hi_ss])) if np.any(m_hi_ss) else v_pre
        v_min = float(np.min(v_mV[m_hi]))
        undershoot = v_pre - v_min
        # Settling time up (within +-5mV of v_hi_ss)
        t_hi = t_ms[m_hi] - 0.5
        v_hi = v_mV[m_hi]
        out_band = np.where(np.abs(v_hi - v_hi_ss) > 5.0)[0]
        tr_up_us = float(t_hi[out_band[-1]] * 1e3) if len(out_band) > 0 and out_band[-1] < len(t_hi) - 1 else (0.0 if len(out_band) == 0 else 1500.0)

        # Low-load recovery window (2.0ms..3.5ms)
        m_lo = (t_ms >= 2.0) & (t_ms <= 3.5)
        m_lo_ss = (t_ms >= 3.2) & (t_ms <= 3.49)
        v_lo_ss = float(np.mean(v_mV[m_lo_ss])) if np.any(m_lo_ss) else v_pre
        v_max = float(np.max(v_mV[m_lo]))
        overshoot = v_max - v_lo_ss
        t_lo = t_ms[m_lo] - 2.0
        v_lo = v_mV[m_lo]
        out_band_d = np.where(np.abs(v_lo - v_lo_ss) > 5.0)[0]
        tr_down_us = float(t_lo[out_band_d[-1]] * 1e3) if len(out_band_d) > 0 and out_band_d[-1] < len(t_lo) - 1 else (0.0 if len(out_band_d) == 0 else 1500.0)

        metrics["tran_undershoot_mV"] = round(undershoot, 2)
        metrics["tran_overshoot_mV"] = round(overshoot, 2)
        metrics["response_up_us"] = round(tr_up_us, 1)
        metrics["response_down_us"] = round(tr_down_us, 1)

    # Save iteration summary and append to trajectory.json
    with open(os.path.join(idir, "metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)

    traj_path = os.path.join(EXPDIR, "trajectory.json")
    traj = []
    if os.path.exists(traj_path):
        with open(traj_path) as f:
            traj = json.load(f)
    traj.append({"timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), **metrics})
    with open(traj_path, "w") as f:
        json.dump(traj, f, indent=2)

    print(f"=== {iter_name} ({corner}, {temp}C) ===")
    for k, v in metrics.items():
        if k not in ("params", "notes"):
            print(f"  {k}: {v}")
    return metrics

if __name__ == "__main__":
    # Iteration 1: Baseline GF180MCU-adapted sizing
    p_iter1 = {
        "w_bp": 12, "l_bp": 2, "m_bp": 1,
        "m_b2": 1, "m_b3": 1, "m_b4": 1, "m_b5": 1, "m_b6": 1, "m_b7": 1,
        "w_bn": 12, "l_bn": 2,
        "w_cn": 2,  "l_cn": 4,   # higher VGS for VCN cascode bias
        "w_cp": 2,  "l_cp": 4,   # lower VCP for PMOS cascode bias
        "m_tail": 1,             # IB = 1 nA
        "w_in": 40, "l_in": 1, "m_in": 2,  # BD PMOS W=80u/1u for 0.4V headroom
        "m_c12": 1,              # MC1, MC2 = 1 nA each (0.5nA input + 0.5nA cascode)
        "w_c34": 20, "l_c34": 2, "m_c34": 1,
        "w_c56": 20, "l_c56": 2, "m_c56": 1,
        "w_c78": 12, "l_c78": 2, "m_c78": 1,
        "w_s1": 12, "l_s1": 2, "m_s1": 1,
        "w_s2": 12, "l_s2": 2, "m_s2": 1,
        "w_s3": 12, "l_s3": 2, "m_s3": 1,
        "m_s4": 1,               # IBS = 1 nA
        "w_mp": 50, "l_mp": 0.28, "m_mp": 1400, # Total W=70mm, L=0.28u -> >0.75mA @ 0.6V
        "w_bout": 50, "l_bout": 0.28, "m_bout": 20, # Dynamic discharge PMOS
        "cc1_pF": 3.0,
        "cc2_extra_fF": 0.0
    }
    evaluate_iteration("iter_01_baseline", p_iter1, notes="Baseline Fig.3 topology adapted to GF180MCU pfet_03v3 (|Vthp|~0.72V)")
