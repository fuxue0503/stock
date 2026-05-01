---
sector: ai_hardware
name: AI Hardware
last_updated: 2026-05-01
covered_companies: [NVDA, AVGO, AMD, TSM, ASML, MRVL, ANET, VRT, SMCI, MU, COHR, ALAB]
linked_macro_theses: [ai_capex_super_cycle]
---

# Sector: AI Hardware

> Last updated: 2026-05-01 · T1 covered: 4 (NVDA / AVGO / AMD / TSM) · T2: 8

## 1. Definition & Boundaries

AI 硬件 = 把 AI 算力从设计变成可部署的所有物理基础设施。

**纳入**：
- GPU / 加速器 (NVDA Hopper/Blackwell, AMD MI3xx/MI4xx)
- 定制 ASIC 设计 (AVGO 与 GOOGL TPU、META MTIA 合作)
- 高性能网络 (NVDA NVLink/Mellanox, ANET 以太网交换机, MRVL DCI / 光模块, AVGO Tomahawk)
- HBM 内存 (MU, SK Hynix, Samsung — 后两家未在美股纯玩家)
- 先进制程 + 封装 (TSM CoWoS / SoIC, ASML EUV)
- 服务器集成 (SMCI, DELL EMC server BU)
- 液冷 + 配电 (VRT)
- 高速互连 (CRDO, ALAB, COHR / LITE 光通信)

**不纳入**：
- 通用 CPU / 消费 GPU 不属于 AI 用途部分（NVDA Gaming 单独看）
- 模型软件层（属于 ai_models 赛道）
- AI 应用 SaaS（属于 ai_apps 赛道）

## 2. Players (T1 / T2 / Watchlist)

### T1（深度覆盖）
| Ticker | Position | Why T1 |
|---|---|---|
| NVDA | GPU + CUDA + NVLink + 软件栈, 赛道之王 | 收入与增速决定整个赛道 beta |
| AVGO | 定制 ASIC (TPU/MTIA) + 网络芯片 (Tomahawk) | 自研芯片浪潮的最大受益者 |
| AMD | MI 系列追赶 + EPYC CPU | 第二供应商溢价 / NVDA 替代逻辑 |
| TSM | 先进制程 + CoWoS 封装 (真正瓶颈) | AI 周期的实物供给约束 |

### T2（监测）
ASML（EUV 光刻独占）、MRVL（定制 silicon）、ANET（DC 网络）、VRT（液冷+配电）、SMCI（服务器）、MU（HBM）、COHR（光通信）、ALAB（高速互连）

### Watchlist
LITE、CRDO、Marvell PAM4、Coherent ZR/ZR+ 等更下游零部件供应商，事件驱动观察。

## 3. Value Chain

```mermaid
flowchart LR
    EUV[ASML EUV 光刻机] --> Foundry[TSM 制造 + CoWoS]
    Foundry -->|Logic| GPU[NVDA / AMD GPU]
    Foundry -->|ASIC| ASIC[AVGO / MRVL 定制]
    HBM[MU / Hynix HBM] --> Foundry
    GPU --> Server[SMCI / Dell 服务器]
    ASIC --> Server
    Net[ANET / AVGO 网络] --> Server
    Optics[COHR / CRDO 光模块] --> Server
    Server --> DC[Hyperscaler 数据中心]
    Cooling[VRT 液冷+配电] --> DC
```

## 4. Key KPIs（赛道标准化定义）

| KPI | 定义 | 期望来源 |
|---|---|---|
| `datacenter_revenue` | 季度 AI/datacenter segment 收入 | 10-Q segment / 业绩会 |
| `datacenter_revenue_yoy` | 同比增速 (派生) | 派生 |
| `gross_margin` | non-GAAP 毛利率 (优先), 否则 GAAP | income statement |
| `top4_hyperscaler_concentration` | MSFT+GOOGL+META+AMZN 收入占比 | 公司披露 / 估算 |
| `hbm_allocation` | HBM 配货比例 | 供应链研究 |
| `cowos_capacity` | TSMC CoWoS wafers/月 | TSM 月度 + 业绩会 |
| `inhouse_silicon_share` | 客户自研芯片占其 AI 算力比例 | 估算 |
| `inventory_dso` | 库存周转 / DSO | balance sheet |

