"""Unit tests for SoloBiz Bill Cleaner."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from solobiz_cleaner.parser import clean_bill_csv


class CleanerTestSuite(unittest.TestCase):
    def test_wechat_preamble_and_dedup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out.csv"
            s = clean_bill_csv(ROOT / "examples" / "sample_wechat.csv", out)
            self.assertEqual(s.total_rows, 2)
            self.assertEqual(s.duplicates_removed, 1)
            self.assertEqual(s.expense_total, 68.0)
            self.assertEqual(s.income_total, 19.9)
            self.assertEqual(s.by_category.get("服务器与域名"), 68.0)

    def test_alipay_gbk_encoding(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "alipay_gbk.csv"
            out = Path(tmp) / "out.csv"
            content = (
                "支付宝交易明细\n"
                "交易创建时间,交易对方,收/支,金额(元)\n"
                "2026-11-03 09:00:00,阿里云,支出,120.00\n"
            )
            src.write_bytes(content.encode("gbk"))
            s = clean_bill_csv(src, out)
            self.assertEqual(s.total_rows, 1)
            self.assertEqual(s.by_category.get("服务器与域名"), 120.0)

    def test_cli_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "cli_out.csv"
            proc = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "solobiz_cleaner.cli",
                    "-i",
                    str(ROOT / "examples" / "sample_generic.csv"),
                    "-o",
                    str(out),
                ],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout)
            self.assertEqual(data["total_rows"], 2)
            self.assertEqual(data["duplicates_removed"], 1)


if __name__ == "__main__":
    unittest.main()
