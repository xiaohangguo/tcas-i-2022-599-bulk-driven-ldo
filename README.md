![体驱动无片外电容 LDO 架构拓扑与静态电流预算](docs/assets/fig-01.png)

# TCAS-I-2022-599 · 0.6 V / 6.74 nA 无片外电容体驱动 LDO（L1 开源复现）

[![License](https://img.shields.io/badge/License-Apache--2.0-007e73)](LICENSE)
[![PDK](https://img.shields.io/badge/PDK-GF180MCU_(180_nm)-245ade)](https://github.com/google/gf180mcu-pdk)
[![EDA](https://img.shields.io/badge/EDA-Ngspice_42-0f766e)](scripts/run_final_real_pdk.py)
[![Stage](https://img.shields.io/badge/Stage-L1_Pre--Layout-d97706)](docs/report.md)
[![Paper](https://img.shields.io/badge/TCAS--I-2022_%C2%B7_599-112641)](https://doi.org/10.1109/TCSI.2021.3123057)

**100% 开源 EDA 工具链 · DUT 内零理想器件 · 14 轮 L1 前仿迭代。** 基于开源 `GF180MCU (gf180mcuD)` 与 `Ngspice 42` 完整复现体驱动折叠共源共栅 + 非反相第二级 + 嵌套 Miller 补偿无片外电容 LDO 架构，公开可复跑网表、测试平台、迭代轨迹与完整指标对比。

[完整设计报告](docs/report.md) · [DUT 网表](netlist/ldo_core.inc) · [测试平台](netlist/tb/) · [自动化脚本](scripts/) · [仿真汇总数据](results/result.json) · [OpenIC 赛题](https://github.com/OpenIC-Lab/openic-challenges/tree/main/analog-mixed-signal/TCAS-I-2022-599/0.2-draft)

| 静态电流 (`IQ`) | 最大直流负载 (`IL,max`) | 环路稳定性 (`PM`) |
| :---: | :---: | :---: |
| **5.74 nA（净） / 6.74 nA（含外 1 nA）** | **876 µA（±2% 稳压带）** | **65.13° @ 0 µA / 83.72° @ 500 µA** |
| 论文参考：6.99 ± 0.60 nA | 论文参考：~570 µA DC / 750 µA 阶跃<br>负载调整率：**0.796 mV/mA** | 全真实 MIM `CC1 = 90 pF` + 本征 `Cdg,MP`<br>DUT 内零理想 R/C 元件 |

> **验证范围**　本项目为 **L1 晶体管级前仿真**，在开源 `GF180MCU (gf180mcuD)` 工艺上使用 100% 开源 EDA（`Ngspice 42` / `Xschem 3.4.4` / `KLayout 0.28.16` / `Magic 8.3.105`）完成，**DUT 内 24 颗晶体管与外环补偿电容 `CC1` 均为真实工艺库器件（零理想 R/C）**。属于跨工艺节点迁移复现（3.3 V 核心 PMOS `|Vthp| ≈ 0.72 V`，高于论文 1.8 V 核心约 `0.45 V`），未包含版图、PEX、流片与硅片实测。

---

## 论文 vs L1 复现指标总表

原论文：Pereira-Rial et al., *IEEE TCAS-I 2022*, pp. 599，DOI [`10.1109/TCSI.2021.3123057`](https://doi.org/10.1109/TCSI.2021.3123057)。下表汇总全部 14 项 `spec.yaml` 关键指标（标称工况：`TT 27 °C`, `VIN = 0.6 V`, `VREF = 0.5 V`, `CL = 10 pF`）：

| 指标 | 仿真工况 | 论文参考值 | 本次 L1 结果 (`TT 27 °C`) | 状态与差异说明 |
| :--- | :--- | :---: | :---: | :--- |
| 输出电压 (`vout`) | `VIN=0.6 V, VREF=0.5 V, IL=1 µA` | 517.0 ± 9.6 mV | **500.38 mV** | ✅ 达成（静态误差仅 +0.38 mV） |
| 静态电流 (`iq`) | `VIN=0.6 V, IL=0 µA` | 6.99 ± 0.60 nA | **5.74 nA（净）/ 6.74 nA（含外 1 nA）** | ✅ 达成（优于论文参考值） |
| 单位增益频率 (`ugf`) | `IL=0 µA, CL=10 pF` | 144 Hz | **13.50 Hz** | ⚠️ 高 `\|Vthp\|` 宽通过管寄生电容使带宽下移以保 PM |
| 相位裕度 (`phase_margin`) | `IL=0 µA / 500 µA, CL=10 pF` | ~78° (`0 µA`) | **65.13° (`0 µA`) / 83.72° (`500 µA`)** | ✅ 达成（全负载无条件稳定，无振铃） |
| 最大直流负载 (`dc_ilmax`) | `VIN=0.6 V, ±2% 稳压带` | ~570 µA | **876.0 µA** | ✅ 达成（显著超越论文 570 µA DC 与 750 µA 目标） |
| 负载调整率 (`load_regulation`) | `IL = 1–500 µA` | 4.77 ± 0.66 mV/mA | **0.796 mV/mA** | ✅ 达成（优于论文约 6 倍） |
| 电源灵敏度 (`line_sensitivity`) | `VIN=0.6–1.2 V, IL=100 nA / 500 µA` | 3.18 ± 1.44 mV/V | **0.113 (`100 nA`) / 0.042 (`500 µA`) mV/V** | ✅ 达成（优于论文约 28 倍） |
| 阶跃最大负载 (`load_step_max`) | `0 ↔ 750 µA (t_edge=1 µs)` | 750 µA | DC 稳至 **876 µA**；3 ms 瞬态未完全回稳 | ⚠️ 如实记录：高阈值宽管 `Cgs` 导致亚纳安 EA 压摆偏慢 |
| 上升响应时间 (`response_up`) | `10 → 500 µA (t_edge=1 µs, ±5 mV)` | 92 µs | **1083.2 µs** | ⚠️ 如实记录：高 `\|Vthp\|` 宽管 `Cgs` 与 0.33 nA 偏置权衡 |
| 下降响应时间 (`response_down`) | `500 → 10 µA (t_edge=1 µs, ±5 mV)` | 915 µs | **1.6 µs** | ✅ 达成（`MBout` 动态泄放加速，过冲仅 0.21 mV） |
| 最低电源输出 (`minimum_supply_vout`) | `VIN=0.4 V, VREF=0.3 V, IL=1 µA` | 313.5 ± 9.1 mV | **316.72 mV**（`IQ = 5.70 nA`） | ✅ 达成（与论文 313.5 mV 高度吻合） |
| 最低电源最大负载 (`minimum_supply_load`) | `VIN=0.4 V, VREF=0.3 V` | 30 µA | **4.0 µA** | ⚠️ 跨工艺阈值边界：`\|Vthp\| ≈ 0.72 V` 致 0.4 V 驱动衰减 |
| 零负载 10 Hz PSR (`psr_10hz_unloaded`) | `IL=0 µA, f=10 Hz` | -22.5 dB | **-1.25 dB**（10 kHz 为 **-14.81 dB**） | ⚠️ UGF 位于 13.5 Hz，10 Hz 临近交越；DC PSR 约 -79 dB |
| 参考端偏置电流 (`Iref`) | `VIN=0.6 V, VREF=0.5 V` | 皮安级 | **4.52 pA** | ✅ 达成（对前级电压基准负载极小） |

---

## PVT 工艺角汇总

数据直接取自 [`results/result.json`](results/result.json)（全真实 PDK 器件，相同尺寸参数）：

| 工艺角 | `IQ,net` (nA) | `VOUT @ 1 µA` (mV) | `DC Gain @ 0 µA` (dB) | `PM @ 0 µA` (deg) | `PM @ 500 µA` (deg) | `DC IL,max` (µA) | `LR` (mV/mA) | `0.4 V VOUT` (mV) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`TT 27 °C`** | 5.743 | 500.383 | 59.73 | **+65.13°** | **+83.72°** | 876.0 | 0.796 | 316.722 |
| **`FF -20 °C`** | 5.415 | 500.319 | 61.48 | **-50.55°** ⚠️ | **+83.59°** | 996.0 | 0.957 | -223.726 ⚠️ |
| **`SS 85 °C`** | 8.676 | 500.503 | 56.24 | **+64.04°** | **+87.21°** | 546.0 | 0.052 | 307.623 |

> 注：`FF -20 °C` 极端低温快角下，零负载相位裕度转负（`-50.55°`）且 `0.4 V` 最低电源进入失稳区（`-223.73 mV`）；后续如推进 L2/版图阶段，需针对 `FF -20 °C` 重调 `IBS`/`MBout` 电流比与 `CC1` 阻尼裕度。

---

## 关键仿真波形与迭代轨迹

### 直流电源传输与负载调整曲线
![直流多参考电源传输曲线与直流负载调整曲线](docs/assets/fig-02.png)

### 开环环路稳定性（`IL = 0 µA` 与 `500 µA`，`CL = 10 pF`）
![开环环路增益与相位伯德图](docs/assets/fig-03.png)

### 负载阶跃瞬态响应（`10 µA ↔ 500 µA`）与电源抑制（PSR）
![负载阶跃瞬态响应与电源抑制频率响应](docs/assets/fig-04.png)

### 14 轮 L1 迭代优化轨迹与 PVT 工艺角汇总
![L1 14 轮设计迭代轨迹与 TT/FF/SS PVT 工艺角汇总](docs/assets/fig-05.png)

---

## 仓库结构

```text
tcas-i-2022-599-bulk-driven-ldo/
├── docs/
│   ├── report.md                # 完整中文 L1 复现报告（环境、拓扑、14 轮迭代分析）
│   └── assets/fig-01..05.png    # 架构图、DC、AC、瞬态/PSR 与轨迹/PVT 图
├── netlist/
│   ├── ldo_core.inc             # 最终全真实器件 DUT 网表（零理想 R/C）
│   └── tb/                      # tb1_nom ~ tb8_multivref 与 char_gf180.cir
├── scripts/
│   ├── run_ldo_suite.py         # 自动化 DC/AC/PSR/瞬态/PVT 仿真套件
│   ├── run_final_real_pdk.py    # 最终 golden 复跑脚本
│   ├── plot_topology.py         # 架构拓扑图生成脚本
│   └── plot_report_figures.py   # 波形与迭代轨迹出图脚本
├── results/
│   ├── result.json              # TT / FF / SS 完整数值汇总
│   ├── metrics.json             # TT 27 °C 最终指标与器件参数
│   ├── trajectory.json          # 14 轮迭代轨迹数据
│   └── manifest.json            # 工具链版本与产物索引
├── LICENSE                      # Apache-2.0
└── README.md
```

## 复现方式

依赖工具：
- `ngspice`（推荐 v42；建议在 `.spiceinit` 中启用 `set ngbehavior=hsa` 与 `set ng_nomodcheck`）
- `gf180mcuD` 开源 PDK（推荐 `volare` 安装 commit `c6d73a35f524070e85faff4a6a9eef49553ebc2b`）
- Python 3 + `numpy` + `matplotlib`

```bash
git clone https://github.com/xiaohangguo/tcas-i-2022-599-bulk-driven-ldo.git
cd tcas-i-2022-599-bulk-driven-ldo
export PDK_ROOT=/path/to/pdks   # 包含 gf180mcuD/ 的目录
python3 scripts/run_final_real_pdk.py
```

独立运行 `netlist/tb/*.cir` 时，请将文件内的 `$PDK_ROOT` 替换为本机包含 `gf180mcuD/` 的路径；使用 `scripts/run_final_real_pdk.py` 时会自动读取环境变量 `PDK_ROOT`。

## 许可与合规声明

本仓库仅包含基于 **开源 GF180MCU（Apache-2.0）** 的 L1 前仿真网表、测试平台、自动化脚本、汇总数据与脱敏报告图表，不含受版权保护的论文 PDF、商业 PDK、模型密钥或任何本机私密信息。代码与报告按 [Apache License 2.0](LICENSE) 开源。
