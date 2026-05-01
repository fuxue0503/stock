# Prompt 文件接力工作流

> 本系统不调 Anthropic API。所有 LLM 任务靠 CLI 生成 prompt 文件 → 你在 Claude Code 会话里说"处理这个" → 我（Claude Code）读取并写回 vault。

## 三种 prompt 文件类型

### 1. RAG 问答 (M3)

```bash
uv run equity ask "NVDA Blackwell production ramp" --ticker NVDA
# → vault/.rag_queries/20260501_193045_NVDA_Blackwell_production_ramp.md
```

prompt 文件包含：query + top-k chunks（带 ticker/source_type/date/section/url 元数据）。

**怎么让我接力**：在 Claude Code 里直接说：

> Process @vault/.rag_queries/20260501_193045_*.md

我会读 prompt，合成带 [#N] 引用的答案，并按你需要写到任何位置（默认作为聊天回复，或写到 `vault/companies/NVDA/notes/blackwell_ramp.md`）。

---

### 2. Brief 生成 (M1)

```bash
uv run equity new-company --ticker NVDA
# → vault/companies/NVDA/.brief_input.md
```

prompt 包含：模板路径 + 财务摘要表 + 按 brief sections 检索的 chunks。

**怎么让我接力**：

> Process @vault/companies/NVDA/.brief_input.md

我会：
1. 读模板 `generation/templates/ai_hardware_brief.md.j2`
2. 用 chunks 填 `[CC]` 标记的 sections
3. 保留 `[USER]` sections（5/8/10）的占位符不动
4. 写出 `vault/companies/NVDA.md`
5. 在末尾"附录 A.2 引用来源"列出所有引用

完成后，你检查并填 [USER] 章节。

---

### 3. Thesis 验证 (M5) [Week 4]

```bash
uv run equity thesis-check --ticker NVDA --period CY2025Q4
# → vault/theses/.review_NVDA_CY2025Q4.md
```

prompt 包含：active theses + 本季财务对比 + relevant transcript 引用。

**接力**：

> Process @vault/theses/.review_NVDA_CY2025Q4.md

我会写出每条 thesis 的 verdict（validated / failed / mixed）+ 证据，并自动 append 到 `thesis_reviews` 表（通过 `equity thesis-check-apply` 二段命令）。

---

### 4. Macro Snapshot (M7) [Week 4]

```bash
uv run equity macro-snapshot
# → vault/macro/snapshots/.draft_2026-W18.md
```

prompt 包含：本周关键宏观指标变化 + active 宏观 thesis 清单。

**接力**：

> Process @vault/macro/snapshots/.draft_2026-W18.md

我会写出"对 AI 赛道的影响推演"段，输出到 `vault/macro/snapshots/2026-W18.md`。

---

### 5. 外部观点摘要 (M8) [Week 4]

```bash
uv run equity analyst-process --queue
# → vault/analyst_notes/.queue_2026-05-01.md
```

prompt 包含：当天新拉的 analyst notes 全文。

**接力**：

> Process @vault/analyst_notes/.queue_2026-05-01.md

我会逐篇生成 200 字摘要 + 抽取 tickers / sentiment / key_points，并写回 `analyst_notes` 表（通过 `equity analyst-process --apply` 命令）。

---

## 设计原则

- **CLI 负责事实**（数据库查询、检索、模板拼装），**Claude Code 负责文字**
- prompt 文件名 `.` 开头表示"中间态"，最终产出无 `.` 前缀
- 所有 prompt 文件都是纯 markdown，可被 git 追踪、人工审阅
- 所有最终产出都要带引用 `[#N]`，能追溯到 EDGAR / transcript / RSS 原文
- `[USER]` 标记的 sections 由你写，我永远不替你写

## 当不在 Claude Code 会话里时

如果某天你想跑 cron 自动化（比如出差），有两种切换方式：

1. **充值 Anthropic API**：在 `.env` 加 `ANTHROPIC_API_KEY`，把 `generation/*.py` 里的 `mode='prompt_file'` 改 `mode='api'`，CLI 直接调 SDK 完成
2. **保持现状**：每次回到电脑前批量 `Process @vault/...` 一次性消化堆积的 prompt 文件

阶段一 MVP 选第 2 种（成本 0、对 prompt 全可控）。
