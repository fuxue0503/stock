---
ticker: AVGO
name: Broadcom Inc.
template: ai_hardware
coverage_initiated: 2026-05-01
tier: T1
sub_sector: ai_hardware
market_cap_usd: 1994600000000
cik: 0001730168
---

# Broadcom Inc. (AVGO)

> Coverage initiated: 2026-05-01 · Tier: T1 · Sub-sector: ai_hardware · Market cap: ~$2.0T

---

## 1. Business at a Glance

AVGO 是 NVDA 之外 AI 硬件赛道**第二大上市标的**。两条主业线：
- **Semiconductor solutions** — 网络芯片 (Tomahawk 以太网交换机) + 定制 ASIC (Google TPU、Meta MTIA 设计合作) + 无线 / 宽带 / 存储 RF chips
- **Infrastructure software** — VMware (2023-11 收购完成 $69B) + 历史 Symantec / CA Technologies

**AI 故事的核心**：AVGO 给 hyperscaler 设计**自研 ASIC**（XPU 系列）。NVDA 卖标准 GPU；AVGO 卖**定制 silicon**。客户名单（公开）：Google TPU 设计、Meta MTIA 设计、可能 Apple / TikTok / 字节系。

CY2025Q4: 收入 $19.3B (+30% YoY)，op income $8.56B (op margin 44%)，净利 $7.35B。
**AI semis 收入披露**：管理层多次表态 AI 相关 semis 占 datacenter / Compute & Networking segment 60%+，FY25 全年 AI 收入 ~$15B+，FY26 一致预期 $25B+。

## 2. Revenue Mix

> CY24Q4 vs CY25Q4: $14.9B → $19.3B = +30% YoY，主要驱动是 AI XPU + VMware 整合年化效应

详细 segment $M / YoY 待 Week 2 RAG 二次抓取。

注：AVGO 财年截至 11 月底（fiscal year offset），所以 EDGAR XBRL 的 frame=CY*Q* 对齐有局部错位（Q3 数据缺失，Q1+Q4 全）。这是 AVGO 财年与 calendar year 不重合的副作用。

## 3. AI Custom Silicon Story

AVGO 的差异化在 hyperscaler 市场：
- NVDA = 标准 GPU + CUDA 通用栈（适合 model training + 通用 inference）
- AVGO = 定制 ASIC + Tomahawk 网络（适合 hyperscaler 特定 workload，如 GPT-4 等已知架构的 inference）
- 客户为何选 AVGO：**3-4 倍性价比**（标准 GPU 给定特定 inference 工作负载）+ 摆脱 NVDA dependency

NVDA 的 NVLink Fusion (FY26 推) 是部分对冲 — 让 hyperscaler 把自研 ASIC 嵌入 NVDA rack，但仍是 NVDA-controlled 接口。AVGO 与 hyperscaler 直接深度绑定，不需要 NVDA 接口。

## 4. Capex

AVGO 是**轻资产 fabless** + software 模式，capex 极小（季度 $0.1-0.25B）。
区别 NVDA / AMD（也 fabless 但 R&D 投入大）— AVGO R&D / revenue 比例 ~ 18-20%，低于 NVDA 的 ~ 12% 但绝对值 $3B+/季。

## 5. Competitive Moat

> [USER]
>
> 候选素材:
> - Google TPU + Meta MTIA 等多家 hyperscaler 长期 design partnership（非短期合同）
> - Tomahawk 系列以太网交换机在 AI 网络市场份额 60%+
> - VMware 整合后构建 hyperscaler 私有云控制平面（与 AWS / Azure / GCP 公有云互补）
> - 跨 RF / wireless / storage 的多 vertical IP 组合

## 6. Capital Allocation

- VMware $69B 是史上最大半导体并购（2023 完成）
- 持续大量 buyback（FY25 ~ $20B 级）
- Dividend 高（季度 $0.59，年化 ~$2.36，4-5% yield 是 Mag 7 中最高）

## 7. Management & Incentives

> [CC]
> Hock Tan (CEO since 2006) — 极强的 capital allocation + M&A 操盘者
> Kirsten Spears (CFO)

## 8. Key Risks

