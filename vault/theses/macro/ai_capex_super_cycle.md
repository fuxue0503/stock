---
macro_thesis_id: 1
title: ai_capex_super_cycle
related_series: ['CUSTOM:hyperscaler_capex', 'EIA:ELEC.GEN.ALL-US-99.M']
related_sectors: ['ai_hardware', 'power', 'ai_models']
current_status: active
---

# Macro Thesis: ai_capex_super_cycle

## Thesis

Hyperscaler 总 AI capex 在 2025-2027 年保持 25%+ CAGR, 这是 AI 硬件 + 电力赛道的根本支撑.
一旦 capex 增速回到个位数, 整个 AI 硬件赛道估值将重新定价, 电力赛道的 secular 故事
也会从"新增 PPA 流"叙事退回"既有产能稳态"叙事.

PRD §6.2/6.4/6.5 的三个 AI 赛道核心叙事都需要这条 thesis 成立:
- 模型层 (MSFT/GOOGL/META): 以 capex 兑换未来收入和算力领先
- 硬件层 (NVDA/AVGO/AMD/TSM): 直接卖 GPU/ASIC/产能
- 电力层 (CEG/VST/GEV): 间接受益于 datacenter load 增长 + 新建 PPA 节奏

追踪信号: CUSTOM:hyperscaler_capex 由 jobs/aggregate_hyperscaler_capex.py 在 4 家
财报后自动更新. 当 4 家任两家在同一季度下调 capex guidance > 10% 时, 触发 PRD §8.7.3
playbook 的"hyperscaler 单季度下调 capex guidance > 10%"情景.


## Success criteria

- MSFT/GOOGL/META/AMZN 合计 capex YoY 连续 4 季度 ≥ 25%
- 各家管理层在 earnings call 中维持 capex 上行 guidance (no downward revision)
- EIA:ELEC.GEN.ALL-US-99.M 同比增速 ≥ 2% (验证电力需求确实在跟进)
- NVDA datacenter revenue YoY 连续 4 季 ≥ 50% (作为支撑信号)


## Failure criteria

- 任两家 hyperscaler 同一季度下调当年 capex guidance > 10%
- 行业内 (sell-side / 主流分析师) 开始出现 "AI ROI 不及预期" 共识 (M8 consensus 检测)
- hyperscaler_capex CUSTOM 系列同比增速回落到个位数 (< 10%)


## Reviews

_(empty until first equity thesis-check run)_
