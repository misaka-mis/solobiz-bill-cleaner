"""Keyword-based transaction categorization rules."""

from __future__ import annotations

import json
from pathlib import Path

DEFAULT_RULES: dict[str, list[str]] = {
    "模型与API": ["openai", "anthropic", "gemini", "deepseek", "api"],
    "服务器与域名": ["cloudflare", "aliyun", "阿里云", "tencent", "腾讯云", "aws", "vercel"],
    "软件订阅": ["jetbrains", "adobe", "notion", "figma", "github"],
    "平台手续费": ["afdian", "爱发电", "mianbaoduo", "面包多", "gumroad", "stripe", "手续费"],
    "设备办公": ["京东", "jd", "apple", "办公", "键盘", "显示器"],
}


def load_rules(path: Path | None = None) -> dict[str, list[str]]:
    if path and path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return DEFAULT_RULES


def classify_transaction(vendor: str, tx_type: str, rules: dict[str, list[str]]) -> str:
    if tx_type == "INCOME":
        return "主营收入"
    low = vendor.lower()
    for category, keywords in rules.items():
        if any(k.lower() in low for k in keywords):
            return category
    return "其他支出"
