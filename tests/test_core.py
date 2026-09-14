# -*- coding: utf-8 -*-
"""单元测试：python -m unittest discover -s tests -v"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from labor_hours.core import (Record, category_summary, load_csv, make_record,
                              progress, sample_records, save_csv, to_markdown,
                              total_hours, weekly_summary)


class ValidationTests(unittest.TestCase):
    def test_valid_record(self):
        rec = make_record("2026-09-07", "项目研发", "搭建仓库", 4, "维护者", "README.md")
        self.assertEqual(rec.hours, 4.0)
        self.assertEqual(rec.date, "2026-09-07")

    def test_bad_date_format(self):
        with self.assertRaises(ValueError):
            make_record("2026/09/07", "项目研发", "x", 4)

    def test_nonexistent_date(self):
        with self.assertRaises(ValueError):
            make_record("2026-02-30", "项目研发", "x", 4)

    def test_hours_must_be_positive_and_bounded(self):
        with self.assertRaises(ValueError):
            make_record("2026-09-07", "项目研发", "x", 0)
        with self.assertRaises(ValueError):
            make_record("2026-09-07", "项目研发", "x", -1)
        with self.assertRaises(ValueError):
            make_record("2026-09-07", "项目研发", "x", 12.5)

    def test_required_text_fields(self):
        with self.assertRaises(ValueError):
            make_record("2026-09-07", "  ", "x", 4)
        with self.assertRaises(ValueError):
            make_record("2026-09-07", "项目研发", " ", 4)


class CsvTests(unittest.TestCase):
    def test_roundtrip(self):
        recs = sample_records()
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "records.csv"
            save_csv(path, recs)
            self.assertTrue(path.exists())
            loaded = load_csv(path)
        self.assertEqual([r.as_row() for r in loaded], [r.as_row() for r in recs])

    def test_missing_file_returns_empty(self):
        self.assertEqual(load_csv(Path("no_such_dir") / "nope.csv"), [])

    def test_invalid_row_reports_line(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "bad.csv"
            path.write_text("date,category,activity,hours,role,evidence\n"
                            "2026-09-07,项目研发,x,-2,成员,\n", encoding="utf-8")
            with self.assertRaises(ValueError) as ctx:
                load_csv(path)
            self.assertIn("第 2 行", str(ctx.exception))


class SummaryTests(unittest.TestCase):
    def test_sample_totals(self):
        recs = sample_records()
        self.assertEqual(len(recs), 4)
        self.assertEqual(total_hours(recs), 16.0)

    def test_weekly_and_category(self):
        recs = sample_records()
        weeks = weekly_summary(recs)
        self.assertEqual([w["week"] for w in weeks],
                         ["2026-W37", "2026-W38", "2026-W39", "2026-W40"])
        cats = {c["category"]: c["hours"] for c in category_summary(recs)}
        self.assertEqual(cats, {"项目研发": 8.0, "技术运维": 4.0, "开源社区": 4.0})

    def test_progress(self):
        recs = sample_records()[:2]
        prog = progress(recs, 16)
        self.assertEqual(prog["done"], 8.0)
        self.assertEqual(prog["remaining"], 8.0)
        self.assertEqual(prog["percent"], 50.0)
        self.assertFalse(prog["reached"])
        self.assertTrue(progress(sample_records(), 16)["reached"])

    def test_progress_rejects_bad_target(self):
        with self.assertRaises(ValueError):
            progress([], 0)

    def test_markdown_contains_tables_and_escapes_pipes(self):
        rec = make_record("2026-09-07", "项目研发", "a|b", 4, "维护者", "x")
        md = to_markdown([rec], 16)
        self.assertIn("| 2026-W37 |", md)
        self.assertIn("a\\|b", md)
        self.assertIn("累计学时：4 / 16", md)


if __name__ == "__main__":
    unittest.main()
