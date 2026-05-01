# API Keys 注册清单

> 阅读顺序：先注册「MVP 必需」的 3 个，填回 `.env`，告诉我「key 已就绪」，我就跑 Week 1。其余可以一边跑一边补。

---

## MVP 必需（3 个，阻塞 Week 1）

### 1. Anthropic Claude API ⛔ 阻塞

用于：M1 公司 brief 生成、M5 thesis 验证、M8 外部观点摘要、所有 LLM 调用。

**注册步骤**
1. 打开 https://console.anthropic.com/
2. 注册账号 → 登录后进入 Dashboard
3. 左侧菜单 → **API Keys** → **Create Key**
4. 命名建议：`equity-research-mvp`
5. 复制以 `sk-ant-` 开头的字符串

**计费**
- 没有免费额度，按调用付费。
- 起步建议充 $20（够 MVP 阶段全程）。
- 在 **Settings → Billing → Spending limits** 设月度上限 `$50`，避免意外。
- MVP 模型选用：`claude-sonnet-4-6`（生成）+ `claude-haiku-4-5`（批量摘要分类）。

**填入 `.env`**
```
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxx
```

---

### 2. FRED (美联储经济数据库) ⛔ 阻塞

用于：M7 宏观，10Y 收益率、CPI、PCE、M2、Fed Balance Sheet 等核心指标。免费、实质无限。

**注册步骤**
1. 打开 https://fred.stlouisfed.org/docs/api/api_key.html
2. 点 **My Account** → 注册（邮箱 + 密码即可）
3. 登录后回到上面那个页面 → **Request API Key**
4. 用途填：`personal equity research dashboard`
5. 立即得到 32 位十六进制 key

**填入 `.env`**
```
FRED_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

### 3. EIA (美国能源信息署) ⛔ 阻塞

用于：M7 宏观「AI specific」主题，电力发电量、Henry Hub 天然气价格、电价。**CEG/VST 电力赛道分析的核心数据源**。

**注册步骤**
1. 打开 https://www.eia.gov/opendata/register.php
2. 填邮箱 + 姓名 + 用途（写 `personal research on US power sector`）
3. 提交后立即邮件收到 40 位 key

**填入 `.env`**
```
EIA_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## SEC EDGAR ✅ 不需 key，但需 User-Agent

EDGAR 是地基，所有 SEC filings、XBRL 财务、机构持仓都从这里来。SEC 明确要求请求头里带联系方式，否则会限流。

**填入 `.env`**
```
SEC_USER_AGENT="WongSongyu wongsongyu@gmail.com"
```

格式：`姓名 邮箱`（必须真实邮箱，SEC 会监测违规并封 IP）。

---

## 阶段二可选（不阻塞 MVP）

### 4. Financial Modeling Prep (FMP) — 财务数据冗余源

用于：与 EDGAR XBRL 双源校验（PRD §5.2）。免费档 250 calls/day。

注册：https://site.financialmodelingprep.com/developer/docs
1. **Get Free API Key** → 注册账号
2. Dashboard → **API Keys** → 复制

```
FMP_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

### 5. Alpha Vantage — 行情兜底

免费 25 calls/day，作为 yfinance 的兜底。

注册：https://www.alphavantage.co/support/#api-key

```
ALPHA_VANTAGE_API_KEY=XXXXXXXXXXXXXXXX
```

---

### 6. Tiingo — 财务数据冗余备用

50/hour, 500/day。

注册：https://www.tiingo.com/account/api/token

```
TIINGO_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

### 7. NewsAPI — 新闻聚合

免费 100/day。注册：https://newsapi.org/register

```
NEWSAPI_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

### 8. BLS (美国劳工统计局) — 就业/通胀细分

阶段二用，不阻塞 MVP。注册：https://www.bls.gov/developers/

```
BLS_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

### 9. Polygon.io — 行情备选

免费档 5 calls/min。注册：https://polygon.io/

```
POLYGON_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## 完全免费、无需 key 的源（已默认启用）

| 源 | 用途 | 限制 |
|---|---|---|
| yfinance (Python 库) | 行情兜底 | 不稳定但够用 |
| Stooq CSV | 行情备份 | 无 |
| World Bank | 全球宏观 | 无 |
| Google News RSS | 新闻流 | 无 |
| Yahoo Finance RSS | 财报日历 | 无 |
| SeekingAlpha 公开 RSS | 外部观点（M8）| 无 |
| Stratechery / SemiAnalysis 公开 feed | newsletter | 无 |
| Roic.ai / Motley Fool 公开页 | Earnings transcripts | 频率控制即可 |

---

## 操作流程

1. 把这份清单当待办，先注册 1/2/3 三个必需的 key。
2. 复制 `.env.example` 为 `.env`：
   ```bash
   cd /Users/ag1/Desktop/Stock
   cp .env.example .env
   ```
3. 用编辑器（VS Code / nano / vim）打开 `.env`，把 key 填进去。
4. 告诉我「key 已就绪」，我就开始 Week 1 实施。

> 注意：`.env` 已被 `.gitignore` 屏蔽，不会上传到任何地方；`.env.example` 只放示例值。
