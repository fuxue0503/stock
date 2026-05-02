"""Vault markdown → HTML 渲染 (用于 /companies/<ticker> 和 /sectors/<sector>)."""

from __future__ import annotations

import re
from pathlib import Path

import markdown


_MD = markdown.Markdown(
    extensions=[
        "extra",          # tables, fenced code, footnotes, etc.
        "sane_lists",
        "toc",
        "codehilite",
        "admonition",
    ],
    extension_configs={
        "codehilite": {"css_class": "highlight", "guess_lang": False},
        "toc": {"permalink": False},
    },
    output_format="html5",
)


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """提取 YAML frontmatter (--- ... ---), 返回 (meta_dict, body)."""
    if not text.startswith("---"):
        return {}, text
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.DOTALL)
    if not m:
        return {}, text
    import yaml

    try:
        meta = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        meta = {}
    return meta, m.group(2)


def render_markdown_file(path: Path) -> tuple[dict, str]:
    """读 .md 文件 → (frontmatter, html)."""
    if not path.exists():
        return {}, "<p class='text-zinc-500'>(file not found)</p>"
    raw = path.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(raw)
    _MD.reset()
    html = _MD.convert(body)
    return meta, html
