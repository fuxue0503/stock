---
ticker: AMD
name: Advanced Micro Devices, Inc.
template: ai_hardware
coverage_initiated: 2026-05-01
tier: T1
sub_sector: ai_hardware
market_cap_usd: 587800000000
cik: 0000002488
---

# Advanced Micro Devices, Inc. (AMD)

> Coverage initiated: 2026-05-01 · Tier: T1 · Sub-sector: ai_hardware · Market cap: ~$588B

---

## 1. Business at a Glance

AMD 4 大 segments：
- **Data Center** — EPYC 服务器 CPU + Instinct MI 系列 GPU（AI 训练 + 推理）
- **Client** — Ryzen 桌面 / 笔记本 CPU（含 AI PC NPU 集成）
- **Gaming** — 游戏 GPU + 主机 SoC
- **Embedded** — Xilinx FPGA（2022 收购整合）

AMD 在 AI 硬件赛道的定位是 **NVDA 的"第二供应商"**：
- MI300X / MI325X / MI350 系列直接对标 H200 / B200
- ROCm 软件栈对标 CUDA（差距明显但持续追赶）
- hyperscaler 需要 second source 防垄断 = AMD 的核心市场逻辑

CY2025Q4: 收入 $10.27B (+34% YoY)，op income $1.75B (op margin 17%)，净利 $1.51B。
连续 4 季加速：Q1 $7.44B → Q4 $10.27B (+38%)。

## 2. Revenue Mix（按 segment 大致占比）

> 详细 segment 数据待 Week 2 二次抓取，已知大致结构：

- **Data Center** ~ 50% (最大且增速最快，AI 收入大部分在此)
- **Client** ~ 25% (PC market 复苏 + AI PC 推动)
- **Gaming** ~ 10-15% (新游戏机周期接近尾声)
- **Embedded** ~ 10-15% (受 industrial 周期影响)

CY2024Q4 → CY2025Q4 收入从 $7.66B 到 $10.27B = +34%。CY2025Q2 op income 短暂转负 (-$130M) 反映 Q1 季节性 + 一次性 charge，Q3 起恢复。

## 3. AI Datacenter Story

- **MI300X (2023 末发布)** — 首款 AI 旗舰 GPU，FY24 H2 客户名单含 MSFT / META / Oracle
- **MI325X (2024 末)** + **MI350 (2025)** — 与 NVDA H200 / B200 对标
- **MI400 系列** 计划 2026 — 与 NVDA Rubin 同代竞争
- ROCm 软件栈在 PyTorch / vLLM / TensorRT-LLM 等关键开源框架的支持持续改善

## 4. Capex

AMD 是 fabless（依赖 TSMC），capex 极小（季度 $0.14-0.21B），主要 R&D 而非 fab 投入。

## 5. Competitive Moat

> [USER]
>
> 候选素材:
> - x86 服务器 CPU 市场 25%+ 份额（vs Intel ~70% 但 EPYC 持续抢份额）
> - MI 系列是 NVDA 之外**唯一**有真实部署案例的 AI GPU
> - Xilinx FPGA 在 networking / edge inference 的 niche 优势
> - hyperscaler "second source" 需求是结构性的

## 6. Capital Allocation

- 2022 完成 Xilinx $49B 收购（重塑公司价值）
- 持续 buyback (FY24 ~$5B 级)
- 不发 dividend
- R&D / revenue 持续 ~ 23%

## 7. Management & Incentives

> [CC]
> Lisa Su (CEO since 2014) — Mag 7 / 半导体 CEO 中战略最成功的之一
> Jean Hu (CFO since 2023)

## 8. Key Risks

