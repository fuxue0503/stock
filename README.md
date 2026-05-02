# Equity Research OS — Personal US Equity Research System

> 个人单机部署的美股商业分析操作系统。覆盖 AI 价值链（模型 / 应用 / 硬件 / 电力）四个起步赛道。
> 全免费数据源、本地 Dashboard、Markdown + PostgreSQL + Qdrant 三层存储。

把分散在 SEC filings、earnings calls、宏观数据、外部分析师里的信息，沉淀为**结构化、可追溯、可对比、可复利**的私人研究知识资产。系统目标不是替代研究判断，而是把研究过程的 70% 机械工作自动化，让使用者把时间集中在剩下 30% 真正产生 alpha 的工作上。

完整产品规格见 PRD（私有）；本仓库是基于 PRD 的实现 + 持续迭代。

---

## 当前覆盖（39 家公司 · 4 赛道）

| 赛道 | T1（深度 brief + Bull/Bear 多空段） | T2（监测覆盖：财务表 + 新闻 + consensus） |
|---|---|---|
| **AI 大模型 (ai_models)** | MSFT · GOOGL · META · AMZN | AAPL · BIDU |
| **AI 应用 (ai_apps)** | PLTR · CRM · NOW | ADBE · SNOW · DDOG · MDB · AI · APP · DUOL · ESTC |
| **AI 硬件 (ai_hardware)** | NVDA · AVGO · AMD · TSM · INTC · MU | ASML · MRVL · ANET · VRT · SMCI · COHR · ALAB |
| **电力 (power)** | CEG · VST · GEV | ETN · PWR · TLN · CCJ · ENPH · FSLR |

**数据规模**（commit `8ea47c8` 时）：
- 270+ 季度财务（calendar-quarter aligned via SEC XBRL frame）
- 1,500+ filings 元数据，55+ 已索引到 Qdrant 向量库
- 85,000+ 宏观观测（FRED / EIA, 16 series）
- 16 完整 brief 全部含 §8.5 Bull/Bear 多空博弈段
- 4 sector landscape docs
- 6 quarters 的 `CUSTOM:hyperscaler_capex` 自定义指标（MSFT+GOOGL+META+AMZN, +100% YoY 趋势）
- 318 条 news（带 0-100 优先级打分）
- 5,500+ Qdrant chunks (bge-m3 embeddings)
- 5 active company theses + 1 active macro thesis

---

## 快速开始

### 1. 注册必需的 API key（5 分钟）

阅读 [`docs/API_KEYS.md`](docs/API_KEYS.md)。最少 3 个：

- **FRED** — 美联储宏观数据 https://fred.stlouisfed.org/docs/api/api_key.html
- **EIA** — 能源/电力数据（电力赛道核心）https://www.eia.gov/opendata/register.php
- **SEC EDGAR** — 无 key，但需声明 User-Agent

可选：FMP / Alpha Vantage / Tiingo / NewsAPI / BLS / Polygon（暂未深度集成）

> **不依赖 Anthropic API key** — LLM 任务通过 Claude Code (Max 订阅) 处理 prompt 文件完成，详见下方"Prompt 文件接力工作流"。

### 2. 安装 + 启动（uv + Docker）

```bash
git clone https://github.com/fuxue0503/stock.git
cd stock

# 复制 env 模板, 填入注册到的 key
cp .env.example .env
# 编辑器打开 .env, 填入 FRED_API_KEY / EIA_API_KEY / SEC_USER_AGENT

# 安装 Python 依赖（需 uv: https://docs.astral.sh/uv/）
uv sync

# 启动 Postgres 15 + Qdrant
docker compose up -d
# 或 docker-compose up -d (老版本)

# 健康检查
uv run equity doctor

# 初始化数据库 (14 张表)
uv run equity init-db
```

### 3. 拉数据 + 启 Dashboard

