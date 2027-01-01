---
name: new-lld
description: >-
  Use this skill when the user wants to initialize, scaffold, or start a new Low-Level Design (LLD) problem inside this repository (e.g., "new LLD", "init LLD", "start a new LLD problem", "create LLD for <topic>"). Interactively gathers only the essential details, applies repository defaults for the rest, scaffolds lld/<slug>/ from _template/lld/, and validates the setup.
---

# Initialize a New LLD Problem

This skill scaffolds a new Low-Level Design (LLD) project under `lld/<slug>/` following all rules in `GEMINI.md`.

## Step 1: Gather Missing Details

Check what the user already provided in their message. **Only ask for what is missing** — keep questions concise and batched in one turn.

Ask for:
1. **Title** (e.g., `Payment Gateway`, `Parking Lot`) — derive the `kebab-case` `slug` automatically unless the user specifies one.
2. **Summary** — 1–2 sentences shown on the portfolio Level 1 card.
3. **Requirements** — as text, bullet points, or an uploaded image. Record them accurately in `README.md` so there are no clashes with invented requirements.
4. **Design Patterns used** — e.g., `Strategy`, `Factory`, `Observer`, `State`, `Decorator`, or `None yet`.
5. **Tech / Language** — default to `Go` if the user wants the standard template.

Do **not** ask for or finalize `difficulty` at initialization; it is evaluated later from the completed code and requirements (see Publish-Time Difficulty Calibration below).

## Step 2: Apply Defaults Automatically

Do **not** ask the user for these fields; fill them in automatically:

| Field | Default Value |
| --- | --- |
| `slug` | Strict `kebab-case` version of `title` (lowercase, digits, hyphens only — no spaces or extensions) |
| `category` | `"lld"` |
| `tags` | `[<language>, ...<patterns>]` (trimmed, deduplicated) |
| `difficulty` | Temporary draft placeholder `"medium"` (required by `scripts/build_index.py`); finalize at publish time based on the complete code and requirements |
| `date` | Current local date in ISO `YYYY-MM-DD` format |
| `featured` | `false` |
| `diagram` | `"lld/<slug>/diagrams/class-diagram.svg"` |
| `published` | `false` (keep as draft while building) |
| `go.mod` module | `github.com/druva-06/system-design/lld/<slug>` |

### Publish-Time Difficulty Calibration (FAANG / Top Product Companies)

Do **not** lock `difficulty` during initial scaffolding. Once the code, tests, and requirements are complete (before setting `"published": true`), review the actual implementation and assign `difficulty` against top product-based / FAANG-tier (e.g., Meta, Google, Amazon) LLD interview standards:

- **`easy`**: Single-component problem with straightforward entities, minimal state transitions, and little/no concurrency (e.g., Tic-Tac-Toe, Snake & Ladder, Basic Logger, Stack Overflow schema basics).
- **`medium`**: Multi-entity design combining multiple design patterns, pluggable strategies/extensibility, or moderate state and concurrency control (e.g., Parking Lot, Elevator System, Splitwise, Vending Machine, Rate Limiter, LRU Cache).
- **`hard`**: Complex multi-workflow system involving strict concurrency/locking, idempotency, transactional guarantees, failure recovery/retries, or intricate rule engines commonly asked for senior-level loops (e.g., Payment Gateway, Order Matching Engine / Stock Exchange, Ticket Booking with seat-lock timeouts, Distributed Task Scheduler, Ride-Sharing Dispatch).

## Step 3: Scaffold Safely

1. Verify `lld/<slug>/` does **not** already exist.
   - If it already exists, stop and ask the user whether to update specific files (`meta.json`, `go.mod`, `README.md`) or pick a different slug. Never overwrite existing code silently.
2. Copy the template:
   ```bash
   cp -r _template/lld lld/<slug>
   ```
3. Update `lld/<slug>/meta.json` with the gathered values and defaults.
4. Update `lld/<slug>/go.mod` so the module line is:
   ```go
   module github.com/druva-06/system-design/lld/<slug>
   ```
   (Keep the Go version from `_template/lld/go.mod`.)
5. Update `lld/<slug>/README.md`:
   - Replace `# Project Title` with `# <title>`.
   - Put the provided `summary` under `## Problem Statement` as a starting point.
   - If the user provided a requirements image, **read and transcribe it into clear text** — do **not** copy or embed the pasted image file in the repository.
   - Record the user's exact requirements cleanly under `## Functional & Non-Functional Requirements` — avoid inventing conflicting requirements.
   - Pre-populate `## Design Patterns Used` with bullet items for each pattern the user listed.
   - Leave the remaining structured sections intact for the user to flesh out.

## Step 4: Verify

Run both checks:
1. Validate the repo without modifying `index.json`:
   ```bash
   python3 scripts/build_index.py --validate-only
   ```
   (A draft warning saying `diagrams/class-diagram.svg` is not found yet is expected while `published` is `false`.)
2. Verify the new Go module builds:
   ```bash
   go build ./...
   ```
   inside `lld/<slug>/`.

## Step 5: Summarize Next Steps

Reply concisely with:
- Clickable links to the created `meta.json`, `go.mod`, `main.go`, and `README.md`.
- A short summary of the defaults applied (`date`, `tags`, `published: false`, temporary draft `difficulty: "medium"` to be finalized once code + requirements are complete).
- Reminder of what remains to publish:
  1. Implement solution + `*_test.go` tests and run `go test ./...`.
  2. Export the class diagram to `lld/<slug>/diagrams/class-diagram.svg`.
  3. Finish `README.md`, set `"published": true` in `meta.json`, and run `python3 scripts/build_index.py`.
