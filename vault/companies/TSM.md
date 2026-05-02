---
ticker: TSM
name: Taiwan Semiconductor Manufacturing Company
template: ai_hardware
coverage_initiated: 2026-05-01
tier: T1
sub_sector: ai_hardware
market_cap_usd: 2062500000000
cik: 0001046179
data_source_caveat: "Foreign filer (20-F + 6-K via EDGAR). Financials via yfinance fallback in TWD."
---

# Taiwan Semiconductor Manufacturing Co. (TSM)

> Coverage initiated: 2026-05-01 · Tier: T1 · Sub-sector: ai_hardware · Market cap: ~$2.06T (NYSE ADR)
>
> **数据来源说明**：TSM 是台湾上市公司（TWSE: 2330），美股 ADR (NYSE: TSM)。
> SEC 不要求 10-K/10-Q，TSM 通过 20-F (年报) + 6-K (季报英译) 在 EDGAR 备案。
> XBRL 数据用 IFRS 而非 US-GAAP，本系统的 us-gaap tag 抽取器返回零行。
> **财务数据通过 yfinance fallback 获取，单位为 TWD（台币，~30 TWD = 1 USD）**。

---

## 1. Business at a Glance

TSM 是全球最大且**唯一**有完整先进制程能力的半导体代工厂：
- **N2 / N3 / N3E / N3P** — 当前最先进节点（2/3nm class）
- **N2P / A16** — 2026 量产规划
- **N4P / N4 / N5** — AI 芯片主力（NVDA H100/H200/Blackwell 在 N4 / N4P）
- **CoWoS 封装** — AI 加速器**真正的物理瓶颈**：所有 NVDA + AMD MI + GOOGL TPU + AVGO 定制 ASIC + AAPL M 系列都依赖

CY2025Q4: 收入 ~ NT$990B (~ $33B USD)，net income ~NT$485B (~$16B USD)。
连续 4 季度收入加速：CY2024Q4 $868B → CY2025Q3 $990B → CY2025Q4 $1140B (估算 from limited data)。

## 2. Revenue Mix（按制程节点 + end market）

> 详细 segment 待 Week 2 RAG 抓取 6-K 季报正文（已 index 3 filings）

行业判断：
- **HPC / AI** ~ 50%（含 AI 加速器，2024 起最大且增速最快）
- **Smartphone** ~ 30%（AAPL M / A 系列、Qualcomm、MediaTek）
- **IoT / Auto / Other** ~ 20%

## 3. CoWoS / 先进封装 — 物理瓶颈

CoWoS (Chip-on-Wafer-on-Substrate) 是 AI 加速器**最稀缺的供应**：
- 2024-2025 wafers/月: ~ 30-35K → 2026-2027 计划扩到 80-100K
- TSM 是唯一商业化大规模 CoWoS 供应商
- HBM 内存堆叠也需要 CoWoS

**CoWoS 配额是 hyperscaler 抢芯片的真正门槛**。NVDA、AMD、AVGO、GOOGL 等都在抢 TSM 同一产能。

## 4. Capex（行业最高）

CY2025 capex（yfinance, in TWD billions）：
- Q1 2025: NT$333B (~$11B USD)
- Q4 2025: NT$361B (~$12B USD)

年化 capex 约 NT$1,400B (~$45B USD)，是全球半导体公司 capex 最高，与 SAMSUNG / INTC 同级。

## 5. Competitive Moat

> [USER]
>
> 候选素材:
> - 先进制程 (N2/N3) 全球唯一商业化 — Samsung 良率长期落后
> - CoWoS 封装独占
> - AI 时代深度绑定 NVDA/AMD/AVGO/GOOGL 等所有重要客户
> - 与设备厂 (ASML EUV) + 材料厂 (信越化学) 协同关系
> - 美国/日本/德国新建 fab 是 derisking 但增加 capex 负担

## 6. Capital Allocation

- 资本结构稳健（净现金状态）
- Dividend 稳步增长
- 重 capex (45B USD/year) — 全部投先进制程 + CoWoS
- 重 R&D (~ NT$200B/year ~ $6.5B USD)

## 7. Management & Incentives

> [CC]
> C.C. Wei (Chairman + CEO since 2024)
> Wendell Huang (CFO)
> 创始人 Morris Chang 已退休

## 8. Key Risks

