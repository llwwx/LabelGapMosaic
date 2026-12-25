# LabelGapMosaic

**Find underlabelled groups and missing feature-label combinations.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Why

Aggregate label coverage by explicit strata with expected groups and minimum coverage. Unlike a global missing-value check, it exposes structurally absent groups.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
labelgapmosaic examples/clean.json
labelgapmosaic examples/flagged.json --json
```

Or run without installing: `python labelgapmosaic.py examples/clean.json`.

## Input contract

records: group string, labeled boolean; expected_groups list; min_coverage [0,1]. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from labelgapmosaic import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
groups: 2
records: 2
labeled: 2
flagged_groups: 0
exit: 0
```
### Flagged fixture

```text
groups: 3
records: 3
labeled: 2
flagged_groups: 2
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Counts declared annotation availability, not adequacy of label quality or statistical generalization.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
