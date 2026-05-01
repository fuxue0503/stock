# API Keys 注册清单

> **本系统不依赖 Anthropic API key**。所有 LLM 任务（brief 生成、thesis 验证、外部观点摘要、宏观快照）通过 Claude Code (Max 订阅) **人工触发处理 prompt 文件** 完成。
>
> 工作流：CLI 抓数据 + 检索 → 生成 prompt 文件 → 你在 Claude Code 会话里说"处理这个文件" → 我读取并写回 vault。

---

## LLM 工作流（不需 API key）

| 模块 | 命令 | Prompt 文件 | 你需要做的 |
|---|---|---|---|
| M1 公司 brief | `equity new-company --ticker NVDA` | `vault/companies/NVDA/.brief_input.md` | 跟我说"处理 NVDA brief" |
| M5 thesis 验证 | `equity thesis-check --ticker NVDA --period 2024Q4` | `vault/theses/.review_NVDA_2024Q4.md` | 跟我说"跑这个 thesis check" |
| M7 宏观快照 | `equity macro-snapshot` | `vault/macro/snapshots/.draft_2025-W12.md` | 跟我说"生成本周宏观快照" |
| M8 外部观点摘要 | `equity analyst-process` | `vault/analyst_notes/.queue.md` | 跟我说"批量摘要新观点" |

> 后续若要无人值守自动化（cron 跑），再注册 Anthropic API 即可平滑切换。当前 MVP 阶段不做。

---

## MVP 必需的数据源 key

### 1. FRED (美联储经济数据库) ⛔ 必需

用途：M7 宏观，10Y 收益率、CPI、PCE、M2、Fed Balance Sheet 等核心指标。免费、实质无限。

**注册**：https://fred.stlouisfed.org/docs/api/api_key.html → 注册账号 → Request API Key
**填入 `.env`**：`FRED_API_KEY=...`

### 2. EIA (美国能源信息署) ⛔ 必需

用途：M7 宏观「AI specific」主题，电力发电量、Henry Hub 天然气、电价。**CEG/VST 电力赛道核心数据源**。

**注册**：https://www.eia.gov/opendata/register.php → 邮件即时收到 40 位 key
**填入 `.env`**：`EIA_API_KEY=...`

### 3. SEC EDGAR ⛔ 必需 User-Agent（无需 key）

EDGAR 是地基。SEC 要求请求头里带联系方式，否则限流/封 IP。

**填入 `.env`**：`SEC_USER_AGENT="姓名 邮箱"`（必须真实邮箱）

---

## 阶段二可选

| Key | 用途 | 注册 |
|---|---|---|
| `FMP_API_KEY` | 财务数据冗余源（与 EDGAR XBRL 双源校验） | https://site.financialmodelingprep.com/developer/docs |
| `ALPHA_VANTAGE_API_KEY` | 行情兜底 | https://www.alphavantage.co/support/#api-key |
| `TIINGO_API_KEY` | 财务数据冗余备用 | https://www.tiingo.com/account/api/token |
| `NEWSAPI_KEY` | 新闻聚合 | https://newsapi.org/register |
| `BLS_API_KEY` | 就业/通胀细分 | https://www.bls.gov/developers/ |
| `POLYGON_API_KEY` | 行情备选 | https://polygon.io/ |

---

## 默认免费源（无需 key）

| 源 | 用途 |
|---|---|
| yfinance | 行情兜底 |
| Stooq CSV | 行情备份 |
| World Bank | 全球宏观 |
| Google News RSS / Yahoo Finance RSS | 新闻 / 财报日历 |
| SeekingAlpha / Stratechery / SemiAnalysis 公开 RSS | 外部观点 (M8) |
| Roic.ai / Motley Fool 公开页 | Earnings transcripts |

---

## 操作流程

```bash
cd /Users/ag1/Desktop/Stock
cp .env.example .env       # 已经做过则跳过
# 编辑 .env, 填入 FRED + EIA key 和 SEC_USER_AGENT
uv sync                    # 装依赖
docker compose up -d       # 起 Postgres + Qdrant
uv run equity doctor       # 检查环境
uv run equity init-db      # 初始化 14 张表
```
