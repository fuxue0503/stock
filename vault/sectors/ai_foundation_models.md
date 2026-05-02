---
sector: ai_models
name: AI Foundation Models
last_updated: 2026-05-01
covered_companies: [MSFT, GOOGL, META, AMZN, AAPL]
linked_macro_theses: [ai_capex_super_cycle]
---

# Sector: AI Foundation Models

> Last updated: 2026-05-01 · T1 covered: 3 (MSFT / GOOGL / META) · T2: 3 (AMZN / AAPL / BIDU)

## 1. Definition & Boundaries

**纳入**：
- Hyperscaler 平台与自研模型（MSFT-OpenAI、GOOGL-Gemini、META-Llama）
- 自研 AI 加速器（GOOGL-TPU、META-MTIA、AMZN-Trainium/Inferentia）
- 这些公司各自整合 模型 + 平台 + 应用 的全栈策略

**不纳入**：
- 纯私有公司（OpenAI、Anthropic、xAI、Mistral）
- 模型应用层 SaaS（属 ai_apps）
- AI 硬件供应商（属 ai_hardware）

**赛道特点**：上市纯玩家少，大部分价值在私有公司。上市公司主要通过"间接敞口"参与：
- **MSFT** = OpenAI 大股东 + Azure AI infra + Copilot 全产品集成
- **GOOGL** = Gemini 自研 + DeepMind + TPU 全栈 + Cloud
- **META** = Llama 开源 + 内部应用集成 + MTIA 自研

## 2. Players

### T1（深度覆盖）
| Ticker | Position | Why T1 |
|---|---|---|
| MSFT | OpenAI 49% 股权 + Azure + Copilot 全线 | AI 全栈最完整商业化样本 |
| GOOGL | Gemini + DeepMind + TPU + GCP | 唯一自研芯片 + 自研模型 + 自有云三位一体 |
| META | Llama 开源 + 自研 MTIA | 开源策略 / 商业模式实验场 |

### T2（监测）
| Ticker | Position |
|---|---|
| AMZN | Anthropic 大股东 + Bedrock + Trainium/Inferentia |
| AAPL | 端侧 AI (Apple Intelligence) + 与 OpenAI/Google 合作 |
| BIDU | 中国 AI 市场代理 (Ernie + 文心) |

## 3. Value Chain

```mermaid
flowchart LR
    Compute[AI 算力 GPU/TPU/Trainium] --> Train[训练 / 后训练]
    Data[数据资产 + RLHF] --> Train
    Train --> Models[Foundation Models]
    Models -->|API| Cloud[Azure/GCP/AWS]
    Models -->|App| Consumer[Copilot / Bard / Meta AI]
    Models -->|License| Enterprise[企业 deploy]
    Models -->|Open| OSS[Llama / Mistral 衍生]
```

## 4. Key KPIs

| KPI | 定义 | 期望来源 |
|---|---|---|
| `ai_capex_ratio` | AI 相关 capex / 总 capex | 业绩会披露 |
| `ai_revenue_share` | AI 收入占比及增速 | 公司披露 (各家口径不同) |
| `tokens_processed` | 月活推理量 (tokens) | 部分公司披露 |
| `top_customer_concentration` | 大客户集中度 (Azure-OpenAI 是关键风险) | 估算 |
| `model_iteration_pace` | 模型迭代节奏 + benchmark 表现 | 公开榜单 |

## 5. Porter's Five Forces

- **进入门槛**：训练成本 ($100M-$1B) + 顶尖人才 + 数据 + 算力 = 极高
- **供应商议价**：NVDA 对训练芯片有绝对议价权；TSM CoWoS 是物理瓶颈
- **客户议价**：B2C 应用层切换成本低；B2B / Enterprise 中等（数据集成与 fine-tuning 增加 stickiness）
- **替代品**：开源模型（Llama/Mistral）是闭源模型的天花板压制力量
- **行业内竞争**：极激烈，Top 4-5 模型差距 < 6 个月

## 6. Market Size

- AI infra capex 2024-2026 hyperscaler 合计：从 $200B 到 $400B+ 区间（线性外推）
- AI-related cloud/SaaS 收入 2026E < $50B（多源估算）
- 与硬件赛道 ~ 50:50 价值分配的猜想，但具体数字一致性差
- **CUSTOM:hyperscaler_capex** 系列已自动追踪（CY2025Q1 $71.9B → CY2026Q1 $129.8B = +80% YoY）

## 7. Competitive Structure

- 闭源前沿：OpenAI / Anthropic / Google DeepMind 三家差距 < 6 个月
- 开源：Llama 是唯一接近闭源 SOTA 的开源系，Mistral / DeepSeek 跟进
- 应用集成：MSFT (Office Copilot)、GOOGL (Workspace + 搜索)、META (WhatsApp/Instagram) 各占应用渠道
- 中国市场：BIDU/通义/Kimi/智谱 完全独立生态

## 8. Cycle vs Secular

- **Secular**：AI 应用渗透率 < 10%，10 年级长期成长
- **Cycle**：训练成本拐点（scaling law 衰减）+ 数据上限 + 推理 ROI 是潜在风险点
- **Inflection 信号**：任两家 hyperscaler 同一季度 capex 下调 > 10% → 失败信号 (linked to `ai_capex_super_cycle`)

## 9. Valuation Anchors

- MSFT EV/Revenue 历史中位 ~10-12x，2024-25 升至 ~15x
- GOOGL EV/Revenue 历史中位 ~6-7x，2024-25 ~8-9x
- META EV/Revenue 历史中位 ~5-7x，2024-25 ~7-9x
- Cloud-AI 业务的 ARPU 提升能否抵消 capex 增长是关键

## 10. Linked Macro Theses

- **ai_capex_super_cycle** (#1) — 4 家 hyperscaler 合计 capex YoY ≥ 25%。**已用 CUSTOM:hyperscaler_capex 系列追踪：CY2026Q1 = $129.8B vs CY2025Q1 = $71.9B (+80%)，决定性满足 success criterion**。
  - 关联系列：`CUSTOM:hyperscaler_capex`, `EIA:ELEC.GEN.ALL-US-99.M`
  - 关联赛道：本赛道 + ai_hardware + power（向下游硬件 + 电力外溢）

## 11. Cross-company Comparison

> Week 3 `equity compare` 渲染入 dashboard `/sectors/ai_models` 自动填充

主要对比维度：
- AI capex 占总 capex 比
- AI 收入披露口径 + 增速
- 自研芯片 internal 用量比例
- 模型团队规模 / 论文产出

## 12. Open Questions

1. **OpenAI 对 MSFT Azure 的 dependency** 何时被打破 / 重塑（OpenAI 自建 stargate 数据中心是关键变量）
2. **Gemini vs GPT vs Claude 在 enterprise 市场的份额** — 当前各家都说"快速增长"但绝对值披露稀少
3. **Llama 开源 vs 闭源差距** — META 商业化路径是否能 monetize 开源
4. **Apple Intelligence 端侧路径** — 是 iPhone 升级周期催化剂还是边际功能
5. **中国 AI 模型独立生态对全球价值链的影响** — BIDU/Alibaba/字节系是否在某些垂直胜出

## 13. Recent External Consensus Themes

> Week 4 启用后由 `equity consensus ai_models` 自动聚合
