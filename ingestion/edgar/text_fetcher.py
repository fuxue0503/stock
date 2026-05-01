"""下载 filing 主文档 (HTML/TXT) 并转成纯文本.

- 优先用 filings 表里已存的 url
- HTML → BeautifulSoup 抽 visible text, 去导航/页眉/页脚
- 按 SEC 10-K/10-Q "Item" 标题拆 sections, 给每个 chunk 带上 section 元数据
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from bs4 import BeautifulSoup

from ingestion.edgar.client import EdgarClient
from storage.db.connection import get_conn


# 匹配 "Item 1.", "Item 1A.", "ITEM 7" 等
ITEM_HEADER_RE = re.compile(
    r"^\s*(item\s+\d+[a-z]?)\s*[\.:\-—]?\s*(.{0,150})$",
    re.IGNORECASE | re.MULTILINE,
)


@dataclass(slots=True)
class FilingSection:
    item: str            # "Item 1A" / "Item 7"
    title: str           # "Risk Factors" / "Management's Discussion..."
    text: str            # 该 section 的纯文本


def html_to_text(html: str) -> str:
    """SEC HTML → plain text. 去 script/style/page-break 等."""
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "head", "meta", "link", "img"]):
        tag.decompose()
    # SEC 文档常用 hr/pagebreak 分页, 我们替换为换行
    for hr in soup.find_all("hr"):
        hr.replace_with("\n\n")
    text = soup.get_text(separator="\n")
    # 多空行 / 多空格压扁
    text = re.sub(r"\n[ \t]*\n[ \t\n]*", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def split_by_items(text: str) -> list[FilingSection]:
    """按 Item 标题切分; 没识别出 item 的整体作为一个 'preamble' section."""
    sections: list[FilingSection] = []
    matches = list(ITEM_HEADER_RE.finditer(text))
    if not matches:
        return [FilingSection(item="full", title="", text=text)]

    # 文档开头到第一个 Item 之前
    if matches[0].start() > 50:
        sections.append(
            FilingSection(item="preamble", title="", text=text[: matches[0].start()].strip())
        )
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        item = m.group(1).strip().title().replace(" ", " ")
        title = m.group(2).strip().split("\n")[0][:80]
        body = text[m.end():end].strip()
        if len(body) < 100:  # 跳过纯标题没正文的 section (常见于目录页)
            continue
        sections.append(FilingSection(item=item, title=title, text=body))
    return sections


def fetch_filing_text(filing_url: str) -> str:
    """通过 EdgarClient 下载 filing 主文档, 自动转纯文本."""
    with EdgarClient() as e:
        # 用直接 GET 复用限速 + retry
        host = "www.sec.gov" if "www.sec.gov" in filing_url else None
        # client.get 期望传 url, 由其内部带 host header
        r = e.get(filing_url, host=host)
        ct = r.headers.get("Content-Type", "")
        body = r.text
    if "html" in ct.lower() or body.lstrip().lower().startswith(("<!doctype", "<html")):
        return html_to_text(body)
    return body


def fetch_and_store_section_text(filing_id: str) -> int:
    """读 DB filings 表的 url, 抓正文, 写回内存供 chunking 使用. 返回 sections 数."""
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT url FROM filings WHERE filing_id = %s", (filing_id,))
        row = cur.fetchone()
    if not row or not row.get("url"):
        raise KeyError(f"filing {filing_id} not found or has no url")
    text = fetch_filing_text(row["url"])
    sections = split_by_items(text)
    return len(sections)