```bash
# 抓 NVDA 财务 + filings
uv run equity ingest --ticker NVDA

# 索引 NVDA 最近 5 个 10-K/10-Q 到 Qdrant (首次会下 bge-m3 ~2GB, 后续走本地 cache)
uv run equity index --ticker NVDA --limit 5

# 拉宏观 (FRED + EIA, 16 series, ~85k observations)
uv run equity macro-pull-all

# 拉新闻 + 自动打分
uv run equity news-pull

# 启 Dashboard → http://localhost:8000
uv run equity dashboard
```

---

## Dashboard 7 大页面

| 路由 | 内容 |
|---|---|
| `/` Today | AI Capex Super-Cycle Hero（$129.8B + 趋势曲线）· 高优先级新闻 · 最近 filings · 即将到来 events · thesis verdicts · 关键宏观 |
| `/watchlist` | 39 家公司紧凑视图，按市值排 |
| `/companies` | 按 sector 分组（accent 色），ticker/名 实时搜索 |
| `/companies/<TICKER>` | KPI hero 卡 + 8 季度 Chart.js 趋势 + Consensus 预期 + Bull/Bear 卡 + News（带优先级 badge） + Theses + Filings + 完整 brief 渲染 |
| `/sectors` | 4 赛道卡片入口 |
| `/sectors/<id>` | 跨公司对比表 + linked macro theses + sector news 聚合 + landscape doc |
| `/filings` | RAG 自然语言搜索（生成 prompt 文件供 Claude Code 接力） |
| `/macro` | 4 主题宏观仪表板 + active 宏观 thesis + recent snapshots |
| `/theses` | 公司 + 宏观 thesis 全清单 + verdict 历史 |

视觉细节：暗色 zinc + radial gradient 软光晕 + glass-morphism 半透明卡片 + 赛道 accent 色（hardware=amber, power=green, models=purple, apps=blue）+ Chart.js v4 趋势图 + pulse-dot 实时指示。

---

## Prompt 文件接力工作流（核心创新）

本系统**不调 Anthropic API**。所有 LLM 任务通过以下方式完成：

```
CLI 抓数据 + RAG 检索 → 生成 markdown prompt 文件
                ↓
你在 Claude Code 会话里说 "Process @vault/companies/NVDA/.brief_input.md"
                ↓
Claude Code 读 prompt + 模板, 渲染并写出 vault/companies/NVDA.md
                ↓
等价 apply 命令把 YAML 段写回 DB
```

**5 类 prompt 文件**（详见 [docs/PROMPT_FILE_WORKFLOW.md](docs/PROMPT_FILE_WORKFLOW.md)）：

| CLI 命令 | 生成 prompt | 用途 |
|---|---|---|
| `equity ask "..."` | `vault/.rag_queries/<ts>_<slug>.md` | RAG 自然语言问答 |
| `equity new-company --ticker X` | `vault/companies/X/.brief_input.md` | 公司 brief 初稿 |
| `equity thesis-check --ticker X --period Y` | `vault/theses/.review_X_Y.md` | thesis 验证（财报后用） |
| `equity macro-snapshot` | `vault/macro/snapshots/.draft_<week>.md` | 周度宏观快照 |
| `equity analyst-process` | `vault/analyst_notes/.queue_<date>.md` | 外部观点批量摘要 |

每种都有对应的 `equity apply` 命令把 Claude Code 写回的 YAML 段落 inject 到数据库。

**优点**：零 LLM API 成本（用 Max 订阅）· 完全可审阅 · 工作流可控
**缺点**：无人值守 cron 自动化需要自己用 `equity-headless`（未实装）或切回 SDK 模式

---

## CLI 命令速查