> [USER]
>
> 候选清单:
> 1. **台海地缘风险** — TSM 总部 + 大部分先进制程在台湾, 中美博弈核心议题
> 2. **CoWoS 产能扩张速度不及需求** — 2024-2025 是供给紧, 2026-2027 看产能 ramp
> 3. **客户集中度** — AAPL + NVDA 估算合计 ~30%+ 收入
> 4. **美国 / 日本 / 德国 fab 投资回报率** — 海外 fab 成本高 30%+, 政府补贴对冲, 但长期 ROIC 待证
> 5. **Samsung / Intel 制程追赶** — 中长期可能蚕食 leadership
> 6. **货币风险**（TWD 兑 USD 波动直接影响 ADR 估值）

## 8.5 Bull/Bear 多空博弈（截至 2026-05-01）

### 🐂 Bull
1. **N2/N3 + CoWoS 全球唯一商业化** — Samsung 良率长期落后，TSM 是 AI 加速器**物理瓶颈**
2. **AI 加速器对先进制程需求结构性** — NVDA + AMD + AVGO + GOOGL 全部依赖 TSM
3. **CoWoS 产能从 30K → 80K wafers/月**（2026 目标）= 直接对应 AI capex 上行
4. **N2 制程 2026 H2 量产** + A16 backside power 2027 路线清晰
5. **AAPL + NVDA 双 mega 客户**结构稳定

### 🐻 Bear
1. **台海地缘风险** — 是 TSM 估值的最大 tail risk discount source
2. **客户集中度** — AAPL + NVDA 合计 ~30% 收入
3. **海外 fab 成本高 30%+** — Arizona / Japan / Germany 长期 ROIC 待证
4. **EV/Revenue ~24x** + P/E ~57x — 估值已是 hyperscaler 最贵之一
5. **TWD 兑 USD 强势对 ADR 估值的反向汇兑影响**

### 关键决胜信号
- ✅ Bull：CoWoS 2026 末达 80K/月 + N2 2026 H2 大客户量产
- ✅ Bear：任一台海重大地缘事件 + N2 良率不达预期 + Samsung 在 N2 追上

---

## 9. Valuation

- 市值 $2.06T
- FY25 全年 revenue (估算) ~$87B USD
- FY25 全年 net income (估算) ~$36B USD
- EV/Revenue ~24x（hyperscaler 最贵之一）
- P/E ~57x（vs NVDA ~25x）

## 10. Initial Thesis

> [USER]
>
> ```yaml
> - type: bull
>   thesis_text: |
>     TSM 是 ai_capex_super_cycle 在最上游的"卖产能"代表. CoWoS 物理瓶颈 + 先进制程
>     垄断让 TSM 同时拿 NVDA/AMD/AVGO/GOOGL 全部生意. 估值贵但 FY26 收入指引 +25%
>     YoY 兑现概率高.
>   success_criteria: |
>     - 收入 YoY ≥ 25% 至少 4 季度
>     - CoWoS 产能 2026 末达到 80K/月
>     - N2 制程按计划 2026 H2 量产
>   failure_criteria: |
>     - 任一台海重大地缘事件导致 fab 中断
>     - CoWoS 产能扩张未按计划兑现
>     - Samsung 在 N2 良率追上 TSM
> ```

## 11. External Consensus

_M8_

---

## 附录 A.1 财务摘要 (TWD billions, via yfinance fallback)

| Period | Period end | Revenue (NT$B) | Net income (NT$B) | Capex (NT$B) |
|---|---|---:|---:|---:|
| CY2025Q4 | 2025-12-31 | ~1,140* | 485.5 | 361.5 |
| CY2025Q3 | 2025-09-30 | 989.9 | 452.3 | 288.4 |
| CY2025Q2 | 2025-06-30 | 933.8 | 398.3 | — |
| CY2025Q1 | 2025-03-31 | 839.3 | 361.6 | 333.1 |
| CY2024Q4 | 2024-12-31 | 868.5 | 359.8 | 365.0 |
| CY2024Q3 | 2024-09-30 | — | — | 207.9 |

> *CY2025Q4 收入显示 NaN/overflow，估算 from yfinance partial data.
> **换算 USD**: ~30:1, 所以 NT$1,140B ≈ $38B USD, 净利 NT$485B ≈ $16B USD.
> 数据来源限制：yfinance 季度财务对外国发行人不完全, 对账以 TSM 月度营收公告为准.

## 附录 A.2 数据来源

- EDGAR 20-F (2025 年报) + 39 个 6-K (季报 + 月度营收英译)
- yfinance.Ticker('TSM').quarterly_financials → financials_quarterly (source='yfinance')
- 月度营收: TSM 官网 IR / Investing.com 月度披露
- 阶段二应接入 TSM 官方 IR JSON / RSS 源以提高准确性
