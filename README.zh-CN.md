<div align="center">

<img src="assets/banner.zh-CN.svg" alt="LabelGapMosaic · 按组定位标注缺口和样本完全缺失" width="100%">

**按组定位标注缺口和样本完全缺失**

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，零运行依赖，版本 0.1.0，Ruff 0.17.8，0BSD" height="22">

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/LabelGapMosaic/actions/workflows/ci.yml)

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

## 一分钟上手 · 新增一个标注能补齐哪个组

可用预算只有一个标注。要求 `min_coverage: 1` 时，平原还差一个，山谷差两个，沿海完全缺样。设置 `label_budget: 1` 即可安排下一批。

在仓库根目录使用 Python 3.11+，无需安装。

```bash
python labelgapmosaic.py examples/label_budget.json --json
```

[完整输入](examples/label_budget.json) · [完整报告](examples/label_budget.report.json) · 退出码 `1` · `details.label_plan.proposals`

```json
[
  {"group": "plain", "labels_needed": 1, "funded": true},
  {"group": "valley", "labels_needed": 2, "funded": false}
]
```

非负整数预算用于标注已有记录，每条消耗一个单位。按补齐成本从低到高分配，同成本按组名排序，使新增达标的预期组数最多。完全缺样的组需要采集新记录，预期外的组不分配预算。即使预算足以补齐全部缺口，原覆盖率判定仍反映当前数据。

## 为什么用 LabelGapMosaic

- 整个分组消失。
- 部分记录仍未标注。
- 总平均值掩盖分组覆盖差异。

<img src="assets/concept.zh-CN.svg" alt="通过与复核样例的字段对照 · flagged_groups" width="100%">

## 快速开始

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python labelgapmosaic.py examples/clean.json
python -m pip install .
labelgapmosaic examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
labelgapmosaic examples/flagged.json
```

<img src="assets/demo.zh-CN.svg" alt="LabelGapMosaic 两组示例的终端输出及退出码 0 和 1" width="100%">

## 工作原理

expected_groups 声明应有分组。records 记录 group 和布尔值 labeled。按组核对标注比例是否达到 [0,1] 内的 min_coverage，并单列无记录的分组。

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

```python
import json
from pathlib import Path
from labelgapmosaic import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["records"][0]["labeled"] = False
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

预期摘要

```json
{
  "groups": 2,
  "records": 2,
  "labeled": 1,
  "flagged_groups": 1
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
labelgapmosaic examples/clean.json --json > report.json
```

## 输入与输出

输入为 UTF-8 JSON 对象。各字段的约束见上方工作原理。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `expected_groups` | 数组 (2) | 数组 (3) |
| `records` | 数组 (2) | 数组 (3) |
| `min_coverage` | `0.8` | `0.8` |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `groups` | `2` | `3` |
| `records` | `2` | `3` |
| `labeled` | `2` | `2` |
| `flagged_groups` | `0` | `2` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
labelgapmosaic [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

标注存在不代表标注正确。

## 开发验证

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
