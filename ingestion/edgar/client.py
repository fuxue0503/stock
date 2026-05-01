"""SEC EDGAR HTTP 客户端 — 严格遵守 SEC 规范.

PRD §5.2 要求:
- 必须设 User-Agent (含联系方式), 否则 SEC 会限流甚至封 IP
- 限速 ≤ 10 req/sec, 我们保守按 1 req/sec
- retry + exponential backoff
"""

from __future__ import annotations

import time
from typing import Any

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from storage.settings import get_settings


_LAST_REQUEST_TIME: float = 0.0
_MIN_INTERVAL_SECONDS: float = 1.0  # 1 req/sec 上限


def _throttle() -> None:
    """全局限速 — 任意 EDGAR 调用间隔 ≥ 1s."""
    global _LAST_REQUEST_TIME
    now = time.monotonic()
    elapsed = now - _LAST_REQUEST_TIME
    if elapsed < _MIN_INTERVAL_SECONDS:
        time.sleep(_MIN_INTERVAL_SECONDS - elapsed)
    _LAST_REQUEST_TIME = time.monotonic()


class EdgarClient:
    """轻量包装 httpx.Client, 自带 SEC User-Agent + 限速 + retry."""

    BASE_URL = "https://www.sec.gov"
    DATA_URL = "https://data.sec.gov"

    def __init__(self) -> None:
        s = get_settings()
        s.require_keys("sec_user_agent")
        self._client = httpx.Client(
            headers={
                "User-Agent": s.sec_user_agent,
                "Accept-Encoding": "gzip, deflate",
                "Host": "www.sec.gov",
            },
            timeout=30.0,
            follow_redirects=True,
        )

    def __enter__(self) -> EdgarClient:
        return self

    def __exit__(self, *args: object) -> None:
        self._client.close()

    @retry(
        stop=stop_after_attempt(4),
        wait=wait_exponential(multiplier=2, min=2, max=30),
        retry=retry_if_exception_type((httpx.HTTPError, httpx.RequestError)),
        reraise=True,
    )
    def get(self, url: str, *, params: dict | None = None, host: str | None = None) -> httpx.Response:
        _throttle()
        headers = {"Host": host} if host else None
        r = self._client.get(url, params=params, headers=headers)
        r.raise_for_status()
        return r

    # ---------- 高层 API ----------

    def lookup_cik(self, ticker: str) -> str:
        """返回 CIK (10 位 0-padded). 用 SEC 官方 ticker→CIK 映射."""
        r = self.get(f"{self.BASE_URL}/files/company_tickers.json")
        data = r.json()
        ticker = ticker.upper()
        for entry in data.values():
            if entry.get("ticker", "").upper() == ticker:
                return str(entry["cik_str"]).zfill(10)
        raise KeyError(f"ticker {ticker!r} not found in EDGAR company_tickers")

    def submissions(self, cik: str) -> dict[str, Any]:
        """返回该 CIK 全部 submission 元数据 (含 recent filings 列表)."""
        cik = cik.zfill(10)
        r = self.get(f"{self.DATA_URL}/submissions/CIK{cik}.json", host="data.sec.gov")
        return r.json()

    def company_facts(self, cik: str) -> dict[str, Any]:
        """返回该 CIK 的全部 XBRL company facts (US-GAAP + DEI)."""
        cik = cik.zfill(10)
        r = self.get(f"{self.DATA_URL}/api/xbrl/companyfacts/CIK{cik}.json", host="data.sec.gov")
        return r.json()

    def filing_document(self, cik: str, accession_no: str, primary_doc: str) -> str:
        """下载某次 filing 的主文档原文 HTML/TXT."""
        cik_int = str(int(cik))
        acc_clean = accession_no.replace("-", "")
        url = f"{self.BASE_URL}/Archives/edgar/data/{cik_int}/{acc_clean}/{primary_doc}"
        r = self.get(url)
        return r.text
