# System Design

**Low-Level Design (LLD)**, **High-Level Design (HLD)**, **LLD Patterns**, and **HLD Patterns** repository.
Structured so a personal portfolio can consume it directly via `raw.githubusercontent.com` and the GitHub API.

## Directory Layout

```text
system-design/
├── GEMINI.md                     # Persistent rules & context for AI assistants
├── README.md                     # Repo overview + workflow + portfolio API guide
├── index.json                    # Auto-generated manifest for Portfolio Level 1
├── .github/workflows/
│   └── build-index.yml           # Auto-regenerates & commits index.json on push to main
├── scripts/
│   └── build_index.py            # Zero-dependency Python validator & index builder
├── _template/
│   ├── lld/                      # Starter template for Go LLD projects
│   └── hld/                      # Starter template for HLD design docs
├── lld/                          # Low-Level Design projects (Go)
├── hld/                          # High-Level Design docs
├── lld-patterns/                 # Low-Level Design pattern notes & examples
├── hld-patterns/                 # High-Level Design pattern notes & examples
└── _archive/                     # Scratch/learning/course notes (ignored by index.json)
```

## Quick Start: Adding a New Design

### New LLD (Go)

```bash
cp -r _template/lld lld/<slug>
```

1. Update `lld/<slug>/go.mod` module name and implement `main.go` + tests.
2. Fill in `lld/<slug>/meta.json` (`slug`, `title`, `summary`, `tags`, `difficulty`, `date`, `diagram`).
3. Add your diagram under `lld/<slug>/diagrams/` (e.g., `class-diagram.svg`).
4. Complete `lld/<slug>/README.md`.
5. Set `"published": true` when ready, then run `python3 scripts/build_index.py`.

### New HLD

```bash
cp -r _template/hld hld/<slug>
```

1. Fill in `hld/<slug>/meta.json`.
2. Add your diagram under `hld/<slug>/diagrams/` (e.g., `architecture.svg`).
3. Complete `hld/<slug>/README.md`.
4. Set `"published": true` when ready, then run `python3 scripts/build_index.py`.

### Validate & Build Index

```bash
python3 scripts/build_index.py --validate-only   # Check without modifying index.json
python3 scripts/build_index.py                   # Validate and regenerate index.json
```

Pushes to `main` touching `lld/**`, `hld/**`, `lld-patterns/**`, `hld-patterns/**`, or `scripts/build_index.py` also trigger [`.github/workflows/build-index.yml`](.github/workflows/build-index.yml) to regenerate `index.json` automatically.

## Portfolio Integration URLs

Replace `<owner>/<repo>` if forked (default: `druva-06/system-design`):

- **Level 1 (Listing / Cards):**
  `https://raw.githubusercontent.com/druva-06/system-design/main/index.json`
- **Level 2 (README detail page):**
  `https://raw.githubusercontent.com/druva-06/system-design/main/<path>/README.md`
- **Optional code browser (GitHub API):**
  `https://api.github.com/repos/druva-06/system-design/contents/<path>`
