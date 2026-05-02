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

    # 派生 Q2/Q3 cash flow (capex / operating_cash_flow) 用 YTD-diff 法.
    # 这两个字段在 10-Q 通常以 YTD 累计披露 (start=fy_start, end=quarter_end), 没 framed CY*Q*.
    # 单 Q2 = YTD-Q2 - Q1; 单 Q3 = YTD-Q3 - YTD-Q2.
    cashflow_fields = ("capex", "operating_cash_flow")
    for field in cashflow_fields:
        derived_quarters = _derive_quarterly_from_ytd(us_gaap, TAG_CANDIDATES[field])
        for cy_period, val in derived_quarters.items():
            if cy_period in facts_out and getattr(facts_out[cy_period], field) is not None:
                continue  # 已有 framed 数据, 不覆盖
            if cy_period not in facts_out:
                # 派生的 cash flow 落在不存在的 frame 上 (income 字段未填), 创建占位 fact
                # 这种情况下 period_end_date / filing_date 用 sample 的
                facts_out[cy_period] = QuarterlyFact(
                    fiscal_period=cy_period,
                    period_end_date="",
                    filing_date="",
                    form="10-Q (cashflow derived)",
                )
            setattr(facts_out[cy_period], field, val)

    return sorted(facts_out.values(), key=lambda f: f.fiscal_period)


def _derive_quarterly_from_ytd(
    us_gaap: dict[str, Any], candidate_tags: list[str]
) -> dict[str, float]:
    """从 10-Q YTD 累计 facts 派生单季度 cash flow.

    每份 10-Q 同时报告本期 + 上期 facts (用作 YoY 对比), 所以 (fy, fp) 对一个 end 值会
    出现多次. 我们按 `(fp, end)` 去重并保留**最早 filed** 的版本 (= 原始报告).

    Q1 是单季度, Q2/Q3 是 YTD 累计. 派生:
      单 Q2 = YTD-Q2 - Q1
      单 Q3 = YTD-Q3 - YTD-Q2

    Calendar period 映射:
      Q1 直接用其 framed CY*Q1 (如有);
      若 Q1 framed CY2024Q1, 则同 fiscal year 的 Q2 派生 → CY2024Q2, Q3 → CY2024Q3.
    没有 framed Q1 锚点的 fiscal year, 用 end 月份/3 启发式映射.
    """
    # (fp, end) -> earliest-filed fact
    by_fp_end: dict[tuple[str, str], dict[str, Any]] = {}
    # framed Q1 anchor: end -> framed CY*Q* (用 end 而不是 fy 作 key, 跨多个 10-Q 的同一 Q1)
    framed_q1_by_end: dict[str, str] = {}

    for tag in candidate_tags:
        if tag not in us_gaap:
            continue
        usd_facts = us_gaap[tag].get("units", {}).get("USD", [])
        for f in usd_facts:
            if f.get("form") != "10-Q":
                continue
            fp = f.get("fp")
            end = f.get("end")
            if fp not in {"Q1", "Q2", "Q3"} or not end:
                continue
            key = (fp, end)
            existing = by_fp_end.get(key)
            if existing is None or f.get("filed", "9999") < existing.get("filed", "9999"):
                by_fp_end[key] = f
            if fp == "Q1" and f.get("frame", "").startswith("CY"):
                framed_q1_by_end.setdefault(end, f["frame"])

    # 按 fiscal year 分组. 用 Q1 的 end 找它对应的 (Q2 end, Q3 end).
    # NVDA fy=2025: Q1 end=2024-04-28, Q2 end=2024-07-28 (~3 mo later), Q3 end=2024-10-27 (~6 mo)
    q1_ends = sorted(end for (fp, end) in by_fp_end if fp == "Q1")

    result: dict[str, float] = {}
    for q1_end in q1_ends:
        q1_fact = by_fp_end[("Q1", q1_end)]

        # 找接下来 60-130 天内的 Q2 end (同一 fiscal year)
        q2_end = None
        for fp, end in by_fp_end:
            if fp != "Q2":
                continue
            from datetime import date
            d1 = date.fromisoformat(q1_end)
            d2 = date.fromisoformat(end)
            if 60 <= (d2 - d1).days <= 130:
                q2_end = end
                break
        q2_fact = by_fp_end.get(("Q2", q2_end)) if q2_end else None

        # Q3 end = Q1 end + 6 months 左右
        q3_end = None
        for fp, end in by_fp_end:
            if fp != "Q3":
                continue
            from datetime import date
            d1 = date.fromisoformat(q1_end)
            d3 = date.fromisoformat(end)
            if 150 <= (d3 - d1).days <= 220:
                q3_end = end
                break
        q3_fact = by_fp_end.get(("Q3", q3_end)) if q3_end else None

        # Calendar period 锚点
        anchor = framed_q1_by_end.get(q1_end)
        if anchor:
            m = _QUARTER_RE.match(anchor)
            if m:
                cy_year = int(m.group(1))
                cy_q = int(m.group(2))
            else:
                continue
        else:
            # 启发式: q1_end 月 → quarter
            from datetime import date
            d = date.fromisoformat(q1_end)
            cy_year = d.year
            cy_q = (d.month - 1) // 3 + 1

        # Q1 单季 (直接)
        result[f"CY{cy_year}Q{cy_q}"] = float(q1_fact["val"])
        # Q2 单季 = YTD-Q2 - Q1
        if q2_fact:
            single_q2 = float(q2_fact["val"]) - float(q1_fact["val"])
            q2_cy = ((cy_q - 1 + 1) % 4) + 1
            q2_year = cy_year + (1 if cy_q >= 4 else 0)
            result[f"CY{q2_year}Q{q2_cy}"] = single_q2
        # Q3 单季 = YTD-Q3 - YTD-Q2
        if q2_fact and q3_fact:
            single_q3 = float(q3_fact["val"]) - float(q2_fact["val"])
            q3_cy = ((cy_q - 1 + 2) % 4) + 1
            q3_year = cy_year + (1 if cy_q >= 3 else 0)
            result[f"CY{q3_year}Q{q3_cy}"] = single_q3

    return result