> [USER]
>
> 候选清单:
> 1. **MI 系列 vs NVDA 的份额** — MI300/325/350 累计份额尚未突破 hyperscaler AI capex 的 5%, 是 thesis 关键
> 2. **TSM CoWoS 配额** — 与 NVDA / AVGO 抢同一产能
> 3. **ROCm 生态成熟度** — 与 CUDA 仍有 2-3 年代差
> 4. **Intel server CPU 复活** — 2025 Intel 财报显著改善（来自外部观点 RSS note_id 63）, 给 AMD 在 EPYC 的份额优势带来风险
> 5. **中国市场** — 美国出口管制覆盖 AMD MI 系列
> 6. **Gaming segment 周期下行** — 主机周期接近尾声

## 8.5 Bull/Bear 多空博弈（截至 2026-05-01）

### 🐂 Bull
1. **唯一 NVDA 之外有真实部署的 AI GPU 供应商** — MI300/325/350 客户名单含 MSFT/META/Oracle
2. **EPYC 持续抢 Intel server CPU 份额** — x86 server 市占 25%+ 持续上升
3. **MI400 (2026) vs NVDA Rubin 同代竞争** + ROCm 软件追赶
4. **hyperscaler "second source" 需求结构性** — 所有 hyperscaler 都需要避免 NVDA 单一供应
5. **Lisa Su 战略最稳** — Mag 7 / 半导体 CEO 中执行力顶尖

### 🐻 Bear
1. **MI 系列累计份额 < 5% AI capex** — thesis 关键节点
2. **TSM CoWoS 配额** — 与 NVDA / AVGO 抢同一产能
3. **ROCm 生态与 CUDA 仍有 2-3 年代差**
4. **Intel server CPU 复活** — 2025 财报印证 EPYC 优势可能缩小
5. **AI 出口管制扩大覆盖 MI 系列** + 中国市场风险
6. **forward P/E ~30x** 估值已反映乐观情景

### 关键决胜信号
- ✅ Bull：DCAI YoY ≥ 50% 维持 4 季度 + MI 系列在 hyperscaler 公开部署 ≥ 4 家
- ✅ Bear：MI hyperscaler 取消已宣布部署 + Intel 在 server CPU 反扑致 EPYC 份额下降

---

## 9. Valuation

- 市值 $588B
- FY25 全年 revenue ~$36B → EV/Revenue ~16x
- FY25 净利 ~$5B → P/E ~115x（forward 期望 P/E ~30x，假设 FY26 净利接近 $20B）
- 估值定价"MI 系列 ramp 成功 + EPYC 份额持续上升"双重期望

## 10. Initial Thesis

> [USER]
>
> ```yaml
> - type: bull
>   thesis_text: |
>     AMD 是 NVDA 之外 AI 硬件 thesis 唯一有实质部署的 second source. 估值贵但 FY26
>     收入指引 ($45B+) + MI400 (2026) ramp 给出兑现路径. EPYC 持续抢 Intel 份额提供
>     base load.
>   success_criteria: |
>     - Data Center 收入 YoY ≥ 50% 至少 4 季度
>     - MI 系列在 hyperscaler 公开部署案例 ≥ 4 家
>     - ROCm 软件 benchmark 与 CUDA 差距缩到 < 10%
>   failure_criteria: |
>     - MI 系列 hyperscaler 取消已宣布的部署
>     - Intel 在 server CPU 反扑导致 EPYC 份额下降
>     - ai_capex_super_cycle 失败
> ```

## 11. External Consensus

_M8_

---

## 附录 A.1 财务摘要

| Period | Revenue ($B) | Op income ($B) | Net income ($B) | Capex ($B) |
|---|---:|---:|---:|---:|
| CY2025Q4 | 10.27 | 1.75 | 1.51 | — |
| CY2025Q3 | 9.25 | 1.27 | 1.24 | — |
| CY2025Q2 | 7.69 | -0.13 | 0.87 | — |
| CY2025Q1 | 7.44 | 0.81 | 0.71 | 0.21 |
| CY2024Q4 | 7.66 | 0.87 | 0.48 | — |
| CY2024Q3 | 6.82 | 0.72 | 0.77 | — |
| CY2024Q2 | 5.84 | 0.27 | 0.27 | — |
| CY2024Q1 | 5.47 | 0.04 | 0.12 | 0.14 |
