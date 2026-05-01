---
sector: power
name: Power for AI Datacenters
last_updated: 2026-05-01
covered_companies: [CEG, VST, GEV, ETN, PWR, TLN, CCJ, ENPH, FSLR]
linked_macro_theses: [electricity_demand_inflection, ai_capex_super_cycle]
---

# Sector: Power for AI Datacenters

> Last updated: 2026-05-01 · T1 covered: 3 (CEG / VST / GEV) · T2: 6

## 1. Definition & Boundaries

AI 数据中心电力 = 把电从生产端送到 hyperscaler 数据中心的整条价值链。

**纳入**：
- 核电运营商 (CEG, VST, TLN)
- 燃气发电 (VST 部分, GEV 燃气轮机制造)
- 综合电力 (NRG)
- 配电 + 电力管理 (ETN)
- 电网建设承包 (PWR — Quanta)
- 核电燃料 (CCJ — Cameco 铀矿)
- 太阳能产业链 (ENPH/SEDG/FSLR/NXT)
- SMR 概念 (BWXT)

**特别强调**：
PRD §6.5 把电力定义为"AI 浪潮里被重新发现的卖铲人"——短期暴利 vs 长期增长 vs 政策风险三条线索缠绕。

## 2. Players

### T1
| Ticker | Position | Why T1 |
|---|---|---|
| CEG | 美国最大核电运营商 + 已与 hyperscaler 签 PPA 的代表 | 测试核电估值溢价的样本 |
| VST | 核电 + 燃气, 2024-25 大幅跑赢 | 周期 + secular 双驱动样本 |
| GEV | 燃气轮机龙头 | 数据中心新建电厂直接受益 |

### T2
ETN（电力管理）、PWR（电网承包）、TLN（核电）、CCJ（铀矿燃料）、ENPH/FSLR（光伏）

## 3. Value Chain

```mermaid
flowchart LR
    Uranium[CCJ 铀矿] --> Nuclear[CEG/VST/TLN 核电]
    Gas[Henry Hub 天然气] --> GasGen[VST 燃气]
    Sun[Solar] --> Solar[ENPH/FSLR]
    Nuclear --> Grid[电网]
    GasGen --> Grid
    Solar --> Grid
    GEV[GEV 燃气轮机] -.制造.-> GasGen
    PWR[PWR 电网建设] -.建.-> Grid
    Grid --> ETN[ETN 配电] --> DC[Hyperscaler 数据中心]
```

## 4. Key KPIs（赛道标准化定义）

| KPI | 定义 | 期望来源 |
|---|---|---|
| `capacity_factor` | 实际/理论发电量比 | 10-Q 运营数据 |
| `avg_realized_power_price` | 加权平均实现电价 ($/MWh) | 业绩会披露 |
| `long_term_ppa_share` | 已签 ≥ 1 年 PPA 占总产能比例 | 投资者日 |
| `hyperscaler_exposure` | DC/hyperscaler 客户收入占比 | 公司披露 |
| `hedge_ratio` | 商品价格对冲比例 | 业绩会 |
| `nuclear_capacity_factor` | 仅核电机组 | 公司披露 |

## 5. Porter's Five Forces

- **进入门槛**：核电极高（建一座新核电站 ~ 10y + 政治阻力），燃气中等
- **供应商议价**：天然气价格波动 → VST 等敞口大；铀矿 CCJ 双寡头
- **客户议价**：长期 PPA 锁定后弱；现货市场强
- **替代品**：可再生能源 LCOE 持续下降，但夜间 / 极端天气可靠性依然差
- **行业内竞争**：受监管市场温和；竞争性市场（PJM/ERCOT）激烈

## 6. Market Size

> EIA 数据 (Week 1 已入库的 `EIA:ELEC.GEN.ALL-US-99.M`)：US 全国发电量 2024 ≈ 4,200 TWh

- AI datacenter load 2024E ≈ 50 TWh / 2027E ≈ 150 TWh（IEA 报告，分歧大）
- 增量集中在德州 / 弗吉尼亚 / PJM 区域
- 核电是稀缺资产 — 美国 2024 已有 94 座反应堆 + ~ 100 GW 装机, 30 年内难新增

## 7. Competitive Structure

- 核电运营 — 受监管和长期 PPA 决定，CEG/VST/TLN 各占一方
- 燃气 — 区域市场 dominated by 各 IPP
- 配电承包 — PWR 在美国电网建设近垄断
- 燃气轮机 — GEV / Siemens Energy / 三菱重工 三家全球，GEV 美国市占第一

## 8. Cycle vs Secular

- **Secular**：AI datacenter 电力增长 + 老化电网新建周期 + 制造业回流，10 年级
- **Cycle**：天然气价格 / 容量电价拍卖 / 极端气候，2-3 年级
- **Policy**：IRA 核电 PTC、FERC capacity market reform、出口管制都可能 ±20% 估值

## 9. Valuation Anchors

> 历史 percentile 数据 Week 3 `equity compare` 后填入

- CEG 上市以来 EV/EBITDA 中位 ~ 10x，2024 高点到 ~ 17x（核电溢价主导）
- VST 历史 EV/EBITDA 中位 ~ 7x，2024 高点 ~ 14x
- GEV 上市时间短，可比性弱，参考 Siemens Energy / 三菱

## 10. Linked Macro Theses

- **electricity_demand_inflection**（待写）— 美国电力需求过去 20 年滞涨 0.5% CAGR，2024-2030 是否进入 2-3% CAGR 拐点
- **ai_capex_super_cycle**（已立）— 失败时电力 secular 故事相应弱化

关键宏观数据 (M7 已入库):
- `EIA:ELEC.GEN.ALL-US-99.M` — 美国总发电
- `EIA:NG.RNGWHHD.D` — Henry Hub 燃气
- `EIA:ELEC.PRICE.US-ALL.M` — 美国平均电价
- `FRED:DGS10` — 长期利率（电力公司估值敏感）

## 11. Cross-company Comparison Table

| Ticker | Capacity (GW) | Nuclear % | Last Q realized $/MWh | Hyper PPA disclosed? |
|---|---|---|---|---|
| CEG | _to be filled by `equity compare`_ | | | |
| VST | | | | |
| GEV | _generates equipment, N/A_ | | | |

## 12. Open Questions

1. 核电估值溢价的可持续性 — 一旦无新增 PPA 公告流（季度级别），市场会不会快速重新定价
2. 燃气 vs 核电 vs 可再生在 AI 数据中心的份额 — IRA 退坡假设下 vs 维持假设下，三者占比差异显著
3. PJM / ERCOT capacity auction 价格 — 是否能给电力公司新增季度盈利能见度
4. 数据中心 PPA 价格透明度 — 大部分签约价格未披露，使共识估值有大幅 uncertainty

## 13. Recent External Consensus Themes

> Week 4 `equity consensus power` 填充
