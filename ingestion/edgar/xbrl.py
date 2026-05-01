"""XBRL 财务字段抽取 — 从 SEC company_facts JSON 拉关键字段.

核心做法: 用 SEC 提供的 `frame` 字段做日历期对齐, 避免不同公司 fiscal year
错配, 也避免 EDGAR 在新 10-K 里重述往年数据导致 (fy, fp) 重复的问题.

frame 形式:
  - 'CY2024Q3'  → 日历 Q3 2024 (单季度)
  - 'CY2024'    → 日历 2024 全年
  - 没有 frame 的 fact 通常是: 累计 / 重述 / dimensions, 跳过

PRD §5.3 的 fiscal_period 列在我们这里改用 'CY2024Q3' 这种日历期标签, 这样 NVDA
(财年 1 月底) 和 CEG (日历年) 能直接对比 — 这正是横向分析所需.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any


# 候选 XBRL tag — 同一字段不同公司用不同 tag, 按优先级取
TAG_CANDIDATES: dict[str, list[str]] = {
    "revenue": [
        "RevenueFromContractWithCustomerExcludingAssessedTax",
        "RevenueFromContractWithCustomerIncludingAssessedTax",
        "Revenues",
        "SalesRevenueNet",
    ],
    "gross_profit": ["GrossProfit"],
    "operating_income": ["OperatingIncomeLoss"],
    "net_income": [
        "NetIncomeLoss",
        "ProfitLoss",
        "NetIncomeLossAvailableToCommonStockholdersBasic",
    ],
    "operating_cash_flow": [
        "NetCashProvidedByUsedInOperatingActivities",
        "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations",
    ],
    "capex": [
        "PaymentsToAcquirePropertyPlantAndEquipment",
        "PaymentsToAcquireProductiveAssets",
        "CapitalExpenditures",
    ],
}


_QUARTER_RE = re.compile(r"^CY(\d{4})Q([1-4])$")
_YEAR_RE = re.compile(r"^CY(\d{4})$")


@dataclass(slots=True)
class QuarterlyFact:
    fiscal_period: str        # "CY2024Q3"
    period_end_date: str
    filing_date: str
    form: str
    revenue: float | None = None
    gross_profit: float | None = None
    operating_income: float | None = None
    net_income: float | None = None
    operating_cash_flow: float | None = None
    capex: float | None = None

    @property
    def free_cash_flow(self) -> float | None:
        if self.operating_cash_flow is None or self.capex is None:
            return None
        return self.operating_cash_flow - self.capex


def _index_by_frame(usd_facts: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """按 frame 聚合 (CY*Q* 季度 + CY**** 年度), 同 frame 取最新 filed."""
    out: dict[str, dict[str, Any]] = {}
    for f in usd_facts:
        frame = f.get("frame")
        if not frame:
            continue
        if not (_QUARTER_RE.match(frame) or _YEAR_RE.match(frame)):
            continue
        existing = out.get(frame)
        if existing is None or f.get("filed", "") > existing.get("filed", ""):
            out[frame] = f
    return out


def _merge_candidate_tags(
    us_gaap: dict[str, Any], candidates: list[str]
) -> dict[str, dict[str, Any]]:
    """联合所有候选 tag 的 framed facts. 同一 frame 出现在多个 tag 时, 取候选清单
    里靠前的 (优先级高的). 这样兼容公司在不同年份切换 tag 的情况 (e.g. NVDA
    早期用 RevenueFromContract..., 近年用 Revenues)."""
    merged: dict[str, dict[str, Any]] = {}
    for tag in candidates:
        if tag not in us_gaap:
            continue
        usd_facts = us_gaap[tag].get("units", {}).get("USD", [])
        indexed = _index_by_frame(usd_facts)
        for frame, fact in indexed.items():
            if frame not in merged:
                merged[frame] = fact
    return merged


def extract_quarterly(company_facts: dict[str, Any]) -> list[QuarterlyFact]:
    """从 company_facts JSON 抽取季度数据 (calendar-quarter aligned)."""
    us_gaap = company_facts.get("facts", {}).get("us-gaap", {})

    # field → frame → fact
    field_data: dict[str, dict[str, dict[str, Any]]] = {}
    for field, candidates in TAG_CANDIDATES.items():
        idx = _merge_candidate_tags(us_gaap, candidates)
        if idx:
            field_data[field] = idx

    # 收集所有出现的 frames
    all_frames: set[str] = set()
    for periods in field_data.values():
        all_frames.update(periods.keys())

    # 把 CY2024 (年度) 转成 Q4 派生候选, 季度直接用
    quarterly_frames = {f for f in all_frames if _QUARTER_RE.match(f)}
    annual_frames = {f for f in all_frames if _YEAR_RE.match(f)}

    facts_out: dict[str, QuarterlyFact] = {}

    for frame in sorted(quarterly_frames):
        # 取该 frame 任一个 fact 作为元数据样本
        sample: dict[str, Any] | None = None
        for periods in field_data.values():
            if frame in periods:
                sample = periods[frame]
                break
        if sample is None:
            continue
        q = QuarterlyFact(
            fiscal_period=frame,
            period_end_date=sample.get("end", ""),
            filing_date=sample.get("filed", ""),
            form=sample.get("form", ""),
        )
        for field, periods in field_data.items():
            v = periods.get(frame)
            if v is not None:
                setattr(q, field, float(v["val"]))
        facts_out[frame] = q

    # 派生 Q4: 用 CY2024 年度 - CY2024Q1 - CY2024Q2 - CY2024Q3
    for frame in sorted(annual_frames):
        m = _YEAR_RE.match(frame)
        if not m:
            continue
        year = m.group(1)
        q4_frame = f"CY{year}Q4"
        if q4_frame in facts_out:
            continue  # 已有真实 Q4 数据, 不覆盖
        q1, q2, q3 = (facts_out.get(f"CY{year}Q{i}") for i in (1, 2, 3))
        if not (q1 and q2 and q3):
            continue
        sample: dict[str, Any] | None = None
        for periods in field_data.values():
            if frame in periods:
                sample = periods[frame]
                break
        if sample is None:
            continue
        derived = QuarterlyFact(
            fiscal_period=q4_frame,
            period_end_date=sample.get("end", ""),
            filing_date=sample.get("filed", ""),
            form="10-K (Q4 derived)",
        )
        for field in TAG_CANDIDATES:
            annual_v = field_data.get(field, {}).get(frame)
            if annual_v is None:
                continue
            q1_v = getattr(q1, field)
            q2_v = getattr(q2, field)
            q3_v = getattr(q3, field)
            if None in (q1_v, q2_v, q3_v):
                continue  # Q1/Q2/Q3 任一缺值则不派生该字段, 避免误差累积
            setattr(derived, field, float(annual_v["val"]) - q1_v - q2_v - q3_v)
        facts_out[q4_frame] = derived

    return sorted(facts_out.values(), key=lambda f: f.fiscal_period)
