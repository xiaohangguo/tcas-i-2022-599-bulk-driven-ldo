<div align="center">

<img src="docs/assets/cover.svg" alt="TCAS-I-2022-599 Bulk-Driven CL-LDO Hero Banner" width="100%" />

<br />

<h1>TCAS-I-2022-599 · 0.6 V / 6.74 nA 无片外电容体驱动 LDO</h1>

<p>
  <strong>能用 100% 开源 EDA 与开源 180 nm 工艺、在 DUT 内零理想器件的约束下，<br />
  跑出 0.6 V 输入 / 5.74 nA 净静态电流 / 876 µA 驱动的无片外电容 LDO 吗？</strong>
</p>

<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-007e73?style=for-the-badge" alt="License: Apache-2.0" /></a>
  <a href="https://github.com/google/gf180mcu-pdk"><img src="https://img.shields.io/badge/PDK-GF180MCU_180nm-2563eb?style=for-the-badge" alt="PDK: GF180MCU 180nm" /></a>
  <a href="scripts/run_final_real_pdk.py"><img src="https://img.shields.io/badge/EDA-Ngspice_42-0f766e?style=for-the-badge" alt="EDA: Ngspice 42" /></a>
  <a href="docs/report.md"><img src="https://img.shields.io/badge/Stage-L1_Pre--Layout-d97706?style=for-the-badge" alt="Stage: L1 Pre-Layout" /></a>
  <a href="https://doi.org/10.1109/TCSI.2021.3123057"><img src="https://img.shields.io/badge/IEEE_TCAS--I-2022_%C2%B7_pp.599-1e293b?style=for-the-badge" alt="IEEE TCAS-I 2022 pp.599" /></a>
</p>

<p>
  <a href="docs/report.md"><strong>完整设计报告</strong></a> &nbsp;·&nbsp;
  <a href="#-论文-vs-l1-复现指标总表"><strong>指标总表</strong></a> &nbsp;·&nbsp;
  <a href="#-pvt-工艺角汇总"><strong>PVT 汇总</strong></a> &nbsp;·&nbsp;
  <a href="#-核心仿真波形与轨迹图鉴"><strong>仿真图鉴</strong></a> &nbsp;·&nbsp;
  <a href="#-四个可直接复用的开源仿真经验"><strong>开源仿真踩坑</strong></a> &nbsp;·&nbsp;
  <a href="#-快速复跑"><strong>快速复跑</strong></a> &nbsp;·&nbsp;
  <a href="https://github.com/OpenIC-Lab/openic-challenges/tree/main/analog-mixed-signal/TCAS-I-2022-599/0.2-draft"><strong>OpenIC 赛题</strong></a>
</p>

</div>

---

## ✨ 为什么值得关注

<table>
  <tr>
    <td width="50%" valign="top">
      <strong>🔓 100% 开源无 NDA</strong><br />
      全程基于 Docker 容器 + <code>Ngspice 42</code> + <code>Xschem 3.4.4</code> / <code>KLayout</code> / <code>Magic</code> 与开源 <code>GF180MCU (gf180mcuD)</code> 完成，不依赖任何商业 EDA 许可证，一行命令即可复跑。
    </td>
    <td width="50%" valign="top">
      <strong>🧱 DUT 内零理想器件</strong><br />
      24 颗晶体管与外环补偿电容 <code>CC1 = 90 pF</code>（18 × 5 pF 真实 <code>cap_mim_2f0fF</code>）全部来自工艺库；内环 <code>CC2</code> 完全依托通过管本征栅漏电容 <code>Cdg,MP</code>，零理想 R/C。
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <strong>📉 完整 14 轮迭代轨迹</strong><br />
      完整开源从首轮 <code>VBP</code> 裕度崩溃（<code>IL,max = 216 µA</code>）到消除 NMC 31 Hz 复极点峰化（<code>PM: &lt;0° → 65.13°</code>）的全部轨迹数据（<code>results/trajectory.json</code>）。
    </td>
    <td width="50%" valign="top">
      <strong>🧭 坦诚标注跨工艺物理边界</strong><br />
      不掩盖短板：如实公开 <code>FF -20 °C</code> 零负载失稳、<code>0.4 V</code> 最低电源驱动衰减、10 Hz PSR 与上升压摆率等跨工艺物理瓶颈及改进方向。
    </td>
  </tr>