```bash
# 数据抓取
equity ingest --ticker NVDA                  # SEC 10-K/Q/8-K + XBRL 财务
equity macro-pull-all                         # FRED + EIA 全部
equity news-pull                              # yfinance news → DB (auto scoring)
equity news-rescore                           # 算法升级后批量回填打分
equity analyst-pull                           # RSS 外部分析师文章

# 索引 + 检索
equity index --ticker NVDA --limit 5          # 切分 + bge-m3 embedding + Qdrant
equity ask "NVDA Blackwell ramp" -t NVDA     # 生成 RAG prompt 文件

# 生成
equity new-company --ticker NVDA              # 生成 brief 模板 prompt
equity macro-snapshot                         # 周度宏观 prompt
equity thesis-check --ticker NVDA -p CY2025Q4 # 财报后 thesis 验证 prompt
equity consensus --ticker NVDA --window 30    # 30 天外部观点共识 prompt

# 对比 / 查询
equity compare NVDA,AMD,AVGO --metric revenue,gross_margin --quarters 8

# Thesis CRUD
equity thesis add --from path/to/thesis.yaml
equity thesis add-macro --from path/to/macro.yaml
equity thesis list

# Apply (Claude Code 处理后回写 DB)
equity apply thesis-review --file vault/theses/review_macro_2026-05-01.md
equity apply analyst-updates --file vault/analyst_notes/queue_2026-05-01.md

# 系统
equity init-db                                # 加载 schema
equity doctor                                 # 环境健康检查
equity dashboard                              # 启 FastAPI (http://localhost:8000)
```

---

## 5 层架构

```
Layer 5  Interface     FastAPI + Jinja2 + HTMX + Tailwind CDN + Chart.js  (localhost:8000)
                       Markdown vault (Obsidian-friendly)
                       equity CLI (typer)
─────────────────────────────────────────────────────────────────────────────────
Layer 4  Generation    brief_generator · macro_snapshot · thesis_check · consensus
                       Jinja2 brief 模板（ai_hardware / utility 等）
                       prompt-file 工作流 → Claude Code 接力
─────────────────────────────────────────────────────────────────────────────────
Layer 3  Retrieval     bge-m3 本地 embedding (1024 dim, CPU)
                       Qdrant cosine search + metadata filter
                       SQL queries (compare, sector aggregation)
─────────────────────────────────────────────────────────────────────────────────
Layer 2  Storage       PostgreSQL 15  (16 tables: companies/financials/filings/
                                       transcripts/events/theses/macro_*/analyst_*/news/...)
                       Qdrant 1.9     (filings_v1 collection, ~5500 chunks)
                       Markdown vault (companies/sectors/theses/macro/analyst_notes)
─────────────────────────────────────────────────────────────────────────────────
Layer 1  Ingestion     SEC EDGAR (XBRL + 20-F/6-K for foreign filers)
                       FRED + EIA macro time series
                       yfinance (market cap + news + consensus + reco)
                       yfinance fallback for IFRS filers (TSM/ASML/CCJ)
                       RSS (SeekingAlpha / Stratechery / SemiAnalysis)
```

---

## 关键算法 / 设计决策

### XBRL 财务抽取（`ingestion/edgar/xbrl.py`）

- 用 SEC `frame=CY*Q*` 字段做日历期对齐（NVDA 财年 1 月底也能与 CEG 日历年直接对比）
- 多 candidate tag 联合（NVDA 早期 `RevenueFromContract...`、近年 `Revenues`，避免单 tag 漏数据）
- Q4 派生：年报 - Q1 - Q2 - Q3，缺值时不强行派生
- **Q2/Q3 cash flow YTD 派生**：10-Q 通常以 YTD 累计形式披露，单 Q2 = YTD-Q2 - Q1，单 Q3 = YTD-Q3 - YTD-Q2。Cash flow 填充率从 19% 跃升到 97%

### 新闻优先级打分（`ingestion/news/scoring.py`）

0-100 分 + 3 band（high/medium/low）。4 类信号叠加：

```
baseline 30
+ 关键词匹配（财报 +35 / 并购 +28 / CEO 变动 +32 / 监管 +28 / 出口管制 +24）
+ 来源质量（Reuters/Bloomberg/WSJ +20 ··· 24/7 Wall St -10）
+ Ticker 覆盖（单 T1 +8 · 多 T1 +18）
+ 时效（<6h +12 · >14d -10）
- 噪音（"如果你 10 年前投资 $1000" -30 · "5 Best Stocks" -20）
clamp 0-100
```

