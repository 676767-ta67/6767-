# -*- coding: utf-8 -*-
"""命令行入口：python -m labor_hours <命令>。"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import (DEFAULT_CSV, Record, category_summary, load_csv, make_record,
                   progress, sample_records, save_csv, to_markdown, total_hours,
                   weekly_summary)


def _fmt_table(headers: list[str], rows: list[list[str]]) -> str:
    widths = [max(len(str(h)), *(len(str(r[i])) for r in rows)) if rows else len(h)
              for i, h in enumerate(headers)]
    line = "  ".join(str(h).ljust(widths[i]) for i, h in enumerate(headers))
    sep = "  ".join("-" * w for w in widths)
    body = "\n".join("  ".join(str(c).ljust(widths[i]) for i, c in enumerate(r)) for r in rows)
    return "\n".join([line, sep, body]) if rows else line + "\n" + sep


def cmd_add(args) -> int:
    records = load_csv(args.csv)
    try:
        rec = make_record(args.date, args.category, args.activity, args.hours,
                          args.role, args.evidence)
    except ValueError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    records.append(rec)
    save_csv(args.csv, records)
    print(f"已添加：{rec.date} {rec.category} {rec.activity}（{rec.hours:g} 学时）")
    print(f"当前累计：{total_hours(records):g} 学时，共 {len(records)} 条 → {args.csv}")
    return 0


def cmd_list(args) -> int:
    records = load_csv(args.csv)
    if not records:
        print(f"{args.csv} 中还没有记录，先用 add 或 demo 添加。")
        return 0
    rows = [[r.date, r.category, r.activity, f"{r.hours:g}", r.role] for r in records]
    print(_fmt_table(["日期", "类别", "活动", "学时", "角色"], rows))
    print(f"\n共 {len(records)} 条，合计 {total_hours(records):g} 学时")
    return 0


def cmd_stats(args) -> int:
    records = load_csv(args.csv)
    if not records:
        print(f"{args.csv} 中还没有记录，先用 add 或 demo 添加。")
        return 0
    print("== 逐周学时 ==")
    rows = [[b["week"], f"{b['start']}~{b['end']}", b["count"], f"{b['hours']:g}"]
            for b in weekly_summary(records)]
    print(_fmt_table(["周次", "起止日期", "条数", "学时"], rows))
    print("\n== 类别学时 ==")
    rows2 = [[c["category"], c["count"], f"{c['hours']:g}"] for c in category_summary(records)]
    print(_fmt_table(["类别", "条数", "学时"], rows2))
    prog = progress(records, args.target)
    print(f"\n目标 {prog['target']:g} 学时，已完成 {prog['done']:g} 学时"
          f"（{prog['percent']}%），剩余 {prog['remaining']:g} 学时"
          f" —— {'已达标' if prog['reached'] else '未达标'}")
    return 0


def cmd_report(args) -> int:
    records = load_csv(args.csv)
    if not records:
        print(f"{args.csv} 中还没有记录，先用 add 或 demo 添加。", file=sys.stderr)
        return 1
    md = to_markdown(records, args.target)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(md, encoding="utf-8")
        print(f"已生成 {out}（{len(records)} 条，共 {total_hours(records):g} 学时）")
    else:
        print(md, end="")
    return 0


def cmd_demo(args) -> int:
    recs = sample_records()
    save_csv(args.out, recs)
    print(f"已生成 {args.out}：{len(recs)} 条示例记录，共 {total_hours(recs):g} 学时")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="labor_hours",
        description="校园劳动/志愿服务学时记录与报告导出工具")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="追加一条学时记录")
    p_add.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    p_add.add_argument("--date", required=True, help="YYYY-MM-DD")
    p_add.add_argument("--category", required=True, help="劳动服务/志愿服务/项目研发/技术运维/开源社区…")
    p_add.add_argument("--activity", required=True)
    p_add.add_argument("--hours", type=float, required=True)
    p_add.add_argument("--role", default="成员")
    p_add.add_argument("--evidence", default="")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="列出全部记录")
    p_list.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    p_list.set_defaults(func=cmd_list)

    p_stats = sub.add_parser("stats", help="按周次和类别统计学时")
    p_stats.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    p_stats.add_argument("--target", type=float, default=16.0)
    p_stats.set_defaults(func=cmd_stats)

    p_report = sub.add_parser("report", help="导出 Markdown 报告")
    p_report.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    p_report.add_argument("--target", type=float, default=16.0)
    p_report.add_argument("--out", default="", help="输出文件；留空打印到终端")
    p_report.set_defaults(func=cmd_report)

    p_demo = sub.add_parser("demo", help="生成 16 学时示例数据")
    p_demo.add_argument("--out", type=Path, default=DEFAULT_CSV)
    p_demo.set_defaults(func=cmd_demo)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
