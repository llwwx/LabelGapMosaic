<div align="center">

<img src="assets/banner.svg" alt="LabelGapMosaic · Four records, one existing label and a budget for one more" width="100%">

**Plan which groups can reach a label coverage target on a fixed budget and separate groups that still need data collection.**

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/LabelGapMosaic/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

If only one annotation slot remains, where can it bring a group up to target? Start with the smallest reachable gaps and keep absent groups on a separate collection list.

## One minute · Which group can one new label repair?

One label is available. At `min_coverage: 1`, the plain needs one label, the valley needs two and the coast has no records. Set `label_budget: 1` to plan the next batch.

Run from the checkout with Python 3.11+. No install needed.

```bash
python labelgapmosaic.py examples/label_budget.json --json
```

[Input](examples/label_budget.json) · [Full report](examples/label_budget.report.json) · Exit `1` · `details.label_plan.proposals`

```json
[
  {"group": "plain", "labels_needed": 1, "funded": true},
  {"group": "valley", "labels_needed": 2, "funded": false}
]
```

A nonnegative integer budget counts labels on existing records. Each costs one unit. Fund complete groups in ascending cost order, breaking ties by name. This maximizes the number of newly compliant expected groups. Absent groups need new records. Unexpected groups receive no budget. The original coverage decision describes the current data, even if all proposed repairs are affordable.

<img src="assets/demo.svg" alt="label_budget.json · LabelGapMosaic terminal output and exit 1" width="100%">

## Why LabelGapMosaic?

- A whole group goes missing.
- A row remains unlabeled.
- A global average hides uneven coverage.

<img src="assets/concept.svg" alt="Four records, one existing label and a budget for one more" width="100%">

One new label takes **plain** from 1/2 to 2/2. The valley still needs two. The coast has no records and no coverage fraction, so its next step is data collection.

## Quick start

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python labelgapmosaic.py examples/clean.json
python -m pip install .
labelgapmosaic examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
labelgapmosaic examples/flagged.json
```

## How it works

For each observed group, divide the number of labeled records by the total records in that group. An expected group with no records has `null` coverage and gets the `absent` flag. This differs from a group with records but no labels, whose coverage is zero.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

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

Expected summary

```json
{
  "groups": 2,
  "records": 2,
  "labeled": 1,
  "flagged_groups": 1
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
labelgapmosaic examples/clean.json --json > report.json
```

## Input and output

List unique nonempty strings in `expected_groups`. Each `records` entry needs a nonempty string `group` and boolean `labeled`. Set `min_coverage` in [0, 1] (default 1). Missing groups, unexpected groups and coverage below the threshold each fail the check.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `expected_groups` | array (2) | array (3) |
| `records` | array (2) | array (3) |
| `min_coverage` | `0.8` | `0.8` |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `groups` | `2` | `3` |
| `records` | `2` | `3` |
| `labeled` | `2` | `2` |
| `flagged_groups` | `0` | `2` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
labelgapmosaic [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

The counts describe declared label availability. They cannot establish annotation quality or show that a result generalizes beyond the supplied groups.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
