---
ticker: CEG
name: Constellation Energy Corporation
template: utility
coverage_initiated: 2026-05-01
tier: T1
sub_sector: power
market_cap_usd: 111517917184
cik: 0001868275
---

# Constellation Energy Corporation (CEG)

> Coverage initiated: 2026-05-01 · Tier: T1 · Sub-sector: power · Market cap: ~$111.5B
>
> 产出说明：sections 1-4、6、9、11 由 CLI 数据 + Claude Code 生成；sections **5、7、8、10 标 `[USER]` 必须本人填写**。

---

## 1. Business at a Glance

CEG describes itself as **"the nation's largest producer of carbon-free energy and a supplier of energy products and services"**[#1.5]. Generating mix: nuclear, wind, solar, natural gas, hydroelectric. Sells electricity, natural gas, and energy-related products to distribution utilities, municipalities, cooperatives, commercial, industrial, public sector, and residential customers[#1.5].

**Five reportable segments** (geographic / market organization, not by fuel type)[#1.5]:
- Mid-Atlantic (PJM)
- Midwest (PJM / MISO)
- New York (NYISO)
- ERCOT (Texas, after Nov 2023 STP acquisition)
- Other Power Regions

CEG was spun off from Exelon in 2022 to separate competitive generation from regulated utilities. The company's core asset is the **largest US nuclear fleet (~22 GW capacity, 14 stations / 25 units)**, which produced **183 TWh of zero-emissions electricity in 2025**—enough to power ~16M homes[#1.2]. Total electric supply 2025: 204,944 GWh owned + 63,999 GWh purchased = 268,943 GWh[#1.2]. Nuclear was 68% of total electric supply in 2025 (vs 67% in 2024, 65% in 2023)[#1.2].

**Best-in-class operator metric**: nuclear capacity factor 94.7% in 2025 (94.6% 2024, 94.4% 2023)—**~4 percentage points above industry average annually since 2013**[#1.2]. Refueling outage duration: 22 days (2025), 19 days (2024), 21 days (2023), vs industry averages of 33 / 38 / 38 days[#1.2].

Joint-ownership structure: CEG wholly owns most stations except for undivided interests in 5 jointly-owned plants—Quad Cities (75%), Peach Bottom (50%), Salem (42.59%), NMP Unit 2 (82%), STP (44%)[#1.2]. PSEG operates Salem; STPNOC operates STP.

---

## 2. Generation Mix & Capacity

### Owned generation (2025)

CEG's 2025 10-K Item 2 lists detailed station-level capacity[#1.2]. Headline: ~22 GW nuclear is the dominant asset; remainder is wind, solar, gas, hydro.

| Source | 2025 production share | Note |
|---|---:|---|
| Nuclear | ~68% of supply | 14 stations, 25 units, ~22 GW |
| Wind / Solar / Hydro | balance of carbon-free | Conowingo Hydroelectric Project (re-licensed Sep 2025[#dc.2]) |
| Natural gas / oil | balance | Used to firm renewables and meet supply commitments when nuclear capacity factor dips[#1.4] |

Total owned electric supply: **204,944 GWh** (2025), **208,434 GWh** (2024), **202,474 GWh** (2023)[#1.2, #1.3].

### Notable expansions

- **Crane Clean Energy Center restart** (formerly TMI Unit 1, retired 2019): ~835 MW carbon-free capacity. **20-year PPA with Microsoft** signed Sep 2024 to take full output, supporting Microsoft's PJM data center clean energy goals[#1.2]. Subject to NRC review + permits + license renewal. **DOE Office of Energy Dominance Financing $1.0B loan guarantee** issued Nov 2025 (Federal Financing Bank, mature Oct 2055, 37.5 bps over Treasuries)[#dc.2]. Cash from operations funds remaining capex[#dc.2].
- **Clinton Clean Energy Center**: **20-year PPA with Meta** signed June 2025 for full output, beginning June 2027[#dc.2]. Will expand Clinton's clean output by 30 MW through plant uprates (complete 2029). Uprates expected to qualify for IRA technology-neutral clean electricity PTC (45Y)[#dc.2].
- **STP acquisition** (Nov 2023): added 44% interest in South Texas Project nuclear (jointly owned with CPS Energy 40%, Austin Energy 16%). May 2024 settlement requires CEG to sell 2% interest to CPS[#1.3].
- **Conowingo Hydroelectric**: license renewal cleared Sep 2025 after settlement with MDE / Riverkeepers[#dc.2].

---

## 3. Datacenter / Hyperscaler Exposure

CEG is **the most explicit AI-datacenter "卖铲人" pure-play in US large-cap utility space**, evidenced by:

| PPA | Counterparty | Capacity | Term | Status (as of FY26 10-K) |
|---|---|---|---|---|
| Crane Clean Energy Center (TMI Unit 1 restart) | Microsoft | ~835 MW | 20 years | DOE $1B loan guarantee secured (Nov 2025); regulatory approval ongoing[#1.2, #dc.2] |
| Clinton Clean Energy Center (existing + 30 MW uprate) | Meta | full plant + 30 MW uprate | 20 years (from June 2027) | Signed June 2025[#dc.2] |

**Regulatory tailwinds explicitly cited by management**[#dc.2]:
- **One Big Beautiful Bill Act** (signed July 2025): preserves IRA tax credits for nuclear; enhances credits to allow advanced nuclear to qualify for "energy communities bonus adder"; preserves CCUS credits for natural gas; preserves geothermal/other credits—"reinforces the long-term economic viability of our nuclear generation assets"
- **PJM market reform** (urged by National Energy Dominance Council Jan 2026): proposed tariff revisions for revenue certainty, residential customer protection, **cost allocation to data centers via Reliability Backstop Auctions**, improved load forecasting for large loads, faster generator interconnection studies
- **FERC December 2025 order** on co-located load: PJM tariff found unjust/unreasonable for lacking clarity on serving co-located load; behind-the-meter generation netting rules deemed no longer just; 3 new transmission services to be developed in 2026 compliance filings (interruptible NITS, permanent firm contract demand, non-firm contract demand)—**directly relevant to data-center-adjacent generation deals**

These three regulatory threads compound: tax credit certainty (OBBBA) + market structure clarification (PJM/FERC) + already-signed PPAs (Microsoft, Meta) form CEG's coherent AI thesis.

> [CC] Additional disclosure on hyperscaler revenue % is not in retrieved chunks; Q4 FY26 earnings call transcript would clarify (TODO Week 2 transcripts ingest)

---

## 4. Power Price & Hedge Position

> [CC] 详细 hedge ratio / 实现电价披露需要 Item 7A (Quantitative/Qualitative Market Risk) + earnings call。本批 chunks 未直接命中，留 placeholder。当前 RAG 检索到的 risk-factor 段提及:
>
> - "Lower capacity factors could decrease our revenues and increase operating costs by requiring us to produce additional energy from our natural gas and oil-fueled facilities or purchase additional energy in the spot or forward markets"[#1.4] — 商品价格风险存在
> - 雷曼式风险监控（NRC 限额、Price-Anderson Act $500M/site 强制保险）见第 8 条风险段
>
> 后续 Week 2 transcripts ingest 后用 `equity ask "CEG hedge ratio realized power price"` 补充。

---

## 5. Competitive Moat

> [USER] 由你来写
>
> 候选素材：
> - 美国最大核电运营商（22 GW），新建几乎不可能（前文 §6.5 sector doc 写过：建一座新核电站 ~10y + 政治阻力）
> - 长期 PPA 锁定（已签 Microsoft 20y + Meta 20y），现金流可见度极高
> - 行业最佳容量因子（94.7%）+ 最快 refueling outage（22d vs 行业 33-38d）— 运营优势可量化
> - OBBBA 锁定 IRA 核电税收抵免，政策风险中期降低
> - PJM 市场改革倾向于"发电方"利好

---

## 6. Capital Allocation (10Y)

> [CC] 现有 RAG 检索段集中在 Microsoft PPA / DOE loan / Meta PPA / regulatory 等业务侧, 资本分配 (capex / dividend / buyback) 段命中较少. 已在 chunks 里看到的:
>
> - **Crane restart 资本来源**：DOE $1.0B 无担保贷款 (37.5 bps over Treasuries, mature 2055) + cash from operations[#dc.2] —— 重大新建用低成本债务 + 经营现金流, 不发股本
> - **Clinton 30 MW uprate**：基于现有资产改造, 远低于新建成本, 期望 PTC 抵免[#dc.2]
> - **季度财务表（A.1）**：Q1 capex ~ $0.81B (CY2025Q1), $0.74B (CY2024Q1)。Q4 派生 capex CY2024Q4 = $1.83B, CY2025Q4 = $2.14B
> - **季度 FCF**：CY2025Q4 = +$1.99B 派生; Q1 通常为 -$0.7B 至 -$1.5B 经营现金流 + 大额 capex 季节性影响
>
> Week 2 后续 ingest CEG DEF 14A + 季度 transcripts 补 dividend / buyback 完整图景.

---

## 7. Regulatory & Policy

> [USER] 由你来写
>
> 关键议题（来自 chunks）：
> - **OBBBA**（Jul 2025 签署）— IRA 核电 PTC 锁定 + 高级核电 bonus adder + CCUS / 地热抵免, 整体利好
> - **PJM 容量市场改革**（NEDC + 各州长 2026-01 推动）— 引入 Reliability Backstop Auctions + 给 datacenter 直接成本分摊 + 改善 large load 预测
> - **FERC co-located load 命令**（Dec 2025）— PJM 现行 BTM netting 规则被推翻; 三种新 transmission 服务在 2026 形成
> - **Conowingo 水电 license renewal** 已于 2025-09 settled
> - **Crane DOE $1B loan guarantee**（Nov 2025）— 带政府背书的核电低成本融资范例
> - **NRC 监管 / Price-Anderson Act** — 长期存在, 没有近期变化

---

## 8. Key Risks

> [USER] 列出核心风险
>
> 候选清单（来自 chunks）：
>
> 1. **核电容量因子下降风险**（10-K Item 1A）— 计划性 refueling outage 一般 18-24 个月一次, 任何延长或非计划停机都会要求 CEG 用更贵的 gas/oil 发电或现货市场补缺[#1.4]
> 2. **NRC 监管风险** — 任何机组许可证未续 / 安全事件都可能引发计划外关停[#1.4]
> 3. **核燃料质量** — 影响运营效率, 可能加速摊销 / 增加 outage 成本[#1.4]
> 4. **核电主要事故风险** — Price-Anderson Act 强制保险 $500M/site, 行业 mutual NEIL 提供 property + accidental outage; 超过 $16.3B 的单事件由国会决定追加[#1.4]
> 5. **数据中心需求增速不及预期** — 管理层全部围绕 AI capex 周期叙事, 一旦 hyperscaler capex 减速会扭曲核心 thesis (与 macro thesis ai_capex_super_cycle 高度相关)
> 6. **PJM / FERC 监管走向反复** — 当前在向"发电方"友好倾斜, 但 2026 年的 FERC compliance filings 与州层博弈可能反向
> 7. **利率上行 → 高股息 / 长久期资产估值压缩** — DOE 贷款利率虽锁定低利差, 但市场对 CEG estimate 的 discount rate 敏感

---

## 8.5 Bull/Bear 多空博弈（截至 2026-05-01）

### 🐂 Bull
1. **美国最大核电运营商**（22 GW，14 站 25 机组）+ **行业最佳 capacity factor 94.7%**
2. **Microsoft TMI 重启 + Meta Clinton 共 ~1.5 GW 20 年 PPA** 锁定现金流可见度
3. **OBBBA (2025-07) 锁定 IRA 核电 PTC** + 高级核电 bonus adder
4. **DOE Office of Energy Dominance $1B 担保贷款** — 政府背书的低成本融资范例
5. **PJM 改革倾向于发电方** + FERC 12/2025 co-located load 命令为新建 PPA 创造监管确定性

### 🐻 Bear
1. **EV/EBITDA ~17x** 高于历史中位 ~10x — 任何 PPA 流停滞都会触发 derate
2. **核电运营事故风险**（虽 capacity factor 高但小概率事件影响巨大）
3. **NRC 监管风险** — 任何机组 license 不批 / 重大延期都会冲击
4. **数据中心建设进度风险** — Microsoft / Meta PPA 都依赖 hyperscaler 自身按计划部署 datacenter；如果 ai_capex_super_cycle 减速则 take-or-pay 反向风险
5. **利率上行**对长期 PPA 类现金流估值敏感
6. **后续 PPA 流速度不确定** — 当前 thesis 隐含 12 个月内再签新 PPA

### 关键决胜信号
- ✅ Bull：12 个月内再签 ≥ 1 份 hyperscaler 10y+ PPA + 核电 capacity factor ≥ 94%
- ✅ Bear：核电单季 capacity factor < 90% / NRC 不批 Crane / hyperscaler 推迟 datacenter 启动

---

## 9. Valuation

> [CC] MVP 阶段尚未对接外部估值 API, 当前快照基于 yfinance + 已入库财务:
>
> **Snapshot** (2026-05-01):
> - 市值 ~ $111.5B
> - FY2025 (CY2025 four quarters) revenue ≈ $22.66B
> - FY2025 net income ≈ $2.32B (4 季合计)
> - 简易 P/S ≈ 4.9x, 简易 P/E ≈ 48x
>
> **历史参考**（从 §power_for_ai sector doc）:
> - CEG 上市以来 EV/EBITDA 中位 ~10x, 2024 高点 ~17x（核电溢价主导）
>
> **估值的核心争议**: CEG 当前估值定价的是 (a) 已签 Microsoft + Meta PPA 的现金流可见度 + (b) 后续 PPA 流持续开闸 + (c) PJM 容量市场改革的二次驱动。任一线索失败都会 derate.
>
> Week 3 完成 `equity compare CEG,VST,TLN` 后此处自动填入 peer comps + percentile.

---

## 10. Initial Thesis

> [USER] 写下你启动覆盖时的核心论点
>
> 模板:
>
> ```yaml
> - type: bull
>   thesis_text: |
>     CEG 是 AI 数据中心电力主题的最高质量上市标的, 已签 Microsoft + Meta 共两份 20-year PPA 形成可见现金流, OBBBA 锁定 IRA 抵免后政策不确定性下降, PJM 改革方向向发电倾斜.
>   success_criteria: |
>     - 12 个月内再签至少 1 份 hyperscaler PPA
>     - 核电容量因子维持 ≥ 94%
>     - 已签 PPA 占总产能 ≥ ?% (目前需测算)
>     - PJM 容量拍卖价格 YoY 维持上行
>   failure_criteria: |
>     - 任一已签 PPA 因 NRC 不批 / 重大延期被实质重谈
>     - 核电单季度 capacity factor < 90%
>     - PJM 改革方向反转 (e.g. 限制 capacity 价格上行)
>     - 数据中心 build-out 实际进度大幅落后 (与 ai_capex_super_cycle macro thesis 联动)
> ```

---

## 11. External Consensus Snapshot

_M8 模块 Week 4 启用后此处自动从 `analyst_notes` 拉取并聚合 (SeekingAlpha-CEG RSS 已配置 in `config/analyst_sources.yaml`)_

---

## 附录 A：原始数据表

### A.1 财务摘要 (最近 8 季度，calendar-quarter aligned)

| Period | Period end | Revenue ($B) | Operating income ($B) | Net income ($B) | Capex ($B) | FCF ($B) |
|---|---|---:|---:|---:|---:|---:|
| CY2025Q4 | 2025-12-31 | 5.69 | 0.60 | 0.43 | 2.14 | 1.99 |
| CY2025Q3 | 2025-09-30 | 5.70 | 1.09 | 0.93 | — | — |
| CY2025Q2 | 2025-06-30 | 5.16 | 0.95 | 0.84 | — | — |
| CY2025Q1 | 2025-03-31 | 6.11 | 0.45 | 0.12 | 0.81 | -0.70 |
| CY2024Q4 | 2024-12-31 | 4.53 | 0.97 | 0.85 | 1.83 | -3.57 |
| CY2024Q3 | 2024-09-30 | 4.77 | 1.47 | 1.20 | — | — |
| CY2024Q2 | 2024-06-30 | 4.41 | 1.10 | 0.81 | — | — |
| CY2024Q1 | 2024-03-31 | 5.26 | 0.81 | 0.88 | 0.74 | -1.46 |

来源：EDGAR XBRL 经 `frame` 字段日历期对齐。Q2/Q3 capex/FCF 缺失系 SEC XBRL 季度 cash flow 通常仅披露 YTD 累计值，10-K 派生 Q4 时 Q2/Q3 缺值则按规则不派生。

### A.2 引用来源

- [#1.2] CEG 10-K · 2026-02-24 · Item 1 (Nuclear Facilities) — https://www.sec.gov/Archives/edgar/data/1868275/000186827526000032/ceg-20251231.htm
- [#1.3] CEG 10-K · 2025-02-18 · Item 1 (Nuclear Facilities) — https://www.sec.gov/Archives/edgar/data/1868275/000186827525000023/ceg-20241231.htm
- [#1.4] CEG 10-K · 2025-02-18 · Item 1A (Risks Related to Nuclear Operations) — same URL as [#1.3]
- [#1.5] CEG 10-Q · 2025-11-07 · Item 2 (Executive Overview) — https://www.sec.gov/Archives/edgar/data/1868275/000186827525000092/ceg-20250930.htm
- [#dc.2] CEG 10-K · 2026-02-24 · Item 7 (Significant Transactions and Developments / OBBBA / PJM market reform / FERC order) — same URL as [#1.2]
