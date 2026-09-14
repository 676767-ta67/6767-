# -*- coding: utf-8 -*-
"""核心逻辑：记录模型、CSV 读写、汇总统计与 Markdown 报告导出。

只用标准库，保证 Python 3.9+ 可直接运行。
"""
from __future__ import annotations

import csv
import math
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterable, Optional

DEFAULT_CSV = Path("data/my_records.csv")
FIELDS = ["date", "category", "activity", "hours", "role", "evidence"]
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MAX_HOURS_PER_RECORD = 12.0


@dataclass(frozen=True)
class Record:
    """一条劳动/服务记录。"""

    date: str
    category: str
    activity: str
    hours: float
    role: str = "成员"
    evidence: str = ""

    @property
    def day(self) -> date:
        return date.fromisoformat(self.date)

    def as_row(self) -> list[str]:
        return [self.date, self.category, self.activity, f"{self.hours:g}",
                self.role, self.evidence]


def validate(record: Record) -> None:
    """校验单条记录，不合法时抛出 ValueError（不写入脏数据）。"""
    if not DATE_RE.match(record.date):
        raise ValueError(f"日期格式应为 YYYY-MM-DD，收到：{record.date!r}")
    try:
        date.fromisoformat(record.date)
    except ValueError as exc:
        raise ValueError(f"日期不存在：{record.date!r}") from exc
    if not record.category.strip():
        raise ValueError("类别不能为空")
    if not record.activity.strip():
        raise ValueError("活动名称不能为空")
    if not math.isfinite(record.hours) or record.hours <= 0:
        raise ValueError(f"学时必须为正数，收到：{record.hours!r}")
    if record.hours > MAX_HOURS_PER_RECORD:
        raise ValueError(f"单条学时不能超过 {MAX_HOURS_PER_RECORD:g}，收到：{record.hours:g}")


def make_record(date: str, category: str, activity: str, hours: float,
                role: str = "成员", evidence: str = "") -> Record:
    rec = Record(date.strip(), category.strip(), activity.strip(),
                 float(hours), role.strip() or "成员", evidence.strip())
    validate(rec)
    return rec


def load_csv(path: Path) -> list[Record]:
    """读取 CSV；文件不存在时返回空列表。"""
    path = Path(path)
    if not path.exists():
        return []
    records: list[Record] = []
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        for i, row in enumerate(csv.DictReader(f), start=2):
            if not row or not (row.get("date") or "").strip():
                continue
            try:
                rec = make_record(row.get("date", ""), row.get("category", ""),
                                  row.get("activity", ""), float(row.get("hours", 0)),
                                  row.get("role", "成员"), row.get("evidence", ""))
            except ValueError as exc:
                raise ValueError(f"{path} 第 {i} 行：{exc}") from exc
            records.append(rec)
    return records


def save_csv(path: Path, records: Iterable[Record]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(FIELDS)
        for rec in records:
            writer.writerow(rec.as_row())


def total_hours(records: Iterable[Record]) -> float:
    return round(sum(r.hours for r in records), 2)


def weekly_summary(records: Iterable[Record]) -> list[dict]:
    """按 ISO 周次（如 2026-W37）汇总，按时间升序。"""
    buckets: dict[str, dict] = {}
    for rec in records:
        iso = rec.day.isocalendar()
        key = f"{iso.year}-W{iso.week:02d}"
        b = buckets.setdefault(key, {"week": key, "start": rec.day, "end": rec.day,
                                      "count": 0, "hours": 0.0})
        b["start"] = min(b["start"], rec.day)
        b["end"] = max(b["end"], rec.day)
        b["count"] += 1
        b["hours"] = round(b["hours"] + rec.hours, 2)
    return [buckets[k] for k in sorted(buckets)]


def category_summary(records: Iterable[Record]) -> list[dict]:
    buckets: dict[str, dict] = {}
    for rec in records:
        b = buckets.setdefault(rec.category, {"category": rec.category, "count": 0, "hours": 0.0})
        b["count"] += 1
        b["hours"] = round(b["hours"] + rec.hours, 2)
    return sorted(buckets.values(), key=lambda x: (-x["hours"], x["category"]))


def progress(records: Iterable[Record], target: float = 16.0) -> dict:
    if target <= 0:
        raise ValueError("目标学时必须为正数")
    done = total_hours(records)
    return {"done": done, "target": round(target, 2),
            "remaining": round(max(0.0, target - done), 2),
            "percent": round(min(100.0, done / target * 100.0), 1),
            "reached": done >= target}


def _cell(value: object) -> str:
    """Markdown 表格单元格转义。"""
    return str(value).replace("|", "\\|").replace("\n", " ")


def to_markdown(records: Iterable[Record], target: float = 16.0) -> str:
    records = sorted(records, key=lambda r: (r.date, r.category))
    prog = progress(records, target)
    lines = ["# 劳动教育学时记录", "",
             f"- 记录条数：{len(records)}",
             f"- 累计学时：{prog['done']:g} / {prog['target']:g}（{prog['percent']}%）",
             f"- 是否达标：{'是' if prog['reached'] else '否，还差 ' + format(prog['remaining'], 'g') + ' 学时'}",
             "", "## 逐周学时汇总", "",
             "| 周次 | 起止日期 | 活动数 | 学时 |", "|---|---|---|---|"]
    for b in weekly_summary(records):
        lines.append(f"| {b['week']} | {b['start'].isoformat()} ~ {b['end'].isoformat()} "
                     f"| {b['count']} | {b['hours']:g} |")
    lines += ["", "## 明细", "",
              "| 日期 | 类别 | 活动 | 学时 | 角色 | 佐证材料 |", "|---|---|---|---|---|---|"]
    for r in records:
        lines.append(f"| {r.date} | {_cell(r.category)} | {_cell(r.activity)} | {r.hours:g} "
                     f"| {_cell(r.role)} | {_cell(r.evidence)} |")
    return "\n".join(lines) + "\n"


def sample_records() -> list[Record]:
    """4 周 × 4 学时 = 16 学时的示例数据（虚构，用于 `demo`）。"""
    rows = [
        ("2026-09-07", "项目研发", "开源仓库搭建与需求梳理", 4.0, "维护者", "git log / README.md"),
        ("2026-09-14", "项目研发", "核心统计模块开发与单元测试", 4.0, "维护者", "tests/test_core.py"),
        ("2026-09-21", "技术运维", "命令行工具与文档完善", 4.0, "维护者", "README.md"),
        ("2026-09-28", "开源社区", "Issue 处理与代码评审", 4.0, "维护者", "GitHub Issues"),
    ]
    return [make_record(*row) for row in rows]
