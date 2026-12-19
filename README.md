# TCAS-I-2022-599 — Bulk-Driven Capacitor-Less LDO (L1 Open-Source Reproduction)

Open-source **L1 pre-layout** reproduction of *0.6-V VIN, 7.0-nA IQ, 0.75-mA IL CMOS Capacitor-Less LDO for Low-Voltage Micro-Energy-Harvested Supplies* (IEEE TCAS-I 2022, pp. 599, DOI [`10.1109/TCSI.2021.3123057`](https://doi.org/10.1109/TCSI.2021.3123057)), built with **100% open-source EDA tools** and **GlobalFoundries GF180MCU** (`gf180mcuD`, Apache-2.0).

- **Full Report**: [`docs/report.md`](docs/report.md)
- **DUT Netlist**: [`netlist/ldo_core.inc`](netlist/ldo_core.inc) (zero ideal R/C elements inside DUT; real `pfet_03v3`, `nfet_03v3`, and `cap_mim_2f0fF`)
- **Testbenches**: [`netlist/tb/`](netlist/tb/)
- **Automation & Plotting**: [`scripts/`](scripts/)
- **Summary Metrics & Trajectory**: [`results/`](results/)

## Key L1 Results (TT, 27 °C, VIN = 0.6 V, VREF = 0.5 V, CL = 10 pF)

| Metric | L1 Reproduction (GF180MCU) | Notes |
| :--- | :---: | :--- |
| Net Quiescent Current (`IQ,net`) | **5.743 nA** | 6.743 nA incl. 1 nA external bias |
| Nominal Output Voltage (`IL = 1 µA`) | **500.38 mV** | `4.52 pA` reference pin current |
| Max DC Load (`±2%` band) | **876 µA** | `0.796 mV/mA` load regulation |
| Open-Loop DC Gain / PM (`IL = 0 µA`) | **59.73 dB / 65.13°** | `UGF = 13.5 Hz` |
| Open-Loop DC Gain / PM (`IL = 500 µA`) | **59.16 dB / 83.72°** | `UGF = 9.27 Hz` |
| Line Sensitivity (`0.6–1.2 V`) | **0.113 mV/V** (`100 nA`) | `0.042 mV/V` (`500 µA`) |
| Transient Overshoot / Recovery | **0.21 mV / 1.6 µs** | `500 µA → 10 µA` step |

## Environment & Reproduction

Required open-source tools:
- `ngspice` (v42 recommended; `set ngbehavior=hsa` and `set ng_nomodcheck` for GF180MCU BSIM4 binning)
- `gf180mcuD` PDK (installed via `volare`, commit `c6d73a35f524070e85faff4a6a9eef49553ebc2b`)
- Python 3 with `numpy` and `matplotlib`

```bash
export PDK_ROOT=/path/to/pdks   # directory containing gf180mcuD/
python3 scripts/run_final_real_pdk.py
```

Note: Standalone testbenches under `netlist/tb/` reference `$PDK_ROOT/gf180mcuD/...`; substitute `$PDK_ROOT` (or run via `scripts/run_final_real_pdk.py` which expands `PDK_ROOT` automatically).

## Disclaimer

This repository contains **open-source GF180MCU (`Apache-2.0`)** pre-layout netlists, scripts, and summary metrics only. No copyrighted papers, commercial PDKs, or raw host secrets are included.
