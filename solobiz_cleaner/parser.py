"""Offline CSV parser & deduplicator for WeChat Pay, Alipay, and Generic CSVs."""

from __future__ import annotations

import csv
import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from solobiz_cleaner.rules import classify_transaction, load_rules


@dataclass(frozen=True)
class CleanSummary:
    total_rows: int
    duplicates_removed: int
    income_total: float
    expense_total: float
    by_category: dict[str, float]


def decode_csv_text(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "gbk", "gb18030"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Unsupported file encoding for {path}")


def _find_header_index(lines: list[str]) -> int:
    for idx, line in enumerate(lines):
        if "交易时间" in line or "交易创建时间" in line or "date" in line.lower():
            return idx
    return 0


def _normalize_amount(raw: str) -> float:
    cleaned = raw.replace("¥", "").replace("￥", "").replace("$", "").replace(",", "").strip()
    return float(cleaned) if cleaned else 0.0


def clean_bill_csv(
    input_path: Path,
    output_path: Path,
    *,
    rules_path: Path | None = None,
) -> CleanSummary:
    text = decode_csv_text(input_path)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if not lines:
        raise ValueError("Empty CSV file")

    header_idx = _find_header_index(lines)
    reader = csv.DictReader(lines[header_idx:])
    rules = load_rules(rules_path)

    seen: set[str] = set()
    cleaned_rows: list[dict[str, Any]] = []
    dups = 0
    inc_total = 0.0
    exp_total = 0.0
    by_cat: dict[str, float] = {}

    for row in reader:
        norm = {str(k).strip(): str(v or "").strip() for k, v in row.items() if k is not None}
        dt = (norm.get("date") or norm.get("交易时间") or norm.get("交易创建时间") or "")[:10]
        vendor = norm.get("vendor") or norm.get("交易对方") or norm.get("商品说明") or "Unknown"
        amt_str = norm.get("amount") or norm.get("金额(元)") or norm.get("金额") or "0"
        amt = _normalize_amount(amt_str)
        cur = (norm.get("currency") or "CNY").upper()

        raw_dir = norm.get("type") or norm.get("收/支") or ""
        if raw_dir in ("收入", "INCOME"):
            tx_type = "INCOME"
        elif raw_dir in ("支出", "EXPENSE"):
            tx_type = "EXPENSE"
        else:
            tx_type = "EXPENSE"

        fp = hashlib.sha256(f"{dt}|{vendor}|{amt:.2f}|{cur}|{tx_type}".encode("utf-8")).hexdigest()[:16]
        if fp in seen:
            dups += 1
            continue
        seen.add(fp)

        cat = classify_transaction(vendor, tx_type, rules)
        if tx_type == "INCOME":
            inc_total += amt
        else:
            exp_total += amt
            by_cat[cat] = round(by_cat.get(cat, 0.0) + amt, 2)

        cleaned_rows.append({
            "Date": dt,
            "Type": tx_type,
            "Category": cat,
            "Vendor": vendor,
            "Currency": cur,
            "Amount": f"{amt:.2f}",
            "Fingerprint": fp,
        })

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["Date", "Type", "Category", "Vendor", "Currency", "Amount", "Fingerprint"],
        )
        writer.writeheader()
        writer.writerows(cleaned_rows)

    return CleanSummary(
        total_rows=len(cleaned_rows),
        duplicates_removed=dups,
        income_total=round(inc_total, 2),
        expense_total=round(exp_total, 2),
        by_category=by_cat,
    )
