# 校园劳动学时记录工具（campus-labor-hours）

> 面向参加《劳动教育Ⅱ》等课程的同学：用一条命令记录每次劳动/志愿服务，自动汇总周次与类别学时、检查是否达到目标学时，并导出可直接粘贴进实践报告的 Markdown 表格。

[![tests](https://github.com/676767-ta67/6767-/actions/workflows/test.yml/badge.svg)](https://github.com/676767-ta67/6767-/actions/workflows/test.yml)

## 功能

- **记录**：`add` 命令把一次劳动/服务写入 CSV（日期、类别、活动、学时、角色、佐证材料）；
- **校验**：日期格式、学时范围（0 < 学时 ≤ 12）、必填字段，非法输入直接报错，不写入脏数据；
- **统计**：`stats` 按 ISO 周次与类别汇总学时，显示距离目标学时的完成进度；
- **导出**：`report` 生成 Markdown 报告，包含周次汇总表和明细表，可直接贴进《劳动教育Ⅱ》实践报告；
- **演示**：`demo` 生成 16 学时的示例数据，方便第一次使用时预览效果；
- **零依赖**：只用 Python 标准库，Python 3.9+ 即可运行，Windows / macOS / Linux 通用。

## 快速开始

```bash
# 1. 获取代码
git clone https://github.com/676767-ta67/6767-.git
cd campus-labor-hours

# 2. 生成一份 16 学时的示例数据（会写到 data/my_records.csv）
python -m labor_hours demo --out data/my_records.csv

# 3. 查看统计
python -m labor_hours stats --csv data/my_records.csv --target 16

# 4. 导出 Markdown 报告
python -m labor_hours report --csv data/my_records.csv --out 实践记录.md
```

Windows 用户把 `python` 换成 `py -3` 或完整解释器路径即可。

## 记录自己的数据

```bash
python -m labor_hours add ^
  --csv data/my_records.csv ^
  --date 2026-09-14 ^
  --category 项目研发 ^
  --activity "核心统计模块开发与单元测试" ^
  --hours 4 ^
  --role 维护者 ^
  --evidence "tests/test_core.py 与提交记录"
```

> 上面是 Windows 的续行写法；Linux/macOS 把 `^` 换成 `\`。

字段说明：

| 字段 | 必填 | 说明 |
|---|---|---|
| `--date` | 是 | `YYYY-MM-DD`，用于按 ISO 周次汇总 |
| `--category` | 是 | 类别，建议用：劳动服务 / 志愿服务 / 项目研发 / 技术运维 / 开源社区 |
| `--activity` | 是 | 活动名称，一句话说明做了什么 |
| `--hours` | 是 | 学时，0 < hours ≤ 12 的有限数 |
| `--role` | 否 | 本人在活动中的角色，默认“成员” |
| `--evidence` | 否 | 佐证材料，如提交记录、截图名、文档路径 |

## 命令一览

| 命令 | 作用 |
|---|---|
| `python -m labor_hours demo [--out data/my_records.csv]` | 生成 4 周共 16 学时示例数据 |
| `python -m labor_hours add ...` | 追加一条记录 |
| `python -m labor_hours list [--csv ...]` | 列出全部记录 |
| `python -m labor_hours stats [--csv ...] [--target 16]` | 按周次/类别汇总 + 目标进度 |
| `python -m labor_hours report [--csv ...] [--out 实践记录.md]` | 导出 Markdown 报告 |

## 生成的报告长什么样

`report` 会生成两张表：

1. **逐周学时汇总**：周次（如 `2026-W37`）、起止日期、活动数、学时，最后一行合计；
2. **明细表**：日期、类别、活动、学时、角色、佐证材料。

把这两张表粘进《劳动教育Ⅱ》实践活动报告的“逐周实践记录”和“成果清单”部分即可。

## 项目结构

```
campus-labor-hours/
├── labor_hours/
│   ├── __init__.py      # 版本号
│   ├── __main__.py      # python -m labor_hours 入口
│   ├── core.py          # 数据模型、CSV 读写、汇总与 Markdown 导出
│   └── cli.py           # 命令行参数解析
├── tests/test_core.py   # 单元测试（unittest）
├── data/sample_records.csv  # 16 学时示例数据
├── .github/workflows/test.yml  # GitHub Actions：推送时自动跑测试
├── LICENSE              # MIT
└── README.md
```

## 运行测试

```bash
python -m unittest discover -s tests -v
```

## 作为开源社区实践的说明

本仓库是一个完整的开源实践样例：包含功能代码、单元测试、示例数据、README 文档、MIT 许可证与 GitHub Actions 持续集成。  
在劳动教育实践中，可以写：

- **实践内容**：参与/维护开源项目，完成了从需求分析、编码、测试到文档与发布的全过程；
- **个人贡献**：`labor_hours/core.py` 的统计与导出模块、`cli.py` 的命令行交互、`tests/test_core.py` 的单元测试；
- **可核查证据**：GitHub 仓库链接、提交历史（`git log`）、Actions 测试通过记录。

## 数据与隐私

- 所有记录保存在本地 CSV，程序不联网、不上传任何数据；
- 示例数据为虚构内容（日期统一在 2026 年 9 月），不包含任何真实个人信息；
- 建议不要把他人的姓名、学号等隐私信息写入 `activity` 或 `evidence` 字段。

## 许可证

MIT License，见 [LICENSE](LICENSE)。


