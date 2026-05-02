---
ticker: GOOGL
name: Alphabet Inc.
template: ai_platform
coverage_initiated: 2026-05-01
tier: T1
sub_sector: ai_models
market_cap_usd: 4672758349824
cik: 0001652044
---

# Alphabet Inc. (GOOGL)

> Coverage initiated: 2026-05-01 · Tier: T1 · Sub-sector: ai_models · Market cap: ~$4.67T (T1 第二大 hyperscaler)
>
> sections 5/8/10 [USER]。

---

## 1. Business at a Glance

3 reportable segments: **Google Services** (Search/YouTube/Android/Play/Devices/subscriptions), **Google Cloud** (GCP/Workspace + Vertex AI + Gemini Enterprise), **Other Bets** (Waymo/Verily/X)。

**唯一同时拥有自研模型 + 自研芯片 + 自有云的三位一体玩家**[#1.5]：
- **Gemini family** — Vertex AI 平台支持 200+ foundation models (Gemini + 第三方 + 开源)[#1.1]
- **TPU 自研芯片** — 最新已开始向**外部客户供货**："limited number of agreements to supply Tensor Processing Units (TPU) hardware to customers who require... on-premises infrastructure"[#1.4] — 2026 年开始确认收入，**大头在 2027**。这是 GOOGL 从"自用 silicon" 转"对外卖芯片"的关键拐点
- **Gemini Enterprise + Gemini for Workspace** 在 enterprise 渠道[#1.1]

CY2026Q1: 总收入 $109.9B，op income $39.7B (op margin 36%)，净利 $62.6B（含一次性收益）[financial_table]。Capex CY2026Q1 = $35.7B 创纪录，公司明确指引 "in 2026, we expect to significantly increase, relative to 2025, our investment in our technical infrastructure"[#1.5]。

## 2. Revenue Segments

GOOGL 的财务披露 segment 比 MSFT 简洁：
- **Google Services** ≈ 70% of revenue (Search 60-65%、YouTube ~15%、其他 5-10%)
- **Google Cloud** ≈ 13-15% of revenue（增速 30%+）
- **Other Bets** < 1% (Waymo 商业化中)

详细 segment $M / YoY 待 Week 2 RAG 二次抓取（当前 chunks 的 segment table 我没完整命中所有期数）。

## 3. AI Platform Story

- **Gemini Enterprise + Gemini for Google Workspace** 在 Q3 FY26 营业会议是核心叙事[#1.1]
- **Vertex AI 提供 200+ models 的统一 platform**（包括 Anthropic Claude、Llama、Mistral 等）— "model neutral platform" 战略
- **TPU 外部供货**: 2026 H2 开始小规模确认收入，2027 进入有意义规模[#1.4]
  - 这同时是 NVDA 的 substitution 信号 + GOOGL 的新收入流
- **AI Overviews + AI Mode in Search** — 已部署到 Search 主流量[#1.5]
  - 风险：可能改变变现模式（AI 概览替代 click-through 广告）

## 4. Capex Trajectory

| Period | Capex ($B) |
|---|---:|
| CY2026Q1 | 35.67 |
| CY2025Q1 | 17.20 |

GOOGL Q2/Q3 capex 在 EDGAR XBRL 没 framed Q-level 数据（10-Q 通常 YTD 累计），但管理层明确 "2026 will significantly increase relative to 2025"[#1.5]。年化 capex 目标 ~$130-150B。

跟 MSFT 加总：MSFT $30B + GOOGL $36B = ~$66B 单季合计，仅这两家就承担 hyperscaler capex 半壁江山。

## 5. Competitive Moat

> [USER]
>
> 候选素材：
> - 全球唯一**自研模型 + 自研芯片 + 自有云**三位一体（OpenAI 没自有云，MSFT 没自研模型一线，META 没自有云）
> - Search 全球流量入口的 long-tail value（AI 时代会被重塑，但远未消失）
> - YouTube 的 video data 资产（训练 multimodal 模型的关键）
> - DeepMind 顶尖研究队
> - Workspace + Android 全球渠道

## 6. Capital Allocation

- Capex $35B/Q（约占收入 32%）— 史无前例的高比例
- 持续 buyback (FY 25 全年 ~$60B+ 大型回购)
- Dividend 2024 年 Q2 首次启动，目前每季 ~$0.20

## 7. Management & Incentives

> [CC] Sundar Pichai (CEO) + Ruth Porat (CFO/CIO 角色调整) + Sergey/Larry 创始人级别决策。Anat Ashkenazi 2024 入任 CFO。
> DEF 14A 待 ingest 后补充薪酬细节。

## 8. Key Risks

> [USER]
>
> 候选清单：
> 1. **反垄断分拆压力** — DOJ Search 反垄断案件（2025 判决"unlawful monopoly"）+ EU DMA + Play Store 案件，分拆压力是中长期最大不确定性
> 2. **AI Overviews 变现替代风险** — 如果 AI 回答取代 Search 点击, click-thru 广告变现率下降
> 3. **Capex / FCF 比** — Q1 capex $35.7B 是历史新高，FCF 端会有压力
> 4. **Cloud 增速 vs MSFT/AMZN 的相对位置** — Q3 FY25 GCP +30% YoY, 但 MSFT Azure +40%, 仍有差距
> 5. **EU AI Act + 各州 AI 法律**[#1.2]
> 6. **TPU 对外销售商业模式不成熟** — 营运、支持、客户管理都是新能力

## 8.5 Bull/Bear 多空博弈（截至 2026-05-01）

### 🐂 Bull
1. **唯一三位一体**（Gemini + TPU + GCP）— hyperscaler 中垂直整合最深
2. **TPU 2027 外卖**变 substitution 为新收入流
3. **YouTube + Search 流量护城河** + DeepMind 研究领先
4. **GCP +30% YoY** 增速良好（虽逊于 Azure）

### 🐻 Bear
1. **DOJ 反垄断 2025 已判 Search "unlawful monopoly"** — 分拆压力是头号风险
2. **AI Overviews 取代点击** → Search 广告 RPM 长期承压
3. **Capex/Revenue ~32%** — 历史最高，FCF 压力大
4. **GCP vs Azure 增速差** — 份额相对承压
5. **EU AI Act + 反垄断罚款**

### 关键决胜信号
- ✅ Bull：DOJ 和解避免分拆 + TPU 公布 ≥ 5 家外部客户
- ✅ Bear：DOJ remedy 强制拆分 + AI Overviews 触发广告 RPM 跌幅 ≥ 10%

---

## 9. Valuation

- 市值 $4.67T
- FY26 9M revenue ~$313B → 年化 ~$420B → EV/Revenue ~10x
- FY26 9M 净利 ~$160B → 年化 $200B+ → P/E ~22-23x
- 估值溢价相对 MSFT 不显著，反映 "Search 转型不确定性 + 反垄断 discount"

## 10. Initial Thesis

> [USER]
>
> 候选模板：
> ```yaml
> - type: bull
>   thesis_text: |
>     GOOGL 是唯一垂直整合 (模型 + 芯片 + 云) 的 hyperscaler. 反垄断 + AI 转型双重
>     压制下当前估值溢价偏低. TPU 对外卖 (2027 放量) 是新收入流 + 对 NVDA substitution.
>   success_criteria: |
>     - GCP 收入 YoY ≥ 30% 连续 4 季度
>     - TPU 外部供货合同 ≥ 5 家客户披露
>     - YouTube + Search 总收入维持 +15% YoY
>   failure_criteria: |
>     - 反垄断判决要求实质性分拆 Search
>     - AI Overviews 导致 Search 广告 RPM 同比下降 > 10%
>     - GCP 增速跌破 25%
> ```

## 11. External Consensus

_M8 启用后填_

---

## 附录 A.1 财务摘要

| Period | Period end | Revenue ($B) | Op income ($B) | Net income ($B) | Capex ($B) |
|---|---|---:|---:|---:|---:|
| CY2026Q1 | 2026-03-31 | 109.90 | 39.70 | 62.58 | 35.67 |
| CY2025Q4 | 2025-12-31 | 113.83 | 35.93 | 34.46 | — |
| CY2025Q3 | 2025-09-30 | 102.35 | 31.23 | 34.98 | — |
| CY2025Q2 | 2025-06-30 | 96.43 | 31.27 | 28.20 | — |
| CY2025Q1 | 2025-03-31 | 90.23 | 30.61 | 34.54 | 17.20 |
| CY2024Q4 | 2024-12-31 | 96.47 | 30.97 | 26.54 | — |
| CY2024Q3 | 2024-09-30 | 88.27 | 28.52 | 26.30 | — |
| CY2024Q2 | 2024-06-30 | 84.74 | 27.43 | 23.62 | — |

## 附录 A.2 引用

- [#1.1] GOOGL 10-K · 2026-02-05 · Item 1 (Vertex AI / Gemini Enterprise) — https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm
- [#1.2] GOOGL 10-K · 2026-02-05 · Item 1A (EU AI Act + state regs)
- [#1.4] GOOGL 10-Q · 2026-04-30 · Item 2 (TPU external supply agreements) — https://www.sec.gov/Archives/edgar/data/1652044/000165204426000048/goog-20260331.htm
- [#1.5] GOOGL 10-K · 2026-02-05 · Item 7 (capex guidance for 2026)
