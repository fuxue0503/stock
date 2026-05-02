---
sector: ai_apps
name: AI Applications
last_updated: 2026-05-01
covered_companies: [PLTR, CRM, NOW, ADBE, SNOW, DDOG, MDB, AI, APP, DUOL, ESTC]
linked_macro_theses: [ai_capex_super_cycle]
---

# Sector: AI Applications (Vertical / Horizontal)

> Last updated: 2026-05-01 · T1 covered: 3 (PLTR / CRM / NOW) · T2: 8

## 1. Definition & Boundaries

把 LLM 能力嵌入既有 SaaS 工作流的应用层。

**纳入**：
- 横向 Agent / Workflow 平台：PLTR (Foundry/AIP)、CRM (Einstein/Agentforce)、NOW (Now Assist)
- 创意 / 内容应用：ADBE (Firefly)
- 数据基础设施 layer："AI ready data platform" 叙事：MDB / DDOG / SNOW / ESTC
- 纯 AI 概念：AI (C3.ai) — 需谨慎判断商业落地
- 消费教育：DUOL
- 广告 AI：APP (AppLovin 模式)

**不纳入**：
- Foundation models 本身（属 ai_models）
- AI 硬件（属 ai_hardware）
- 端到端语音 / 客服 SaaS 早期阶段（监控但不深度覆盖）

## 2. Players

### T1（深度覆盖）
| Ticker | Position | Why T1 |
|---|---|---|
| PLTR | 政府 + 商业 AIP（Foundry → Apollo → AIP 完整栈）| 全栈 AI 操作系统的最强样本 |
| CRM | Einstein/Agentforce 在企业销售里的整合 | 老牌 SaaS 转型 AI 的代表 |
| NOW | Now Assist 在 ITSM/工作流中的渗透 | 工作流 AI 的最佳测试场 |

### T2（监测）
ADBE / SNOW / DDOG / MDB / AI / APP / DUOL / ESTC

## 3. Value Chain

```mermaid
flowchart LR
    LLM[Foundation Models APIs<br>OpenAI / Anthropic / Gemini] --> SaaS[SaaS 应用层]
    InternalLLM[自研 / fine-tuned LLM] --> SaaS
    SaaS --> Workflow[企业工作流嵌入]
    Workflow --> Customer[终端客户]
    DataInfra[数据基础设施<br>SNOW/DDOG/MDB] -->|enabling| SaaS
```

## 4. Key KPIs

| KPI | 定义 | 期望来源 |
|---|---|---|
| `ai_arr` | AI 相关 ARR | 业绩会 (各家口径不同) |
| `net_retention_rate` | NRR (AI 是否真的提升留存) | 公司披露 |
| `ai_feature_adoption` | AI feature 渗透率 (% 客户使用) | 业绩会 |
| `arpu_growth` | ARPU 增速 (AI 是否能涨价) | 派生 |
| `sales_cycle_change` | 销售周期变化 | 业绩会 |

## 5. Porter's Five Forces

- **进入门槛**：现有 SaaS 客户基础是最大壁垒；新进入者难复制销售网络 + 数据集成 + workflow stickiness
- **供应商议价**：LLM API 提供商（OpenAI/Anthropic）议价中等；自研减少依赖
- **客户议价**：企业客户对 AI feature 涨价敏感；需要明确 ROI 才付溢价
- **替代品**：LLM 能力上升 → 平台层可能直接吃 SaaS 价值（核心争议）
- **行业内竞争**：横向 vs 垂直、平台 vs 工具、新创 vs 老 SaaS — 市场结构未稳定

## 6. Market Size

- 全球 SaaS 市场 ~$500B (2024)，AI 渗透 < 20%
- 真正的"AI 收入"披露口径分散，各家估算 5-15% of revenue
- AI 涨价 ARPU 测试还在早期，多数 SaaS 加 AI 不收溢价（因为竞争）

## 7. Competitive Structure

- **横向**：MSFT (Copilot)、GOOGL (Workspace AI) 用 LLM 切入企业生产力
- **垂直 ITSM/CRM**：CRM、NOW 防守自有客户基础
- **数据栈**：SNOW、DDOG、MDB 各自把 AI ready data 做核心叙事
- **政府 + 防御**：PLTR 几乎垄断
- **创意**：ADBE Firefly vs Midjourney/Stability AI 持续竞争

## 8. Cycle vs Secular

- **Secular**：企业 AI 渗透 < 20%，10 年级长期成长
- **Cycle**：宏观资本支出周期（IT 预算）每 2-3 年波动
- **Inflection 信号**：
  - SaaS NRR 普跌 → 客户用 LLM 替代部分 SaaS 功能（platform 吃 SaaS 价值）
  - LLM 通用能力 vs 垂直 SaaS 性价比的比较

## 9. Valuation Anchors

- AI-native 估值溢价：PLTR ~ 80x P/E、AI ~ 50x P/E
- 老 SaaS 转型：CRM ~ 30x P/E、NOW ~ 70x P/E（NOW 增速高、premium 高）
- 数据基础设施：SNOW EV/Sales 中位 ~ 15-20x

## 10. Linked Macro Theses

- **ai_capex_super_cycle** (#1) — hyperscaler capex 上行通过两个机制传导：
  1. 给应用层提供更便宜更强的 LLM API → 应用 ROI 改善
  2. 给应用层创造更多算力配额 → 模型迭代加快
  
  反过来 capex 减速 → 应用层供给侧紧张 + 估值压制。

## 11. Cross-company Comparison

> Week 3 `equity compare` 自动渲染

主要维度：
- ARR 增速（YoY）
- NRR
- AI feature 渗透率 / ARR 占比
- 销售 + 营销 / 营收比（拐点信号）

## 12. Open Questions

1. **AI feature 涨价能否成立** — 当前 Office Copilot / GitHub Copilot 涨价被接受，但中等规模 SaaS 还在试点
2. **平台 vs 工具的最终格局** — MSFT/GOOGL 的 AI 一定会蚕食一些垂直 SaaS 价值，但程度未知
3. **数据栈在 AI 时代的份额** — SNOW vs DDOG vs MDB 各自抢"AI 数据底座"叙事
4. **PLTR 商业化路径** — 政府 → 商业的迁移速度是 thesis 关键
5. **C3.ai (AI ticker) 类纯 AI 概念股的商业落地** — 投资者一直押"AI 概念溢价"，但持续证伪压力大

## 13. Recent External Consensus Themes

> Week 4 启用后由 `equity consensus ai_apps` 自动聚合