实测分布：21 high (avg 76.3) / 159 medium / 138 low。Apple Q2 Beat 拿 95，clickbait 拿 0。

### Hyperscaler Capex 聚合（`jobs/aggregate_hyperscaler_capex.py`）

`CUSTOM:hyperscaler_capex` 系列：MSFT + GOOGL + META + AMZN 季度 capex 加总。SEC XBRL Q2/Q3 cash flow 通常无 framed 标签，所以原始 4-家全到位的逻辑只能凑出 Q1。改为：

- 至少 2 家有 capex 即聚合
- 缺失公司用历史平均份额（从全 4 家齐的季度计算）外推总额
- method 标签 `all4` / `2+est` / `3+est` 便于审查

效果：6 quarters 数据可用（CY24Q3 → CY26Q1），可见 +100% YoY 趋势。是 `ai_capex_super_cycle` 宏观 thesis 的核心追踪指标。

### Brief 模板里的 [USER] vs [CC] 分工

- `[CC]` 段由 Claude Code 基于 RAG chunks 生成（business overview、segments、capital allocation、risks 候选清单等）
- `[USER]` 段必须本人填写（competitive moat、initial thesis、key risks final list、investor's bull/bear conviction）
- §8.5 Bull/Bear 多空博弈段：高度结构化（5 bull + 5 bear + 决胜信号），是 alpha 提炼的载体

PRD §1.2 原则："机器写事实，人写判断"。

---

## 已知限制

| 项 | 现状 | 备注 |
|---|---|---|
| **TSM / ASML / CCJ 财务** | 用 yfinance fallback，TSM 数据是 TWD 而非 USD | dashboard 已带币种 prefix 提醒 |
| **MU 财年错位** | EDGAR 报 `CY2026Q1` 实际是 MU FY26 Q2 | brief 注脚 + dashboard FY 月标签 |
| **GEV 净利远超 op income** | spin-off 后非经常项 | dashboard 自动 ⚠ tooltip 高亮偏离 > 50% |
| **NewsAPI / Polygon / BLS / Tiingo / Alpha Vantage** | API key 配置位预留，但代码暂未集成 | 阶段二可选 |
| **Transcripts 抓取** | 未实装（Roic.ai / Motley Fool） | PRD §11.1 Week 2 deliverable |
| **/analysts + /search 页面** | 未实装 | PRD §9.3 列出 |
| **APScheduler 守护进程** | 未实装，所有 jobs 手动跑 | PRD §11.2 Week 7-8 |
| **测试覆盖** | 0 单元测试，仅 smoke test | PRD §11.2 Week 11-12 |
| **Vault 独立 git** | 当前与代码在同一仓库 | PRD §13 risk："Vault 单点失效" |
| **FMP 双源校验** | `data_alerts` 表存在但 0 行，FMP 客户端未写 | PRD §5.2 deliverable |

详见仓库 `~/.claude/plans/` 评估清单（不在 git 里）。

---

## 实施路线图

```
✓ Day 0    项目骨架 + API key 文档 + DB schema
✓ Week 1   EDGAR + macro ingestion (NVDA + CEG)
✓ Week 2   Filings text + chunking + bge-m3 + Qdrant + RAG CLI
✓ Week 3   Compare CLI + thesis CRUD + FastAPI dashboard
✓ Week 4   Macro snapshot + analyst pipeline + post-earnings drill
✓ +1       Add 12 more T1 + sector docs + Bull/Bear sections
✓ +2       Add INTC + MU + 4 dashboard improvements
✓ +3       Companies/Sectors pages + markdown rendering
✓ +4       T2 expansion (23 companies) + news DB + sector news aggregation
✓ +5       P0 fixes: SQL templating, currency, fiscal year, GEV warning
✓ +6       P0 #2: Q2/Q3 cash flow YTD derivation (97% fill rate)
✓ +7       UI overhaul: hero + sparklines + sector accents + glass cards
✓ +8       News priority scoring (0-100, 3-band)
↓
○ 后续    /analysts + /search · transcripts ingest · FMP validation ·
          consensus apply → brief · APScheduler · tests · vault git ·
          backup cron · brief generator merge mode
```

