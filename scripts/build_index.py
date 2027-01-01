#!/usr/bin/env python3
"""Validate system-design projects and build the root index.json manifest.

Zero-dependency Python 3 stdlib script.

Usage:
    python3 scripts/build_index.py
    python3 scripts/build_index.py --validate-only
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
INDEX_PATH = REPO_ROOT / "index.json"

SCAN_DIRS: tuple[str, ...] = ("lld", "hld", "lld-patterns", "hld-patterns")
VALID_CATEGORIES: frozenset[str] = frozenset({"lld", "hld", "lld-pattern", "hld-pattern"})
EXPECTED_CATEGORY_BY_DIR: dict[str, str] = {
    "lld": "lld",
    "hld": "hld",
    "lld-patterns": "lld-pattern",
    "hld-patterns": "hld-pattern",
}
VALID_DIFFICULTIES: frozenset[str] = frozenset({"easy", "medium", "hard"})
KEBAB_CASE_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

REQUIRED_FIELDS: tuple[str, ...] = (
    "slug",
    "title",
    "category",
    "summary",
    "tags",
    "difficulty",
    "date",
    "featured",
    "diagram",
    "published",
)

PLACEHOLDER_MARKERS: tuple[str, ...] = (
    "replace-with-kebab-case-folder-name",
    "Project Title",
    "1-2 sentence summary shown on the portfolio Level 1 card.",
    "YYYY-MM-DD",
)


def rel_path(path: Path) -> str:
    return path.relative_to(REPO_ROOT).as_posix()


def validate_date(value: Any) -> str | None:
    if not isinstance(value, str):
        return f"must be a string in YYYY-MM-DD format, got {type(value).__name__}"
    if not ISO_DATE_RE.match(value):
        return f"must match YYYY-MM-DD format, got {value!r}"
    try:
        date.fromisoformat(value)
    except ValueError as exc:
        return f"is not a valid calendar date ({exc})"
    return None


def validate_project(
    scan_dir: str,
    project_dir: Path,
    errors: list[str],
    warnings: list[str],
) -> dict[str, Any] | None:
    folder_name = project_dir.name
    meta_path = project_dir / "meta.json"
    meta_rel = rel_path(meta_path)
    readme_path = project_dir / "README.md"
    readme_rel = rel_path(readme_path)

    if not KEBAB_CASE_RE.match(folder_name):
        errors.append(
            f"{rel_path(project_dir)}: invalid folder name {folder_name!r} "
            "(must be strict kebab-case: lowercase letters, digits, and hyphens only, no spaces or extensions)"
        )

    if not meta_path.is_file():
        errors.append(f"{rel_path(project_dir)}: missing required file meta.json")
        return None

    try:
        data = json.loads(meta_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"{meta_rel}: invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}")
        return None
    except OSError as exc:
        errors.append(f"{meta_rel}: could not read file: {exc}")
        return None

    if not isinstance(data, dict):
        errors.append(f"{meta_rel}: root value must be a JSON object")
        return None

    project_has_error = False

    def err(field: str, msg: str) -> None:
        nonlocal project_has_error
        project_has_error = True
        errors.append(f"{meta_rel} [{field}]: {msg}")

    for field in REQUIRED_FIELDS:
        if field not in data:
            err(field, "missing required field")

    slug = data.get("slug")
    if "slug" in data:
        if not isinstance(slug, str) or not slug.strip():
            err("slug", "must be a non-empty string")
        elif not KEBAB_CASE_RE.match(slug):
            err("slug", f"must be strict kebab-case, got {slug!r}")
        elif slug != folder_name:
            err("slug", f"must match folder name {folder_name!r}, got {slug!r}")

    title = data.get("title")
    if "title" in data and (not isinstance(title, str) or not title.strip()):
        err("title", "must be a non-empty string")

    category = data.get("category")
    if "category" in data:
        if not isinstance(category, str) or category not in VALID_CATEGORIES:
            err("category", f"must be one of {sorted(VALID_CATEGORIES)}, got {category!r}")
        else:
            expected_cat = EXPECTED_CATEGORY_BY_DIR[scan_dir]
            if category != expected_cat:
                err(
                    "category",
                    f"expected {expected_cat!r} for projects inside '{scan_dir}/', got {category!r}",
                )

    summary = data.get("summary")
    if "summary" in data and (not isinstance(summary, str) or not summary.strip()):
        err("summary", "must be a non-empty string")

    tags = data.get("tags")
    if "tags" in data:
        if not isinstance(tags, list) or not all(isinstance(t, str) and t.strip() for t in tags):
            err("tags", "must be an array of non-empty strings")

    difficulty = data.get("difficulty")
    if "difficulty" in data:
        if not isinstance(difficulty, str) or difficulty not in VALID_DIFFICULTIES:
            err("difficulty", f"must be one of {sorted(VALID_DIFFICULTIES)}, got {difficulty!r}")

    if "date" in data:
        date_err = validate_date(data.get("date"))
        if date_err:
            err("date", date_err)

    featured = data.get("featured")
    if "featured" in data and not isinstance(featured, bool):
        err("featured", f"must be a boolean, got {type(featured).__name__}")

    published = data.get("published")
    if "published" in data and not isinstance(published, bool):
        err("published", f"must be a boolean, got {type(published).__name__}")

    diagram = data.get("diagram")
    if "diagram" in data:
        if not isinstance(diagram, str):
            err("diagram", f"must be a string path (or empty string), got {type(diagram).__name__}")
        elif diagram.strip():
            diagram_path = REPO_ROOT / diagram
            if published is True and not diagram_path.is_file():
                err("diagram", f"referenced diagram file does not exist: {diagram!r}")
            elif published is not True and not diagram_path.is_file():
                warnings.append(f"{meta_rel} [diagram]: diagram file not found yet (draft): {diagram!r}")

    if not readme_path.is_file():
        project_has_error = True
        errors.append(f"{rel_path(project_dir)}: missing required file README.md")

    if published is True:
        for field in ("slug", "title", "summary", "date", "diagram"):
            val = data.get(field)
            if isinstance(val, str):
                for marker in PLACEHOLDER_MARKERS:
                    if marker in val:
                        warnings.append(
                            f"{meta_rel} [{field}]: contains template placeholder {marker!r} while published=true"
                        )

    if project_has_error or published is not True:
        return None

    project_rel = rel_path(project_dir)
    return {
        "slug": data["slug"],
        "title": data["title"],
        "category": data["category"],
        "summary": data["summary"],
        "tags": data["tags"],
        "difficulty": data["difficulty"],
        "date": data["date"],
        "featured": data["featured"],
        "diagram": data["diagram"],
        "published": data["published"],
        "path": project_rel,
        "readmePath": readme_rel,
    }


def collect_projects() -> tuple[list[dict[str, Any]], list[str], list[str], int]:
    items: list[dict[str, Any]] = []
    errors: list[str] = []
    warnings: list[str] = []
    total_scanned = 0

    for scan_dir in SCAN_DIRS:
        base_path = REPO_ROOT / scan_dir
        if not base_path.is_dir():
            continue

        for entry in sorted(base_path.iterdir()):
            if not entry.is_dir():
                continue
            if entry.name.startswith(".") or entry.name.startswith("_"):
                continue

            total_scanned += 1
            item = validate_project(scan_dir, entry, errors, warnings)
            if item is not None:
                items.append(item)

    # Sort by date descending, then slug ascending for deterministic ordering.
    items.sort(key=lambda x: x["slug"])
    items.sort(key=lambda x: x["date"], reverse=True)
    return items, errors, warnings, total_scanned


def load_existing_generated_at() -> str | None:
    if not INDEX_PATH.is_file():
        return None
    try:
        existing = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        if isinstance(existing, dict) and isinstance(existing.get("generatedAt"), str):
            return existing["generatedAt"]
    except (json.JSONDecodeError, OSError):
        return None
    return None


def items_unchanged(new_items: list[dict[str, Any]]) -> bool:
    if not INDEX_PATH.is_file():
        return False
    try:
        existing = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        return (
            isinstance(existing, dict)
            and existing.get("count") == len(new_items)
            and existing.get("items") == new_items
        )
    except (json.JSONDecodeError, OSError):
        return False


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate system-design projects and regenerate index.json."
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Validate all projects without writing index.json.",
    )
    args = parser.parse_args()

    items, errors, warnings, total_scanned = collect_projects()

    for warning in warnings:
        print(f"WARNING: {warning}", file=sys.stderr)

    if errors:
        print(f"Validation failed with {len(errors)} error(s):", file=sys.stderr)
        for error in errors:
            print(f"  ERROR: {error}", file=sys.stderr)
        return 1

    if args.validate_only:
        print(
            f"Validation passed ({total_scanned} project(s) scanned, "
            f"{len(items)} published, {len(warnings)} warning(s))."
        )
        return 0

    if items_unchanged(items):
        generated_at = load_existing_generated_at() or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    else:
        generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

    payload = {
        "generatedAt": generated_at,
        "count": len(items),
        "items": items,
    }
    INDEX_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        f"Updated index.json ({total_scanned} project(s) scanned, "
        f"{len(items)} published, {len(warnings)} warning(s))."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