## 5. Porter's Five Forces

- **进入门槛**：极高（CUDA 生态护城河 ~ 10y、CoWoS 产能爬坡 ~ 3y、EUV 全球唯一）
- **供应商议价**：TSM 对 NVDA/AMD = 强；HBM 三大对全行业 = 强
- **客户议价**：Top 4 hyperscaler 占 NVDA DC ~ 40-50% 收入 → 强
- **替代品威胁**：自研芯片（TPU/MTIA/Trainium）持续蚕食，速度未达威胁，但要紧盯
- **行业内竞争**：高端训练 NVDA 接近垄断；推理逐渐开放，AMD MI 起步竞争

## 6. Market Size (TAM/SAM/SOM)

> 多源测算交叉，PRD §6.4 配置目标在 jobs/ 自动聚合 hyperscaler capex 后会自动更新这里

- 2024 全球 AI 加速器市场 ≈ $130B（IDC / Gartner 测算）
- 2027E 假设 25% CAGR → ≈ $250B（一致预期偏高，看 IEA 电力约束）
- 上游 EUV / CoWoS / HBM 是物理上限（PRD §13 风险）

## 7. Competitive Structure

- **训练芯片** HHI 极高（NVDA 单家 > 80% 份额）
- **推理芯片** HHI 中等（NVDA + AMD + 自研三足）
- **网络** AVGO + Mellanox（NVDA 收）双寡头
- **HBM** 三家垄断（MU + SK Hynix + Samsung）

## 8. Cycle vs Secular

- **Secular**：AI 应用渗透率才 < 10%，10 年级长期成长
- **Cycle**：hyperscaler capex 不会单调上升，2022 META 削减 capex 是前车之鉴
- **Inflection 信号**：4 家 hyperscaler 中两家同一季度 capex guidance 下调 > 10%（关联宏观 thesis `ai_capex_super_cycle` 失败条件）

## 9. Valuation Anchors

> 阶段二 valuation 加 query 自动跑 sector median；MVP 阶段先手动锚

- NVDA 历史 EV/Revenue 中位 ~12x，2024 高点到 ~30x，2026 估值已部分压缩
- AMD 历史 EV/Revenue 中位 ~7x，AI 概念加成后到 ~10-12x
- TSM 历史 EV/Revenue 中位 ~5-6x（受周期影响大）

## 10. Linked Macro Theses

- **ai_capex_super_cycle** — 4 家 hyperscaler 合计 AI capex YoY 维持 25%+。一旦失败整赛道重新定价。
  - 关联系列：`CUSTOM:hyperscaler_capex`, `EIA:ELEC.GEN.ALL-US-99.M`
  - 影响赛道：ai_hardware（直接）、power（间接）

## 11. Cross-company Comparison Table

> 阶段一 MVP 此表手动填，Week 3 完成 `equity compare` 后自动渲染

| Ticker | Last Q DC Revenue ($B) | YoY | Gross Margin | Top4 Hyper % | Notes |
|---|---|---|---|---|---|
| NVDA | _to be filled by `equity compare`_ | | | | |
| AMD | | | | | |
| AVGO | | | | | |
| TSM | | | | | (TSM 用 HPC 类目代替 DC) |

## 12. Open Questions

> 启动期需要持续追踪、目前没有把握的判断点（这些是后续 thesis 的种子）

1. NVDA 75%+ 毛利率的可持续性 — 客户有动力压价，但软件栈锁定让短期议价空间有限
2. 自研芯片 substitution 速度 — TPU 从 2017 至今才到 GOOGL 内部 ~ 50% 推理用量，MTIA/Trainium 慢得多
3. CoWoS 产能 2026/2027 是否仍是绑定瓶颈 — TSM 资本开支节奏是关键 leading indicator
4. 推理 vs 训练芯片需求结构 — 推理工作负载占比上升对 ASIC 友好，对 GPU 边际不利
5. 中国市场 H20/H200 后续政策走向

## 13. Recent External Consensus Themes (M8 自动聚合, 30d 窗口)

> Week 4 启用 `equity consensus ai_hardware` 后自动填，目前空白
