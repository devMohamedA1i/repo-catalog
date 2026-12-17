"""Master catalog generator indexing all 500 repos across Phases 1-5 into a searchable site."""

from __future__ import annotations

import json
import re
from pathlib import Path

_PHASES = [
    (1, 20, "Foundation"),
    (21, 40, "Expansion"),
    (41, 60, "Phase 3"),
    (61, 80, "Phase 4"),
    (81, 100, "Phase 5"),
]


def phase_for_day(day):
    for start, end, name in _PHASES:
        if start <= day <= end:
            return name
    return "Unknown"


def _read_keywords(manifest_path):
    text = Path(manifest_path).read_text(encoding="utf-8", errors="ignore")
    match = re.search(r'"keywords"\s*:\s*\[([^\]]*)\]', text)
    if match:
        return re.findall(r'"([^"]+)"', match.group(1))
    match = re.search(r"keywords\s*=\s*\[([^\]]*)\]", text)
    if match:
        return re.findall(r'"([^"]+)"', match.group(1))
    return []


def _read_description(readme_path):
    if not Path(readme_path).exists():
        return ""
    for line in Path(readme_path).read_text(encoding="utf-8", errors="ignore").splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            return stripped
    return ""


def build_catalog(repos_root):
    root = Path(repos_root)
    entries = []
    errors = []
    for day_dir in sorted(root.glob("Day*"), key=lambda p: int(p.name[3:])):
        match = re.fullmatch(r"Day(\d+)", day_dir.name)
        if not match:
            continue
        day = int(match.group(1))
        for repo_dir in sorted(day_dir.iterdir()):
            if not repo_dir.is_dir():
                continue
            manifest = repo_dir / "pyproject.toml"
            if not manifest.exists():
                manifest = repo_dir / "package.json"
            keywords = _read_keywords(manifest) if manifest.exists() else []
            stack = "TypeScript" if (repo_dir / "package.json").exists() else "Python"
            entries.append(
                {
                    "name": repo_dir.name,
                    "day": day,
                    "phase": phase_for_day(day),
                    "stack": stack,
                    "keywords": keywords,
                    "description": _read_description(repo_dir / "README.md"),
                    "path": f"Day{day}/{repo_dir.name}",
                    "has_readme": (repo_dir / "README.md").exists(),
                    "has_license": (repo_dir / "LICENSE").exists(),
                }
            )
    entries.sort(key=lambda e: (e["day"], e["name"]))
    return {"total": len(entries), "entries": entries, "errors": errors}


def filter_catalog(catalog, query="", stack=None, phase=None):
    needle = str(query).lower()
    out = []
    for entry in catalog.get("entries", []):
        haystack = (
            entry["name"] + " " + entry["description"] + " " + " ".join(entry["keywords"])
        ).lower()
        if needle and needle not in haystack:
            continue
        if stack and entry["stack"].lower() != str(stack).lower():
            continue
        if phase and entry["phase"] != phase:
            continue
        out.append(entry)
    return out


def render_site(catalog, title="Portfolio 500"):
    lines = [f"# {title}", "", f"Total repositories: {catalog['total']}", ""]
    phases = {}
    for entry in catalog["entries"]:
        phases.setdefault(entry["phase"], []).append(entry)
    for phase in ["Foundation", "Expansion", "Phase 3", "Phase 4", "Phase 5", "Unknown"]:
        items = phases.get(phase, [])
        if not items:
            continue
        lines.append(f"## {phase} ({len(items)})")
        lines.append("")
        for entry in items:
            kws = ", ".join(entry["keywords"][:4])
            lines.append(
                f"- **{entry['name']}** (Day {entry['day']}, {entry['stack']}) — "
                f"{entry['description']} _{kws}_"
            )
        lines.append("")
    return "\n".join(lines)


def write_catalog_files(repos_root, output_dir):
    catalog = build_catalog(repos_root)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "catalog.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    (out / "index.md").write_text(render_site(catalog), encoding="utf-8")
    return catalog
