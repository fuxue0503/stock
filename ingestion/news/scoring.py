"""新闻优先级打分 — 用于 dashboard 排序 / 过滤.

不依赖 LLM, 纯启发式. 4 类信号:
1. 关键词命中 (earnings / acquisition / FDA / lawsuit / capex / 出口管制 / CEO 变动)
2. 来源质量 (Reuters/Bloomberg/WSJ ↑, ETF roundup / 'best stocks' ↓)
3. Ticker 覆盖 (T1 命中 / 多 T1 / 关联 macro thesis)
4. 时效性 (< 6h ↑, > 7d ↓)

输出:
- score: 0-100 整数
- band: high (>=70) / medium (35-69) / low (<35)
- signals: 列表, 用于 UI tooltip 解释为什么这个分
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


T1_TICKERS = {
    "NVDA", "CEG", "MSFT", "GOOGL", "META", "PLTR", "CRM", "NOW",
    "AVGO", "AMD", "TSM", "VST", "GEV", "AMZN", "INTC", "MU",
}


# 关键词正则 -> 权重 (大写不敏感)
HIGH_WEIGHT_PATTERNS: list[tuple[str, int, str]] = [
    # 财报相关 (最强信号)
    (r"\b(beat|beats|topped|smashes?)\s+(earnings|estimate|expectation|forecast|consensus|wall street|q[1-4]|revenue|sales)", 35, "财报超预期"),
    (r"\b(misses?|missed|fell short|below)\s+(earnings|estimate|expectation|consensus|forecast|revenue|sales)", 35, "财报不及预期"),
    (r"\b(quarterly|q[1-4])\s+(earnings|results|report)", 25, "季度财报"),
    (r"\b(guidance|outlook|forecast)\s+(raised|cut|lowered|reduced|boosted|slashed)", 30, "Guidance 调整"),
    (r"\bguidance\b", 12, "Guidance 提及"),
    (r"\b(capex|capital expenditure|capital spending)\b", 15, "Capex"),

    # 重大企业事件
    (r"\b(acquir|merger|acquired|takeover|buyout|m&a)", 28, "并购"),
    (r"\b(layoffs?|job cuts?|fired|workforce reduction|restructuring)", 22, "重组裁员"),
    (r"\b(bankruptcy|default|liquidation|chapter 11)\b", 35, "破产"),
    (r"\b(spin\s?off|divestiture|carve\s?out)", 22, "分拆"),
    (r"\b(IPO|going public|direct listing)", 18, "IPO"),

    # 高管 / 治理
    (r"\b(CEO|CFO|chairman|founder)\s+(steps?\s?down|resigns?|departs?|fired|ousted|replaced|retiring)", 32, "高管变动"),
    (r"\b(named|appointed|hired)\s+(CEO|CFO|chairman|new)", 18, "高管任命"),
    (r"\b(insider|director|executive)\s+(buy|sell|sells|sold|sale|purchase)", 14, "内部人交易"),
    (r"\b(activist investor|hedge fund stake|13[dD] filing)", 18, "Activist"),

    # 监管 / 法律
    (r"\b(FDA|FTC|DOJ|SEC|EU)\s+(approv|reject|sue|fine|investigation|inquiry|probe|action|order)", 28, "监管行动"),
    (r"\b(antitrust|monopoly|breakup|class action|lawsuit|settlement|verdict|fine|penalty)", 25, "诉讼/反垄断"),
    (r"\b(export control|sanction|tariff|ban|restriction)", 24, "出口管制/制裁"),
    (r"\b(china|chinese)\s+(ban|export|restrict|tariff|cut\s?off)", 22, "中国限制"),

    # AI 赛道核心
    (r"\b(blackwell|rubin|hopper|trainium|MTIA|TPU|MI300|MI350|MI400)\b", 18, "AI 芯片产品"),
    (r"\b(hyperscaler|datacenter)\s+(capex|spending|investment|buildout|deal|contract|PPA)", 22, "Hyperscaler 资本"),
    (r"\b(OpenAI|Anthropic|xAI|Mistral|DeepSeek)\b", 14, "AI 模型公司"),
    (r"\b(AI\s+(arms?\s?race|bubble|peak|fatigue|disappointing))", 22, "AI 周期/见顶"),

    # 电力 / 核电
    (r"\b(nuclear|reactor|SMR|small modular)\b", 14, "核电"),
    (r"\b(PPA|power purchase agreement)", 18, "PPA"),
    (r"\b(grid|datacenter\s+power|energy\s+demand)", 12, "电力需求"),
]


MEDIUM_WEIGHT_PATTERNS: list[tuple[str, int, str]] = [
    (r"\b(upgrade|upgrades|downgrade|downgrades)\b", 16, "评级调整"),
    (r"\b(price target|PT|raised|lowered)", 12, "目标价"),
    (r"\b(buyback|repurchase|share repurchase)", 10, "回购"),
    (r"\b(dividend|distribution)\s+(raised|cut|increased|reduced|boosted|hiked)", 14, "分红调整"),
    (r"\b(partnership|deal|contract|agreement)\s+(with|between|signed)", 10, "合作"),
    (r"\b(launch|launches|launched|unveils?|introduces?)\s+(new|next|first)", 10, "产品发布"),
    (r"\b(beat|tops?|crushes?|surpasses?)\b", 8, "正面事件"),
    (r"\b(plunge|tumble|crash|fall|drop|sink)\s+", 12, "股价下跌"),
    (r"\b(rally|soar|surge|jump|spike|climb)\s+", 10, "股价上涨"),
    (r"\b(record\s+(high|low|earnings|revenue|sales))", 14, "创纪录"),
]

# 噪音关键词 (扣分)
NEGATIVE_PATTERNS: list[tuple[str, int, str]] = [
    (r"\b(ETF|etf)\s+(roundup|review|to (buy|consider|watch))", -25, "ETF 推荐文"),
    (r"\b(if you (invested|bought|put)|how much you'd have|millionaire)", -30, "Clickbait 回测"),
    (r"\b(best|top|hot|hottest)\s+\d*\s*(stocks?|picks?|buys?|investments?)\b", -20, "Top picks 文"),
    (r"\b(retirement|retire|dividend kings?|dividend champions?)\s+(stocks?|portfolio)", -15, "退休组合文"),
    (r"\b(\d+\s+(reasons|stocks|growth stocks)|stocks (to|that))\b", -15, "列表文"),
    (r"\b(zacks rank|zacks #|seeking alpha|Trefis|moomoo|Benzinga|InvestorPlace)\b", -8, "二线平台"),
    (r"\b(should you (buy|sell|invest|hold))\b", -12, "Should you buy 文"),
    (r"\bcrypto|coin|nft|bitcoin\b", -10, "加密"),
]


# 来源质量加成
SOURCE_QUALITY: dict[str, int] = {
    # 顶级金融媒体
    "reuters": 20, "bloomberg": 20, "wall street journal": 20, "wsj": 20,
    "financial times": 18, "ft.com": 18, "the economist": 16,
    "barron's": 16, "barrons": 16, "cnbc": 14,
    # 优质科技
    "the information": 18, "stratechery": 18, "semianalysis": 18,
    "techcrunch": 8, "the verge": 6, "ars technica": 6,
    # 中等
    "yahoo finance": 5, "marketwatch": 5, "morningstar": 5,
    "associated press": 12, "ap news": 12, "axios": 8,
    # 二线 (扣)
    "motley fool": -3, "fool.com": -3,
    "seeking alpha": -3, "investorplace": -8,
    "24/7 wall st.": -10, "24/7 wall st": -10, "247wallst": -10,
    "benzinga": -5, "zacks": -8, "trefis": -8, "smartasset": -10,
}


@dataclass(slots=True)
class NewsScore:
    score: int
    band: str  # 'high' / 'medium' / 'low'
    signals: list[dict]


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def score_news(
    title: str,
    publisher: str | None = None,
    publish_time: datetime | None = None,
    related_tickers: list[str] | None = None,
) -> NewsScore:
    title = (title or "").strip()
    publisher = (publisher or "").lower().strip()
    related = list(related_tickers or [])
    signals: list[dict] = []
    score = 30  # baseline

    # ---- 关键词 ----
    matched_high: set[str] = set()
    for pat, w, label in HIGH_WEIGHT_PATTERNS:
        if re.search(pat, title, re.IGNORECASE) and label not in matched_high:
            score += w
            signals.append({"signal": label, "delta": w})
            matched_high.add(label)
            if len(matched_high) >= 3:
                break  # 防 stacking 太多

    for pat, w, label in MEDIUM_WEIGHT_PATTERNS:
        if re.search(pat, title, re.IGNORECASE) and label not in matched_high:
            score += w
            signals.append({"signal": label, "delta": w})
            matched_high.add(label)

    for pat, w, label in NEGATIVE_PATTERNS:
        if re.search(pat, title, re.IGNORECASE):
            score += w  # w 是负值
            signals.append({"signal": label, "delta": w})
            break  # 命中一个噪音特征就够了

    # ---- 来源质量 ----
    if publisher:
        for src_key, w in SOURCE_QUALITY.items():
            if src_key in publisher:
                score += w
                signals.append({"signal": f"source:{publisher}", "delta": w})
                break

    # ---- Ticker 覆盖 ----
    t1_in_news = [t for t in related if t in T1_TICKERS]
    if len(t1_in_news) == 1:
        score += 8
        signals.append({"signal": f"T1 ticker: {t1_in_news[0]}", "delta": 8})
    elif len(t1_in_news) >= 2:
        score += 18
        signals.append({"signal": f"{len(t1_in_news)} T1 tickers: {','.join(t1_in_news)}", "delta": 18})

    # ---- 时效性 ----
    if publish_time:
        if publish_time.tzinfo is None:
            publish_time = publish_time.replace(tzinfo=timezone.utc)
        delta = _now_utc() - publish_time
        if delta < timedelta(hours=6):
            score += 12
            signals.append({"signal": "<6h fresh", "delta": 12})
        elif delta < timedelta(hours=24):
            score += 5
            signals.append({"signal": "<24h", "delta": 5})
        elif delta > timedelta(days=14):
            score -= 10
            signals.append({"signal": ">14d stale", "delta": -10})

    # Clamp
    score = max(0, min(100, score))

    if score >= 65:
        band = "high"
    elif score >= 35:
        band = "medium"
    else:
        band = "low"

    return NewsScore(score=score, band=band, signals=signals)