---

## 技术栈

| 组件 | 选型 | 备注 |
|---|---|---|
| 主语言 | Python 3.11+ | uv-managed |
| 数据库 | PostgreSQL 15 | Docker |
| Vector store | Qdrant 1.9 (client pinned <1.13) | Docker |
| Embedding | BAAI/bge-m3 (sentence-transformers) | 本地 CPU, 1024 dim |
| LLM | Claude Code (Max 订阅) via prompt-file 工作流 | 不调 Anthropic API |
| Web | FastAPI + Jinja2 + HTMX + Tailwind CDN + Chart.js v4 | 不引入 React |
| CLI | typer + rich | |
| Markdown | Obsidian-compatible vault | Git 版本控制 |
| Scraping | httpx + tenacity + feedparser + BeautifulSoup | |
| XBRL | 自写 (`ingestion/edgar/xbrl.py`) | SEC frame-based + YTD 派生 |
| 测试 | pytest + responses（未实装） | |

---

## 目录结构

```
stock/
├── docs/                 # API_KEYS.md · PROMPT_FILE_WORKFLOW.md
├── ingestion/            # Layer 1
│   ├── edgar/            # SEC EDGAR (filings + XBRL + text fetcher)
│   ├── financials/       # FMP/yfinance + foreign filer fallback
│   ├── transcripts/      # (待实装)
│   ├── macro/            # FRED + EIA + 聚合 pipeline
│   ├── analyst/          # RSS pull + queue prompt
│   ├── calendar/         # (待实装 Yahoo earnings)
│   ├── news/             # yfinance news + scoring
│   └── ...
├── storage/              # Layer 2
│   ├── db/               # schema.sql + connection
│   ├── settings.py       # 中心化 .env 读取
│   └── ...
├── retrieval/            # Layer 3
│   ├── chunking.py       # 800-1200 token, 200 overlap
│   ├── embeddings.py     # bge-m3 lazy load + cache
│   ├── vector_store.py   # Qdrant cosine
│   ├── indexing.py       # filing → chunk → embed → Qdrant
│   └── rag.py            # query → metadata filter → top-k → prompt file
├── generation/           # Layer 4
│   ├── templates/        # Jinja2 brief 模板
│   ├── brief_generator.py
│   ├── macro_snapshot.py
│   ├── thesis_check.py
│   ├── consensus.py
│   ├── compare.py
│   ├── thesis_crud.py
│   └── apply_handlers.py # YAML → DB
├── dashboard/            # Layer 5
│   ├── main.py
│   ├── routers/          # 7 路由
│   ├── templates/        # base + 7 页 + _markdown_styles
│   ├── markdown_render.py
│   └── templating.py
├── cli/                  # equity 命令
├── jobs/                 # 编排脚本（post_earnings_pipeline, hyperscaler_capex 聚合）
├── config/               # universe/sectors/macro_indicators/analyst_sources YAML
├── vault/                # Markdown 知识库
│   ├── companies/        # 16 完整 brief
│   ├── sectors/          # 4 landscape docs
│   ├── theses/           # company/ + macro/
│   ├── macro/snapshots/  # 周度快照
│   ├── analyst_notes/    # 外部观点存档
│   └── frameworks/       # 评分体系（待补）
├── tests/                # rag_queries.txt + 测试待补
├── docker-compose.yml
├── pyproject.toml        # uv-managed
├── Makefile              # make up / init-db / doctor / dashboard / test
├── .env.example          # 配置模板（仅 placeholder）
└── README.md
```

---

## License

Personal use. PRD 与 brief 内容是个人研究产物，未授权商业使用。

---

## 不打算做的事（PRD §1.3 non-goals）

- 量化信号生成、技术分析、回测、自动交易
- 实时行情展示
- 期权 / 衍生品分析
- 多用户协作 / SaaS 化
- 移动端原生 App
- 任何付费数据源（Bloomberg / FactSet / Sharadar / Tegus 等）