> [USER]
>
> 候选清单:
> 1. **客户集中度** — Google + Meta 自研 ASIC 业务收入占比可能 > 30%；任一家削减 capex 或换厂直接冲击
> 2. **VMware 客户流失** — 收购后涨价 + 简化产品线导致部分客户转 OpenStack / 公有云
> 3. **TSM CoWoS 产能依赖**（与 NVDA 共享同一瓶颈）
> 4. **NVLink Fusion 风险** — NVDA 创造的"在 NVDA 平台里嵌入自研 ASIC" 模式如果成功，将削弱 AVGO 与 hyperscaler 的直接绑定
> 5. **欧盟反垄断对 VMware 业务**

## 8.5 Bull/Bear 多空博弈（截至 2026-05-01）

### 🐂 Bull
1. **AI XPU 收入 FY25 $15B → FY26 $25B+ (+60%)** — hyperscaler 自研 ASIC 浪潮的最大受益者
2. **Tomahawk 系列以太网交换机**在 AI 网络市场份额 60%+
3. **Google TPU + Meta MTIA** 等多家 hyperscaler 长期 design partnership
4. **VMware 整合现金流**对冲 semi 周期波动 — 软硬两条腿
5. **Hock Tan 历史最强 capital allocator** + 4-5% dividend yield 是 Mag 7 最高

### 🐻 Bear
1. **客户集中度** — Google + Meta 自研 ASIC 业务收入占比可能 > 30%
2. **NVLink Fusion 削弱 AVGO 与 hyperscaler 直接绑定** — NVDA 主动让步换 rack-level lock-in
3. **VMware 客户流失加速**（涨价 + 简化产品后 OpenStack / 公有云 substitution）
4. **TSM CoWoS 产能依赖** + 与 NVDA 抢同一瓶颈
5. **EV/Revenue ~35x** 估值已 premium

### 关键决胜信号
- ✅ Bull：AI semis YoY ≥ 50% 维持 4 季度 + 新增 hyperscaler ASIC design 公布
- ✅ Bear：任一 hyperscaler ASIC 合同被取消 / 转 NVLink Fusion + VMware ARR 流失加速

---

## 9. Valuation

- 市值 $2.0T
- FY25 (LTM ~ $58B) → EV/Revenue ~35x
- P/E forward ~30x（vs NVDA ~25x）
- 估值定价"AI XPU 持续 ramp + VMware 现金流锁定"

## 10. Initial Thesis

> [USER]
>
> ```yaml
> - type: bull
>   thesis_text: |
>     AVGO 是 ai_capex_super_cycle 在硬件层最直接的"非 NVDA"受益者. AI XPU 业务从
>     ~$15B (FY25) 到 ~$25B (FY26) 的 +60% 增长是核心叙事. VMware 提供稳定 software
>     现金流对冲 semi 周期.
>   success_criteria: |
>     - AI 相关 semis 收入 YoY ≥ 50% 至少 4 季度
>     - Tomahawk 6 / 7 系列网络交换机在 AI DC 维持 50%+ 份额
>     - VMware ARR 维持稳定
>   failure_criteria: |
>     - 任一 hyperscaler ASIC 设计合同被取消或转 NVDA NVLink Fusion
>     - VMware 客户流失加速
>     - hyperscaler capex YoY 跌破 10% (= ai_capex_super_cycle 失败)
> ```

## 11. External Consensus

_M8_

---

## 附录 A.1 财务摘要

| Period | Revenue ($B) | Op income ($B) | Net income ($B) | Capex ($B) |
|---|---:|---:|---:|---:|
| CY2025Q4 | 19.31 | 8.56 | 7.35 | 0.25 |
| CY2025Q2 | 15.95 | 5.89 | 4.14 | — |
| CY2025Q1 | 15.00 | 5.83 | 4.97 | — |
| CY2024Q4 | 14.92 | 6.26 | 5.50 | 0.10 |
| CY2024Q2 | 13.07 | 3.79 | -1.88 | — |
| CY2024Q1 | 12.49 | 2.97 | 2.12 | — |
| CY2023Q4 | 11.96 | 2.08 | 1.33 | 0.12 |
| CY2023Q2 | 8.88 | 3.86 | 3.30 | — |

> AVGO 财年截至 11 月底, EDGAR XBRL frame=CY*Q* 对齐导致 Q3 数据缺失。CY2024Q2 净利负值是 VMware 整合相关一次性 charge。
