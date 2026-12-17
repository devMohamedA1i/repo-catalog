import json

from sys_portfolio_500 import build_catalog, filter_catalog, phase_for_day, render_site
from sys_portfolio_500.cli import main


def make_repo(root, day, name, keywords, stack="python"):
    repo = root / f"Day{day}" / name
    repo.mkdir(parents=True)
    (repo / "README.md").write_text(f"# {name}\n\nDoes {name} things well.\n")
    (repo / "LICENSE").write_text("Apache-2.0\n")
    if stack == "python":
        kw = ", ".join(f'"{k}"' for k in keywords)
        (repo / "pyproject.toml").write_text(f"keywords = [{kw}]\n")
    else:
        (repo / "package.json").write_text(json.dumps({"keywords": keywords}))
    return repo


def test_catalog_build_filter_render(tmp_path):
    make_repo(tmp_path, 1, "alpha-tool", ["python", "cli"])
    make_repo(tmp_path, 81, "geo-tool", ["python", "geospatial"])
    make_repo(tmp_path, 89, "sdk-tool", ["typescript", "sdk"], stack="ts")
    catalog = build_catalog(tmp_path)
    assert catalog["total"] == 3
    assert phase_for_day(81) == "Phase 5"
    assert [e["name"] for e in filter_catalog(catalog, query="geospatial")] == ["geo-tool"]
    assert [e["name"] for e in filter_catalog(catalog, stack="TypeScript")] == ["sdk-tool"]
    site = render_site(catalog)
    assert "Portfolio 500" in site and "geo-tool" in site


def test_cli(tmp_path, capsys):
    make_repo(tmp_path, 100, "omega-tool", ["python", "systems"])
    assert main(["--root", str(tmp_path), "--query", "systems", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["filtered"] == 1
