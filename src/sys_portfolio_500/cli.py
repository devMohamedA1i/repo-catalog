"""CLI for sys-portfolio-500."""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

from . import __version__
from .core import build_catalog, filter_catalog, render_site


def build_parser():
    p = argparse.ArgumentParser(
        prog="sys-portfolio-500", description="Portfolio catalog generator."
    )
    p.add_argument("--root", default=None, help="Repos root (demo tree if omitted)")
    p.add_argument("--query", default="")
    p.add_argument("--stack", default=None)
    p.add_argument("--phase", default=None)
    p.add_argument("--output", default=None, help="write index.md/catalog.json here")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def _demo_root():
    base = Path(tempfile.mkdtemp(prefix="portfolio-demo-"))
    day = base / "Day1" / "demo-tool"
    day.mkdir(parents=True)
    (day / "README.md").write_text("# demo-tool\n\nA demo tool for testing.\n")
    (day / "LICENSE").write_text("Apache-2.0\n")
    (day / "pyproject.toml").write_text('keywords = ["python", "demo"]\n')
    return base


def main(argv=None):
    args = build_parser().parse_args(argv)
    root = Path(args.root) if args.root else _demo_root()
    catalog = build_catalog(root)
    filtered = filter_catalog(catalog, query=args.query, stack=args.stack, phase=args.phase)
    if args.output:
        out = Path(args.output)
        out.mkdir(parents=True, exist_ok=True)
        (out / "catalog.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")
        (out / "index.md").write_text(render_site(catalog), encoding="utf-8")
    result = {
        "total": catalog["total"],
        "filtered": len(filtered),
        "names": [e["name"] for e in filtered],
    }
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
