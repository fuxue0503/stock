"""Module-level Jinja2 templates singleton.

避免把 templates 挂在 app.state 上, 某些 starlette + jinja2 版本组合会触发
unhashable cache_key 的 bug. 直接 module-import 最稳.
"""

from __future__ import annotations

from fastapi.templating import Jinja2Templates

from storage.settings import PROJECT_ROOT


templates = Jinja2Templates(directory=str(PROJECT_ROOT / "dashboard" / "templates"))
