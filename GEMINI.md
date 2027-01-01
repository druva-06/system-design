# GEMINI.md — System Design Repository Rules

This file gives persistent context and guardrails to AI assistants working in this repository.

## 1. Repo Purpose & Two-Level Portfolio Contract

This repository stores **Low-Level Design (LLD)**, **High-Level Design (HLD)**, **LLD Patterns**, and **HLD Patterns** projects.
A personal portfolio consumes this repo via GitHub API / `raw.githubusercontent.com` at two levels:

- **Level 1 (Listing / Cards):** Reads the single auto-generated `index.json` at the repo root (`{ "generatedAt", "count", "items": [...] }`) to render title, summary, tags, category, difficulty, date, featured flag, and diagram preview. Only items with `"published": true` appear.
- **Level 2 (Detail Page):** Fetches `<path>/README.md`, assets under `<path>/diagrams/`, and (for LLD) source code files inside `<path>/`.

**Never break this contract.** Always validate with `python3 scripts/build_index.py --validate-only` or regenerate with `python3 scripts/build_index.py`.

## 2. Directory Structure & Naming Rules

```text
system-design/
├── GEMINI.md                     # These rules
├── README.md                     # Repo overview & portfolio API guide
├── index.json                    # Auto-generated — DO NOT edit manually
├── .github/workflows/
│   └── build-index.yml           # Auto-regenerates index.json on push to main
├── scripts/
│   └── build_index.py            # Validator & index builder (Python 3 stdlib)
├── _template/
│   ├── lld/                      # Starter template for LLD projects
│   └── hld/                      # Starter template for HLD projects
├── lld/<slug>/                   # Go LLD projects (category: "lld", own go.mod)
├── hld/<slug>/                   # HLD design docs (category: "hld")
├── lld-patterns/<slug>/          # Low-Level Design pattern notes (category: "lld-pattern")
├── hld-patterns/<slug>/          # High-Level Design pattern notes (category: "hld-pattern")
└── _archive/                     # Scratch, learning, or course notes (ignored by index.json)
```

Strict naming rules:
- Folder names under `lld/`, `hld/`, `lld-patterns/`, and `hld-patterns/` must be strict `kebab-case` (lowercase letters, digits, hyphens only — no spaces, no uppercase, no file extensions like `.go`).
- `meta.json`'s `slug` must match its parent folder name exactly.
- `meta.json`'s `category` must match its directory: `"lld"` for `lld/`, `"hld"` for `hld/`, `"lld-pattern"` for `lld-patterns/`, `"hld-pattern"` for `hld-patterns/`.
- `meta.json`'s `difficulty` must be one of `"easy"`, `"medium"`, or `"hard"`.
- `meta.json`'s `date` must be ISO `YYYY-MM-DD`.
- Every LLD project under `lld/<slug>/` must have its own `go.mod` and `main.go`.
- Scratch, tutorial, or experimental code goes in `_archive/` (ignored by `index.json`).
- **Never edit `index.json` manually** — always regenerate it via `python3 scripts/build_index.py`.

## 3. Mistake Detection & Guardrails

Proactively flag mistakes **before proceeding** whenever you notice any of the following:
- A new design placed in the wrong folder (e.g., an HLD doc inside `lld/`, or scratch/course notes outside `_archive/`).
- Bad folder naming (spaces, uppercase characters, `.go` in folder name, or `slug` mismatch with folder name).
- Missing or incomplete `meta.json` or `README.md`, invalid JSON, invalid enum values (`category`, `difficulty`), invalid date format, or missing referenced `diagram` file.
- An LLD project missing its own `go.mod` or `main.go`, or failing `go build ./...` / `go test ./...`.
- Template placeholder text (`replace-with-kebab-case-folder-name`, `Project Title`, `YYYY-MM-DD`, etc.) left inside `meta.json` or `README.md` when `"published": true`.
- Manual edits to `index.json` instead of regenerating it with `scripts/build_index.py`.

When flagging an issue, always state clearly:
1. **What is wrong**
2. **Why it affects the portfolio or repo**
3. **The exact files/places to fix**

## 4. Workflows

- **Create a new LLD:**
  1. `cp -r _template/lld lld/<slug>`
  2. Update `lld/<slug>/go.mod` module name, `lld/<slug>/meta.json` (set `slug`, `title`, `summary`, `tags`, `difficulty`, `date`, `diagram`), and `lld/<slug>/README.md`.
  3. Keep `"published": false` while drafting.
- **Create a new HLD:**
  1. `cp -r _template/hld hld/<slug>`
  2. Update `hld/<slug>/meta.json` and `hld/<slug>/README.md`.
  3. Keep `"published": false` while drafting.
- **Validate the repo (without changing `index.json`):**
  - Run `python3 scripts/build_index.py --validate-only`.
- **Publish a design:**
  1. Ensure `README.md` has no placeholders and the referenced `diagram` file exists under `diagrams/`.
  2. For LLD projects, verify `go build ./...` and `go test ./...` pass inside `lld/<slug>/`.
  3. Set `"published": true` in `meta.json`.
  4. Run `python3 scripts/build_index.py`.
- **Push changes:** Follow the Pre-Push Checklist below before committing and pushing.

## 5. Pre-Push Checklist

Whenever asked to commit or push:
1. For any completed or modified `lld/<slug>/` project, follow the `finalize-lld` skill (`.agents/skills/finalize-lld/SKILL.md`) to sync `README.md` with the actual code, calibrate `difficulty` from the finished code + requirements, and verify `meta.json`.
2. Run `python3 scripts/build_index.py` to validate all projects and update `index.json`.
3. Run `go build ./...` and `go test ./...` inside every modified `lld/<slug>/` folder that contains a `go.mod`.
4. Check for and report any warnings or errors (e.g., `"published": false` on a finished-looking project, leftover template placeholders, missing diagrams, or uncommitted `index.json` drift).
5. Fix or confirm any issues with the user before committing and pushing.