</table>

> [!IMPORTANT]
> **验证边界声明**　本项目为 **L1 晶体管级前仿真**，在开源 `GF180MCU (gf180mcuD, Apache-2.0)` 工艺上完成。由于开源 3.3 V 核心 PMOS 阈值较高（`|Vthp| ≈ 0.72 V`，高于论文 1.8 V 核心工艺约 `0.45 V`），本项目属于**跨工艺节点迁移复现**；尚未包含版图绘制、寄生提取（PEX）、后仿真与硅片实测。

---

## 🏗️ 架构拓扑与静态电流预算

严格保留原论文 Fig. 3 的四模块架构与信号极性，在 `VIN = 0.6 V, VREF = 0.5 V, IL = 0 µA` 下实现 **5.74 nA** 净静态电流（含外部 1 nA 偏置共 **6.74 nA**）：

<p align="center">
  <img src="docs/assets/fig-01.png" alt="体驱动无片外电容 LDO 架构拓扑图、信号流与静态电流预算" width="100%" />
</p>

| 模块 | 关键器件 | 直流工作点 / 静态电流 | 核心设计作用 |
| :--- | :--- | :--- | :--- |
| **1. 偏置网络** | `MB1`–`MB7` | `VBP = 0.241 V`, `VBN = 0.267 V`<br>`VCN = 0.337 V`, `VCP = 0.168 V`（`~1.0 nA`） | 外部 `1 nA` 基准镜像，增大亚阈值宽长比压低 `VSG` 以保 `0.4–0.6 V` 裕度 |
| **2. 误差放大器第一级** | `MBP`, `M1B`/`M2B`, `MC1`–`MC8` | `Vo1 = 0.276 V`（`~2.0 nA`）<br>参考端电流 **`4.52 pA`** | 体驱动 PMOS 输入对（独立 N-well 隔离），单位增益反馈 `β = 1` 解除共模限制 |
| **3. 非反相第二级** | `MS1`–`MS4` | `VoEA = 0.160 V`<br>`IBS = 0.33 nA` | `Vo1 → VoEA` 同相放大满足 NMC 极性；8× 下拉镜像提供 Class-AB 压摆辅助 |
| **4. 通过管与 NMC** | `MP`, `MBout`, `MIM CC1` | `IBP ≈ 2.5 nA`（`~2.4 nA`）<br>`CC1 = 90 pF`（真实 MIM） | 深亚阈值 `MBout` 动态泄放压制上冲至 **0.21 mV**；本征 `Cdg,MP` 实现内环 `CC2` |

---

## 📊 论文 vs L1 复现指标总表

