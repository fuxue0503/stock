# 美股商业分析系统 (Personal US Equity Research OS)

> 个人单机部署 · 全免费数据源 · 本地 Dashboard · 起步赛道：AI 大模型 / AI 应用 / AI 硬件 / 电力

把分散在 SEC filings、earnings calls、宏观数据、外部分析师里的信息，沉淀为结构化、可追溯、可对比、可复利的私人研究知识资产。

完整产品规格见 [`美股商业分析系统_PRD_v2.md`](../../Downloads/美股商业分析系统_PRD_v2.md)；当前实施进度按 [`MVP 计划`](~/.claude/plans/users-ag1-downloads-prd-v2-md-prd-compressed-puzzle.md) Week 1-4 推进。

---

## 起步流程

### 1. 注册 API keys（**先做这步**）

阅读 [`docs/API_KEYS.md`](docs/API_KEYS.md)。最少注册 3 个：

- Anthropic Claude — LLM 生成
- FRED — 美联储宏观数据
- EIA — 能源/电力数据

把 key 填到 `.env`：

```bash
cp .env.example .env
# 用编辑器打开 .env, 填入注册到的 key
```

### 2. 安装依赖与启动容器

```bash
# 安装 Python 依赖 (需要 uv: https://docs.astral.sh/uv/)
uv sync --all-extras

# 启动 Postgres + Qdrant
docker compose up -d

# 检查环境
uv run equity doctor
```

### 3. 初始化数据库

```bash
uv run equity init-db          # 加载 14 张表
```

### 4. 抓取数据（Week 1 完成后可用）

```bash
uv run equity ingest --ticker NVDA
uv run equity ingest --ticker CEG
uv run equity macro-pull-all
```

---

## 目录结构

```
Stock/
├── docs/                 # API_KEYS.md 等文档
├── ingestion/            # Layer 1: 数据抓取
│   ├── edgar/            # SEC EDGAR (filings + XBRL)
│   ├── financials/       # FMP / Alpha Vantage / yfinance
│   ├── transcripts/      # Earnings call 抓取
│   ├── macro/            # FRED / EIA / BLS
│   ├── analyst/          # 外部观点 RSS
│   ├── calendar/         # 财报日历
│   └── news/
├── storage/              # Layer 2: 存储
│   ├── db/               # PostgreSQL schema + connection
│   └── settings.py       # 全局配置
├── retrieval/            # Layer 3: 检索 (chunking, embeddings, vector store, RAG)
├── generation/           # Layer 4: 生成 (brief, landscape, thesis check, macro)
│   ├── templates/        # Jinja2 模板
│   └── prompts/
├── dashboard/            # Layer 5: FastAPI Dashboard
├── cli/                  # equity CLI
├── jobs/                 # 定时任务
├── config/               # universe / sectors / kpi / macro / analyst sources
├── vault/                # Markdown 知识库 (Git 版本控制)
├── tests/
├── docker-compose.yml
├── pyproject.toml
└── Makefile
```

---

## 开发约定

- **机器写事实，人写判断**：brief 模板里 `[USER]` 占位段必须由使用者填写（PRD §1.2）
- **抓取礼貌**：所有 SEC 请求带 `SEC_USER_AGENT`、≤ 1 req/sec、retry + exp backoff
- **双源校验**：关键财务字段在 EDGAR XBRL 与 FMP 之间 diff > 1% 写 `data_alerts`
- **Vault Git**：每日自动 commit，避免单点失效
- **三种存储分工**：
  - Markdown vault — 叙事性内容（brief / 赛道 / thesis）
  - PostgreSQL — 结构化数据
  - Qdrant — 语义检索

---

## Makefile 快捷命令

```bash
make help          # 显示全部命令
make up            # docker compose up
make init-db       # 加载 schema
make doctor        # 环境健康检查
make dashboard     # 启 FastAPI (Week 3+)
make test
```

---

## 实施路线图

| 阶段 | 范围 | 预计 |
|---|---|---|
| **Day 0** | API keys + 项目骨架 | ✅ 完成 |
| **Week 1** | DB schema · EDGAR · 宏观客户端 · 模板 · CLI | 进行中 |
| **Week 2** | 切分 · embedding · Qdrant · RAG · NVDA brief 初稿 | — |
| **Week 3** | 跨公司对比 · Thesis CRUD · Dashboard 4 页 | — |
| **Week 4** | Macro snapshot · 外部观点 · Thesis 验证 · 端到端演练 | — |

完整路线图见 [PRD §11](../../Downloads/美股商业分析系统_PRD_v2.md)。
