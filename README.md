# sys-portfolio-500

Master catalog generator indexing all 500 repos across Phases 1–5 into a searchable JSON + Markdown site. A Python package for systems utilities, schedulers, and process management that runs locally, with a test suite designed to pass completely offline.

## Problem

Five hundred repositories need one discoverable index. This generator walks Day folders, extracts stack/keywords/descriptions from manifests and READMEs, and renders filtered catalogs.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Demo catalog:

```bash
sys-portfolio-500 --json
```

3. Index the real tree:

```bash
sys-portfolio-500 --root ./Repos --output ./site --json
```

## Architecture

Entries record name/day/phase/stack/keywords/description/paths; phases map day ranges 1–20 … 81–100. Filtering matches name/description/keywords plus stack/phase; rendering groups by phase into Markdown.

## Usage

```python
from sys_portfolio_500 import build_catalog, render_site

catalog = build_catalog("./Repos")
print(catalog["total"])
print(render_site(catalog)[:200])
```

CLI flags: `--root DIR`, `--query`, `--stack`, `--phase`, `--output DIR`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
