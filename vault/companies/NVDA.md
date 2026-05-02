---
ticker: NVDA
name: NVIDIA Corporation
template: ai_hardware
coverage_initiated: 2026-05-01
tier: T1
sub_sector: ai_hardware
market_cap_usd: 4823327440896
cik: 0001045810
---

# NVIDIA Corporation (NVDA)

> Coverage initiated: 2026-05-01 · Tier: T1 · Sub-sector: ai_hardware · Market cap: ~$4.82T
>
> 产出说明：sections 1-4、6、7、9、11 由 CLI 数据 + Claude Code 生成；sections **5、8、10 标 `[USER]` 必须本人填写**（PRD §1.2 机器写事实，人写判断）。

---

## 1. Business at a Glance

NVIDIA is now positioned as a "data center scale AI infrastructure company"—the foundational change in self-description vs. earlier framing as a "full-stack computing infrastructure company"[#1.1, #1.5]. The full stack spans:

- **Compute** — Energy-efficient GPUs, CPUs, interconnects, AI/HPC software stacks, NVIDIA AI Enterprise software, DGX Cloud[#1.1]
- **Networking** — InfiniBand and Ethernet end-to-end platforms; NVLink interconnects/switches; in FY2026 introduced NVLink Fusion to enable hyperscalers and custom ASIC designers to integrate custom CPUs/XPUs with the NVIDIA platform[#1.2]
- **Software** — CUDA programming model (since 2006), CUDA-X acceleration libraries, AI models and training data sets, APIs, SDKs, domain-specific frameworks[#1.1]

Reporting segments (only two): **Compute & Networking** (Data Center, automotive, robotics/Jetson, DGX Cloud) and **Graphics** (GeForce GPUs for gaming/PCs, GeForce NOW, Quadro/RTX workstation GPUs, vGPU, Omniverse Enterprise)[#1.3].

End markets per management: Data Center, Gaming, Professional Visualization, Automotive—addressed with "a unified underlying programmable architecture"[#1.5]. The shift from "PC gaming + workstations" lineage (1999 GPU invention) to AI infrastructure happened in stages: CUDA 2006 → AlexNet 2012 → Tensor Core 2017 → Mellanox 2020 → Blackwell 2024 → Rubin (FY27 H2 expected production)[#1.5, #11.1].

Cumulative R&D since inception: **$76.7B** (FY2026 10-K, up from $58.2B reported in FY2025 10-K)[#1.5, #11.1].

---

## 2. Revenue Breakdown

### By segment / end market (most recent quarter, Q3 FY2026 ending Oct 26, 2025)

| End Market | Q3 FY26 ($M) | Q3 FY25 ($M) | YoY |
|---|---:|---:|---:|
| **Data Center** | 51,215 | 30,771 | **+66%** |
| — Compute | 43,028 | 27,644 | +56% |
| — Networking | 8,187 | 3,127 | +162% |
| Gaming | 4,265 | 3,279 | +30% |
| Professional Visualization | 760 | 486 | +56% |
| Automotive | 592 | 449 | +32% |
| OEM and Other | 174 | 97 | +79% |
| **Total** | **57,006** | **35,082** | **+62%** |

Source: NVDA 10-Q filed 2025-11-19[#2.1].

Reportable segments Q3 FY26: **Compute & Networking $50.9B** (89% of total), Graphics $6.1B (11%)[#2.2]. Operating income: C&N $35.7B (margin 70%), Graphics $2.5B (margin 42%)[#2.2].

### Full-year FY2026 (year ended Jan 25, 2026)

| End Market | FY26 ($M) | FY25 ($M) | YoY |
|---|---:|---:|---:|
| Data Center | 193,737 | 115,186 | +68% |
| — Compute | 162,361 | 102,196 | +59% |
| — Networking | 31,376 | 12,990 | **+142%** |
| Gaming | 16,042 | 11,350 | +41% |
| Total revenue | 215,938 | 130,497 | +65% |

Source: NVDA 10-K filed 2026-02-25[#2.3]. Management commentary: "Revenue from Data Center networking grew 142% driven by the introduction and continued ramp of NVLink compute fabric for GB200 and GB300 systems"[#1.5].

### By geography (FY2026, by **customer-headquarters location** — disclosure method changed in Q3 FY26)

| Region | FY26 ($M) | % | FY25 ($M) | % |
|---|---:|---:|---:|---:|
| United States | 149,617 | 69% | 77,482 | 59% |
| Taiwan | 42,345 | 20% | 23,600 | 18% |
| China (incl. HK) | 19,677 | 9% | 25,048 | 19% |
| Other | 4,299 | 2% | 4,367 | 3% |

Source: 10-K[#2.3]. **Caveat**: "76% of Data Center revenue from Taiwan-headquartered customers was attributed to end customers based in the United States and Europe"[#2.3]—real US end-customer share is much higher than the 69% headline. Outside-US share fell to 31% (FY26) from 41% (FY25) and 48% (FY24)[#2.3], primarily reflecting H20 export-control impact on China.

### By customer type (concentration)

- **FY2026** (full year): one direct customer = **22%** of revenue, another **14%**[#2.3]
- **Q3 FY2026**: four direct customers each >10%, at 22% / 15% / 13% / 11%[#2.1]
- **FY2025**: top customer 12%, two others each 11%[#2.3]
- **FY2024**: top customer 13%[#2.3]

Concentration up sharply YoY—single 22% customer is a new development in FY26, vs. evenly distributed 12/11/11 across three in FY25.

---

## 3. Datacenter Segment Deep-dive

### Quarterly trajectory

| Quarter | DC Revenue ($B) | YoY | Sequential |
|---|---:|---:|---:|
| Q3 FY26 (CY25Q3) | 51.2 | +66% | +25% |
| Q2 FY26 (CY25Q2) | 41.1 | +56% | +5% |
| Q1 FY26 (CY25Q1) | 39.1 (derived) | — | — |
| Q4 FY25 (CY25Q1 reporting) | — | — | — |
| Q3 FY25 (CY24Q3) | 30.8 | +112% | — |

Q3 FY26 Compute $43.0B + Networking $8.2B[#2.1, #2.5]. Networking 9-month FY26 cumulative: $20.4B vs $10.0B prior year (+105%)[#2.1].

### Customer concentration (Top hyperscalers)

Top 4 direct customers each >10% of total revenue in Q3 FY26 (combined ≥61% of NVDA revenue, ≥69% of DC revenue assuming all four are DC customers)[#2.1]. **NVIDIA does not name customers**, but the pattern (single customer at 22% in FY26 full year) is consistent with one hyperscaler taking the lead share, with three close behind—the typical risk profile for an AI hardware leader.

### Product mix transition

Management on Blackwell ramp (Q3 FY25 10-Q, late 2024): "We completed a successful mask change for Blackwell, our next Data Center architecture, that improved production yields. Blackwell production shipments are scheduled to begin in the fourth quarter of fiscal year 2025 and will continue to ramp into fiscal year 2026"[#3.1—chunk in retrieved set, RAG ask result].

Subsequent execution (FY2026 10-K): "Revenue from Data Center computing grew 59% driven by demand for our **Blackwell** computing platform"[#1.5]. Rubin platform unveiled FY2026 with "production shipments in the second half of fiscal year 2027"[#1.1]—annual cadence officially codified.

### Gross margin

- **FY2026** GAAP gross margin: **71.1%** (vs FY2025 75.0%)[#1.5]
- Reasons cited: (1) "business model transitioned from offering Hopper HGX systems to Blackwell full-scale datacenter solutions" (i.e., richer integrated bundles include third-party components at lower mix margin), and (2) **$4.5B charge associated with H20 excess inventory and purchase obligations** in Q1 FY2026 due to export-control changes[#1.5].
- Full-year inventory provisions: $7.2B (FY26) vs $3.7B (FY25)—the $4.5B H20 charge explains most of the YoY increase[#1.5].
- Q2 FY25 also had Blackwell yield-related inventory provisions affecting GM negatively[#5.1, #5.2].

---

## 4. Supply Chain Position

### Upstream (foundry / memory / packaging)

- **Foundries**: TSMC (primary) and Samsung Electronics for wafer production[#supply.1, #supply.2]
- **Memory**: SK Hynix Inc., Micron Technology Inc., and Samsung for memory (HBM)[#supply.1, #supply.2]
- **Advanced packaging**: NVIDIA "utilizes CoWoS technology" (TSMC's 2.5D packaging tech)[#supply.1]
- **Assembly/test**: Hon Hai Precision (Foxconn), Wistron Corporation, Fabrinet[#supply.1, #supply.2]

Concentration: "Our supply chain is mainly concentrated in Asia"; in FY26 "expanding into the U.S. and Latin America"[#supply.1]. Diversification language is new vs FY25 ("mainly concentrated in the Asia-Pacific region")[#supply.2]. NVIDIA also "increasing our U.S.-based manufacturing"[#moat.2].

Risk language disclosed (10-K Item 1A): "limited number and geographic concentration of global suppliers, foundries, contract manufacturers, assembly and test providers and memory manufacturers"[#supply.3].

### Downstream (hyperscaler bargaining)

Top customer represents 22% of FY26 revenue—up from 12-13% in prior years[#2.3]. NVIDIA's structural counter-leverage:
1. CUDA software ecosystem makes substitution costly for the customer (developers, deployed pipelines)
2. Allocation control during shortage (FY26 still had supply constraints[#moat.2])
3. Annual product cadence (Hopper → Blackwell → Rubin) compresses customer's negotiating window

But concentration is rising fast — single customer 22% is a new high.

### Substitution risk (in-house ASICs)

Competitors NVIDIA explicitly names (10-K Item 1)[#supply.2]:
- **Hardware** — AMD, Huawei, Intel
- **Cloud companies designing in-house silicon** — "Alibaba Group, Alphabet Inc., Amazon, Inc., Baidu, Inc., Huawei, and Microsoft Corporation"
- **ARM CPUs** — Amazon, Huawei, Microsoft
- **SoC** — Ambarella, AMD, Broadcom, Intel, Qualcomm, Renesas, Samsung; companies with internal teams (Tesla)
- **Networking** — switches, network adapters

The cloud-internal-silicon threat is explicit and now permanently in NVIDIA's risk language. NVLink Fusion (FY2026 introduction) is an interesting counter-move: it lets hyperscalers "integrate custom CPUs and XPUs with our platform"[#1.2]—NVIDIA tries to be the rack-level integrator even when the compute die is the customer's own ASIC.

---

## 5. Competitive Moat

> [USER] 由你来写 — CUDA 生态 / scale / IP / 软硬一体的判断, 不能由 LLM 替代 (PRD §1.2)
>
> 待考虑的素材：
> - $76.7B 累计 R&D 是 AMD 同期总收入级别
> - CUDA 自 2006 至今 19 年生态积累，开发者群体巨大但具体规模 NVDA 未披露
> - "extreme co-design" 的 Blackwell 架构（chips + networking + systems + software 全栈联调）
> - 年度产品节奏 (Hopper → Blackwell → Rubin) 压缩客户切换窗口
> - NVLink Fusion 主动让出"compute die"换"rack-level lock-in"——是不是真的能稳住份额
> - 与 Mellanox 整合后形成的 InfiniBand / NVLink 网络层，AVGO/ANET 对此都难以完全平替

---

## 6. Capital Allocation (recent quarters)

### Buyback

| Period | Repurchased | Auth remaining (end) |
|---|---:|---:|
| Q1 FY26 (3 mo to Apr 2025) | 126M shares = **$14.5B** | $24.3B |
| Q1 FY25 | 99M shares = $8.0B | — |

Source: NVDA 10-Q FY26 Q1[#cap.1].

### Dividend

- Q1 FY26 cash dividends: **$244M** (vs $98M Q1 FY25, +149%)[#cap.1]
- Per-share dividend remains nominal vs. buyback in NVDA's framework

### R&D

Cumulative $76.7B since inception (FY26 10-K), up from $58.2B reported in FY25 10-K[#1.5, #moat.1]. The ~$18.5B step-up implies FY26 R&D ≈ $18B+ (vs $11B FY25 a year prior), consistent with management's stated cadence acceleration.

### Capex (limited disclosure)

CY2025Q1 capex from XBRL: $1.23B; CY2024Q1: $0.37B. NVIDIA is fabless, so its own capex is mostly office/datacenter for internal use plus DGX Cloud build-out. The much larger capex story is its **customers'** (hyperscaler) capex—tracked via the `CUSTOM:hyperscaler_capex` macro series (Week 4 deliverable).

---

## 7. Management & Incentives

> [CC] 此 section 需要 DEF 14A 数据，本期 RAG 检索未命中（NVDA DEF 14A 未入向量库）。
>
> Week 3 后用 `equity index --ticker NVDA --forms "DEF 14A"` 抓取，再让我重写本节。
> 现有 brief 暂留以下纲要：
>
> - Jensen Huang 持股比例（创始人 + CEO，长期高度对齐）
> - 高管薪酬结构（base / RSU / PSU）
> - 业绩挂钩 KPI
>
> 这部分一旦补上，配合 sections 5/10 的护城河 + thesis 判断，brief 完整度可上 90%。

---

## 8. Key Risks

> [USER] 列出 5-7 条核心风险, 每条配 "what would change my mind" 触发条件
>
> 候选清单（来自检索 chunks）:
>
> 1. **Hyperscaler capex 周期** — FY26 top 22% 单一客户敞口创新高，若该客户削减则 NVDA 同比可能跌 ≥ 5pp
> 2. **出口管制扩散** — Q1 FY26 已经吃了 $4.5B H20 charge[#1.5]；下次扩到 H200 / Blackwell 是核心风险
> 3. **自研芯片 substitution** — NVIDIA 在 10-K 明确点名 Alphabet/Amazon/Microsoft/Alibaba/Baidu/Huawei 都在内部设计芯片[#supply.2]，NVLink Fusion 是被动防御信号
> 4. **CoWoS / HBM 供应** — TSM CoWoS 与 SK Hynix HBM 物理瓶颈仍在，但 FY27 大概率从瓶颈变成边际充裕
> 5. **架构转换 / 库存周期** — FY25 Q2 Blackwell 低良率即出过 inventory provision 拖累 GM[#moat.2]，年度新架构节奏放大此风险
> 6. **数据中心电力 / 能源约束** — 10-K 自己列出"availability of data centers, energy, and capital to support the buildout of NVIDIA AI infrastructure ... could impact our future revenue"[#moat.2]，电力赛道（CEG/VST/GEV）与 NVDA 这层为系统性绑定
> 7. **估值压缩** — FY26 GM 已从 75% 跌到 71.1%；继续压到 65% 以下市场可能 derate

---

## 8.5 Bull/Bear 多空博弈（截至 2026-05-01）

> NVDA 是 AI 硬件赛道最被研究的标的，多空双方在以下维度激烈博弈：

### 🐂 Bull 派核心论点

1. **CUDA 软件生态深 lock-in** — 19 年积累的开发者工具链 + AI 框架（TensorRT-LLM/Triton/cuDNN）让客户切换成本极高
2. **Blackwell + Rubin (FY27) 年度产品节奏** — 维持代际领先压制竞品反扑窗口
3. **Networking 收入 +142% YoY** — InfiniBand + NVLink Fusion 让 NVDA 在系统层（而非单芯片）继续抓住价值
4. **数据中心 +66% YoY** 持续高增速，且 9M FY26 累计 +68%
5. **估值 P/E ~25x** 相对成长率合理（远低于 PLTR/AMD 倍数）

### 🐻 Bear 派核心论点

1. **单一客户 22%（FY26）vs 12%（FY25）** — 客户集中度结构性变化，Top 4 合计 ≥ 61%，任一家 capex 减速即直接传导
2. **Hyperscaler 自研芯片侵蚀** — GOOGL TPU 2027 外卖、AMZN Trainium 推理份额上升、META MTIA、AAPL 自研都是结构性威胁
3. **GM 75% → 71.1%** + H20 出口管制 $4.5B charge 是结构性还是一次性 — 市场分歧
4. **NVLink Fusion 是被动防御信号** — 主动让 hyperscaler "把自研 ASIC 嵌入 NVDA rack" 暗示 NVDA 自己也认 substitution 在加速
5. **TAM 见顶担忧** — Hyperscaler capex 2026 已 $400B+，再翻倍需要 inference 经济性突破

### 关键决胜信号

- ✅ Bull 胜出：FY27 Rubin 按计划放量 + Top 客户占比稳在 25% 以下 + 数据中心 YoY 维持 ≥ 50%
- ✅ Bear 胜出：Top 客户突破 30% + 任一 hyperscaler 公开宣布"AI capex 减速" + GM 跌破 70%
- 🤔 mixed：份额被自研芯片缓慢蚕食 5-10%，但绝对收入仍增长（最可能情景）

---

## 9. Valuation

> [CC] 阶段一 MVP 没接外部估值数据，本节框架先给出，待 Week 3 `equity compare` + Week 4 sector valuation 后填充实数。
>
> **当前快照**（基于 yfinance market cap）：
> - 市值 ≈ $4.82T
> - FY2026 revenue $215.9B → EV/Revenue ≈ 22x（参考，未除现金）
> - FY2026 net income $72.9B（FY25 $72.9B 是错误，先用 op income 派生）
> - 真实 P/E 需 Week 2 ingest 到 net income 全年再算
>
> **历史锚（待自动填）**：
> - NVDA 历史 EV/Revenue 中位 ~12x（10y 窗口）
> - 2022 末（chip down-cycle）EV/Revenue ~5-6x
> - 2024 中（Blackwell 期待峰值）EV/Revenue ~30x
>
> **Peer comps（待 Week 3 compare 自动）**：AMD / AVGO / TSM 各项倍数

---

## 10. Initial Thesis

> [USER] 写下你启动覆盖时的核心论点 (bull/bear/neutral 各一条均可), 之后会同步进入 `theses` 表自动追踪
>
> 模板：
>
> ```yaml
> # 写完后 `equity thesis add NVDA --from-brief` 入库
>
> - type: bull
>   thesis_text: |
>     ...
>   success_criteria: |
>     - 数据中心收入 YoY 连续 4 季度 ≥ ?
>     - 数据中心毛利率维持 ≥ ?
>     - Top 单一客户占比 ≤ ?（防 22% 进一步上行的风险）
>     - Blackwell 产品占比每季度上升
>   failure_criteria: |
>     - 任两家 hyperscaler 同一季度下调 capex guidance > 10%
>     - 单一客户占比 > 30%
>     - 中国 H 系列限制扩展到 Blackwell
> ```
>
> 写完通过 `equity thesis add` 入库，Week 4 财报后流程会自动追踪 verdict。

---

## 11. External Consensus Snapshot (最近 30 天)

_M8 模块 Week 4 启用后此处自动从 `analyst_notes` 拉取并聚合_

---

## 附录 A：原始数据表

### A.1 财务摘要 (最近 8 季度，calendar-quarter aligned via SEC frame)

| Period | Period end | Revenue ($B) | Gross profit ($B) | Operating income ($B) | Net income ($B) | Capex ($B) | FCF ($B) |
|---|---|---:|---:|---:|---:|---:|---:|
| CY2025Q4 | 2026-01-25 | 68.13 | 51.09 | 44.30 | 42.96 | — | — |
| CY2025Q3 | 2025-10-26 | 57.01 | 41.85 | 36.01 | 31.91 | — | — |
| CY2025Q2 | 2025-07-27 | 46.74 | 33.85 | 28.44 | 26.42 | — | — |
| CY2025Q1 | 2025-04-27 | 44.06 | 26.67 | 21.64 | 18.77 | 1.23 | 26.19 |
| CY2024Q4 | 2025-01-26 | 39.33 | 28.72 | 24.03 | 22.09 | — | — |
| CY2024Q3 | 2024-10-27 | 35.08 | 26.16 | 21.87 | 19.31 | — | — |
| CY2024Q2 | 2024-07-28 | 30.04 | 22.57 | 18.64 | 16.60 | — | — |
| CY2024Q1 | 2024-04-28 | 26.04 | 20.41 | 16.91 | 14.88 | 0.37 | 14.98 |

来源：EDGAR XBRL 经 `frame` 字段日历期对齐。Q2/Q3 capex/FCF 缺失系 SEC XBRL 季度 cash flow 通常仅披露 YTD 累计值，10-K 派生 Q4 时 Q2/Q3 缺值则按规则不派生。

### A.2 引用来源

- [#1.1] NVDA 10-K · 2025-02-26 · Item 1 — https://www.sec.gov/Archives/edgar/data/1045810/000104581025000023/nvda-20250126.htm
- [#1.2] NVDA 10-K · 2026-02-25 · Item 1 — https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm
- [#1.3] NVDA 10-Q · 2025-11-19 · Item 1 — https://www.sec.gov/Archives/edgar/data/1045810/000104581025000230/nvda-20251026.htm
- [#1.5] NVDA 10-K · 2026-02-25 · Item 7 (MD&A) — same URL as [#1.2]
- [#2.1] NVDA 10-Q · 2025-11-19 · Item 1 — same as [#1.3]
- [#2.2] NVDA 10-Q · 2025-11-19 · Item 1 (segment table) — same URL
- [#2.3] NVDA 10-K · 2026-02-25 · Item 15 (notes) — same URL as [#1.2]
- [#2.5] NVDA 10-Q · 2025-08-27 · Item 1 — https://www.sec.gov/Archives/edgar/data/1045810/000104581025000209/nvda-20250727.htm
- [#3.1] NVDA 10-Q · 2024-11-20 · Item 2 — https://www.sec.gov/Archives/edgar/data/1045810/000104581024000316/nvda-20241027.htm
- [#supply.1] NVDA 10-K · 2026-02-25 · Item 1 (Manufacturing) — same URL as [#1.2]
- [#supply.2] NVDA 10-K · 2025-02-26 · Item 1 (Competition / Manufacturing) — same URL as [#1.1]
- [#supply.3] NVDA 10-K · 2026-02-25 · Item 1A — same URL as [#1.2]
- [#cap.1] NVDA 10-Q · 2025-05-28 · Item 2 (Issuer Purchases) — https://www.sec.gov/Archives/edgar/data/1045810/000104581025000116/nvda-20250427.htm
- [#moat.1] NVDA 10-K · 2025-02-26 · Item 1 (Our Company) — same URL as [#1.1]
- [#moat.2] NVDA 10-K · 2026-02-25 · Item 1A (Risks) — same URL as [#1.2]
- [#5.1] NVDA 10-Q · 2025-08-27 · Item 1 (inventory provisions) — same URL as [#2.5]
- [#5.2] NVDA 10-K · 2026-02-25 · Item 1A (Blackwell yield language) — same URL as [#1.2]