原论文：Pereira-Rial et al., *IEEE TCAS-I 2022*, Vol. 69, No. 2, pp. 599–608（DOI [`10.1109/TCSI.2021.3123057`](https://doi.org/10.1109/TCSI.2021.3123057)）。下表完整对照 `spec.yaml` 全部 **14 项指标**（标称工况：`TT 27 °C`, `VIN = 0.6 V`, `VREF = 0.5 V`, `CL = 10 pF`）：

| 指标 (`spec.yaml`) | 仿真工况 | 论文参考值 | 本次 L1 结果 (`TT 27 °C`) | 状态与差异说明 |
| :--- | :--- | :---: | :---: | :--- |
| 输出电压 (`vout`) | `VIN=0.6 V, VREF=0.5 V, IL=1 µA` | `517.0 ± 9.6 mV` | **`500.38 mV`** | ✅ 达成（静态误差仅 `+0.38 mV`） |
| 静态电流 (`iq`) | `VIN=0.6 V, IL=0 µA` | `6.99 ± 0.60 nA` | **`5.74 nA`（净）/ `6.74 nA`（总）** | 🏆 超越（含外部 1 nA 仍低于论文） |
| 单位增益频率 (`ugf`) | `IL=0 µA, CL=10 pF` | `144 Hz` | **`13.50 Hz`** | ⚠️ 高 `\|Vthp\|` 宽管寄生电容使带宽下移以保 PM |
| 相位裕度 (`phase_margin`) | `IL=0 µA / 500 µA, CL=10 pF` | `~78°` (`0 µA`) | **`65.13°` (`0 µA`) / `83.72°` (`500 µA`)** | ✅ 达成（全负载无条件稳定，无振铃） |
| 最大直流负载 (`dc_ilmax`) | `VIN=0.6 V, ±2% 稳压带` | `~570 µA` | **`876.0 µA`** | 🏆 超越（显著优于论文 570 µA DC 与 750 µA 目标） |
| 负载调整率 (`load_regulation`) | `IL = 1–500 µA` | `4.77 ± 0.66 mV/mA` | **`0.796 mV/mA`** | 🏆 超越（优于论文约 **6×**） |
| 电源灵敏度 (`line_sensitivity`) | `VIN=0.6–1.2 V, IL=100 nA / 500 µA` | `3.18 ± 1.44 mV/V` | **`0.113` (`100 nA`) / `0.042` (`500 µA`) mV/V** | 🏆 超越（优于论文约 **28×**） |
| 阶跃最大负载 (`load_step_max`) | `0 ↔ 750 µA (t_edge=1 µs)` | `750 µA` | DC 稳至 **`876 µA`**；3 ms 瞬态未完全回稳 | ⚠️ 跨工艺受限：宽管 `Cgs` 致亚纳安 EA 压摆偏慢 |
| 上升响应时间 (`response_up`) | `10 → 500 µA (t_edge=1 µs, ±5 mV)` | `92 µs` | **`1083.2 µs`** | ⚠️ 跨工艺受限：高 `\|Vthp\|` 与 `0.33 nA` 偏置权衡 |
| 下降响应时间 (`response_down`) | `500 → 10 µA (t_edge=1 µs, ±5 mV)` | `915 µs` | **`1.6 µs`** | 🏆 超越（`MBout` 动态泄放加速，过冲仅 `0.21 mV`） |
| 最低电源输出 (`minimum_supply_vout`) | `VIN=0.4 V, VREF=0.3 V, IL=1 µA` | `313.5 ± 9.1 mV` | **`316.72 mV`**（`IQ = 5.70 nA`） | ✅ 达成（与论文 `313.5 mV` 高度吻合） |
| 最低电源最大负载 (`minimum_supply_load`) | `VIN=0.4 V, VREF=0.3 V` | `30 µA` | **`4.0 µA`** | ⚠️ 跨工艺受限：`\|Vthp\| ≈ 0.72 V` 致 0.4 V 驱动衰减 |
| 零负载 10 Hz PSR (`psr_10hz_unloaded`) | `IL=0 µA, f=10 Hz` | `-22.5 dB` | **`-1.25 dB`**（`10 kHz`: **`-14.81 dB`**） | ⚠️ UGF 位于 `13.5 Hz`；DC PSR 约 `-79 dB` |
| 参考端偏置电流 (`Iref`) | `VIN=0.6 V, VREF=0.5 V` | 皮安级 | **`4.52 pA`** | ✅ 达成（对前级基准源负载极小） |

---

## 🌡️ PVT 工艺角汇总

数据直接取自 [`results/result.json`](results/result.json)（同一套全真实 PDK 器件参数）：

| 工艺角 | `IQ,net` (nA) | `VOUT @ 1 µA` (mV) | `DC Gain @ 0 µA` (dB) | `PM @ 0 µA` (deg) | `PM @ 500 µA` (deg) | `DC IL,max` (µA) | `LR` (mV/mA) | `0.4 V VOUT` (mV) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`TT 27 °C`** | `5.743` | `500.383` | `59.73` | **`+65.13°`** | **`+83.72°`** | `876.0` | `0.796` | `316.722` |
| **`FF -20 °C`** | `5.415` | `500.319` | `61.48` | **`-50.55°`** ⚠️ | **`+83.59°`** | `996.0` | `0.957` | `-223.726` ⚠️ |
| **`SS 85 °C`** | `8.676` | `500.503` | `56.24` | **`+64.04°`** | **`+87.21°`** | `546.0` | `0.052` | `307.623` |

> [!WARNING]
> **极端角提示**：在 `FF -20 °C` 低温快角下，零负载相位裕度转负（`-50.55°`）且 `0.4 V` 最低电源进入失稳区（`-223.73 mV`）；后续如推进 L2/版图阶段，需针对 `FF -20 °C` 重调 `IBS`/`MBout` 静态电流比与 `CC1` 阻尼裕度。

---

## 📈 核心仿真波形与轨迹图鉴

<table>
  <tr>
    <td width="50%" align="center" valign="top">
      <a href="docs/assets/fig-02.png"><img src="docs/assets/fig-02.png" alt="直流多参考电源传输曲线与直流负载调整曲线" width="100%" /></a><br />
      <sub><strong>图 1 · 直流电源传输与负载调整特性</strong><br />多 <code>VREF</code>（0.1–0.5 V）约 0.4 V 起稳压；<code>IL,max = 876 µA</code>，<code>LR = 0.796 mV/mA</code>。</sub>
    </td>
    <td width="50%" align="center" valign="top">
      <a href="docs/assets/fig-03.png"><img src="docs/assets/fig-03.png" alt="开环环路增益与相位伯德图" width="100%" /></a><br />
      <sub><strong>图 2 · 开环环路增益与相位伯德图</strong><br /><code>0 µA</code>：<code>59.73 dB / 65.13°</code>；<code>500 µA</code>：<code>59.16 dB / 83.72°</code>（<code>CL = 10 pF</code>）。</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <a href="docs/assets/fig-04.png"><img src="docs/assets/fig-04.png" alt="负载阶跃瞬态响应与电源抑制频率响应" width="100%" /></a><br />
      <sub><strong>图 3 · 负载瞬态（10 ↔ 500 µA）与 PSR 频响</strong><br />高→低过冲仅 <code>0.21 mV</code>（<code>1.6 µs</code> 恢复）；<code>10 kHz</code> 零负载 PSR <code>-14.81 dB</code>。</sub>
    </td>
    <td width="50%" align="center" valign="top">
      <a href="docs/assets/fig-05.png"><img src="docs/assets/fig-05.png" alt="14 轮设计迭代轨迹与 PVT 工艺角汇总" width="100%" /></a><br />
      <sub><strong>图 4 · 14 轮迭代轨迹与 PVT 工艺角汇总</strong><br />清晰记录相位裕度、<code>IQ</code> 协同收敛过程及 <code>TT/FF/SS</code> 对比。</sub>
    </td>
  </tr>
</table>

---

## 🛠️ 四个可直接复用的开源仿真经验

1. **纳安级超高阻环路 AC 断开电感用 `1 TH / 1 TF`**：在 1 nA 偏置（输出阻抗 ≈ 100 MΩ）下，常规 1 MH 电感在 0.01 Hz 时阻抗远低于节点阻抗会测歪环路；配合 `.nodeset` 确保重载 DC 工作点收敛。
2. **注意 GF180MCU BSIM4 单指 `wmax = 100 µm` 分箱边界**：大尺寸通过管 `MP` 和动态泄放管 `MBout` 必须用多指并联（单指 `50 µm × m`）建模，避免超 bin 报错或精度失真。
3. **NMC 零负载复极点消除准则（原论文式 9）**：将第二级静态电流 `IBS` 降至 `0.33 nA` 并保持 `IBP ≈ 2.5 nA`，强制满足 `gm,MP(0 µA) >> gm,MS3`，彻底消除 31.6 Hz 处 +16 dB 峰化。
4. **短沟长 + 真实 MIM 电容压面积**：将通过管沟长缩短至 `0.28 µm` 使栅寄生电容减小约 2.2×，外环真实 MIM `CC1` 从 `160 pF` 压缩至 `90 pF`，仍保 `PM(0 µA) = 65.13°`。

---

## 🚀 快速复跑

```bash
# 依赖：ngspice-42（建议开启 set ngbehavior=hsa / set ng_nomodcheck）、volare GF180MCU、Python 3 (numpy, matplotlib)
git clone https://github.com/xiaohangguo/tcas-i-2022-599-bulk-driven-ldo.git
cd tcas-i-2022-599-bulk-driven-ldo
export PDK_ROOT=/path/to/pdks   # 目录内需包含 gf180mcuD/（commit c6d73a35...）
python3 scripts/run_final_real_pdk.py
```

独立运行 `netlist/tb/*.cir` 时，请将 `$PDK_ROOT` 替换为本机包含 `gf180mcuD/` 的路径；使用 `scripts/run_final_real_pdk.py` 会自动展开环境变量。

<details>
<summary><strong>📐 展开：最终全真实器件尺寸参数（<code>results/metrics.json</code>）</strong></summary>

<br />

| 模块 / 器件 | `W` (µm) | `L` (µm) | 并联倍数 `m` | 备注 |
| :--- | :---: | :---: | :---: | :--- |
| 偏置 `MB1` / `MB2` / `MB4` | 50 | 0.5 | 6 / 3 / 3 | `pfet_03v3` |
| 偏置 `MB3` / `MB7` / `MB5` / `MB6` | 50 / 50 / 10 / 20 | 0.5 / 0.5 / 1.0 / 0.5 | 1 / 1 / 1 / 1 | `nfet_03v3` / `pfet_03v3` |
| 输入级尾管 `MBP` / 体驱动对 `M1B, M2B` | 50 / 50 | 0.5 / 0.5 | 6 / 8 | 独立 N-well 隔离 |
| 折叠共源共栅 `MC1–2` / `MC3–4` / `MC5–8` | 50 / 50 / 50 | 0.5 / 0.5 / 0.5 | 2 / 2 / 4 | `nfet_03v3` / `pfet_03v3` |
| 非反相第二级 `MS1` / `MS2` / `MS3` / `MS4` | 50 | 0.5 | 4 / 1 / 8 / 2 | `IBS = 0.33 nA` |
| 通过管 `MP` / 动态泄放管 `MBout` | 50 / 50 | 0.28 / 0.28 | 1500 / 3500 | `pfet_03v3` 多指并联 |
| 外环补偿电容 `CC1` | 50 | 50 | 18 | 真实 `cap_mim_2f0fF`（`90 pF`） |

</details>

<details>
<summary><strong>📂 展开：完整仓库目录结构</strong></summary>

```text
tcas-i-2022-599-bulk-driven-ldo/
├── docs/
│   ├── report.md                # 完整中文 L1 复现报告（环境、拓扑、14 轮迭代分析）
│   └── assets/
│       ├── cover.svg            # 仓库矢量头图
│       └── fig-01..05.png       # 架构图、DC、AC、瞬态/PSR 与轨迹/PVT 图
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

</details>

<details>
<summary><strong>📚 展开：BibTeX 引用原论文</strong></summary>

```bibtex
@article{PereiraRial2022CLLDO,
  author  = {Pereira-Rial, {\'O}scar and L{\'o}pez, Paula and Carrillo, Juan M.},
  title   = {0.6-V-{VIN} 7.0-nA-{IQ} 0.75-mA-{IL} {CMOS} Capacitor-Less {LDO} for Low-Voltage Micro-Energy-Harvested Supplies},
  journal = {IEEE Transactions on Circuits and Systems I: Regular Papers},
  volume  = {69},
  number  = {2},
  pages   = {599--608},
  month   = feb,
  year    = {2022},
  doi     = {10.1109/TCSI.2021.3123057}
}
```

</details>

---

## 🔗 相关复现与社区

- 同系列模拟基准开源复现：[**TCAS-I-2017-1308 · 亚 1 V 带隙基准 + ATC 分段曲率补偿**](https://github.com/xiaohangguo/tcas-i-2017-1308-atc-bandgap)
- 平台与赛题库：[**OpenIC · 芯火燎原**](https://openic.tech) · [**OpenIC-Lab/openic-challenges**](https://github.com/OpenIC-Lab/openic-challenges)

<div align="center">
  <sub>本仓库仅包含基于开源 <strong>GF180MCU（Apache-2.0）</strong> 的 L1 前仿真网表、测试平台、脚本、汇总数据与脱敏图表，不含受版权保护的论文 PDF、商业 PDK 或任何本机私密信息。<br />
  Released under the <a href="LICENSE">Apache License 2.0</a> · Built by <strong>@xiaohangguo</strong></sub>
</div>
