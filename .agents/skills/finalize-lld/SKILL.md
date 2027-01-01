---
name: finalize-lld
description: >-
  Use this skill when the user finishes coding an LLD project or is ready to commit/push (e.g., "finalize LLD", "publish LLD", "update README before push", "ready to commit", "prepare to push"). Inspects the completed code and requirements, generates doc.md with interview-ready diagrams, updates README.md to match the actual implementation, calibrates difficulty against FAANG/top-product-company standards, validates builds/tests, updates index.json, and prepares the repo for commit/push.
---

# Finalize an LLD Project (Pre-Commit / Pre-Push)

This skill runs **after** the code is complete and **before** committing or pushing, keeping `doc.md`, `README.md`, `meta.json`, and `index.json` strictly in sync with the actual implementation.

## Step 1: Identify Target Project(s)

- Check which `lld/<slug>/` folder(s) the user named or modified (e.g., via `git status`).
- Read all source files (`*.go`, `go.mod`), `meta.json`, and `README.md` inside each target folder.

## Step 2: Verify Code & Tests

Inside each target `lld/<slug>/`:
```bash
go build ./...
go test ./...
```
If either fails, report the exact errors and fix or confirm with the user before updating metadata or committing.

## Step 3: Generate / Update `doc.md` (Interview Diagrams)

Create or update `lld/<slug>/doc.md` with accurate Mermaid diagrams generated directly from the completed code and requirements. Include the diagrams commonly expected in LLD interviews (skip any diagram that doesn't add value for the problem):

- **Class Diagram (`classDiagram`)** — required. Include all core interfaces, structs, key fields, method signatures, and exact relationships (`..|>`, `-->`, `*--`, `o--`).
- **Sequence Diagram (`sequenceDiagram`)** — include for multi-step request/execution flows (e.g., happy path, validation failure, retry/error handling).
- **State Diagram (`stateDiagram-v2`)** — include when entities have meaningful lifecycle states or transitions (e.g., Payment, Order, Booking, Elevator).
- **Entity-Relationship Diagram (`erDiagram`)** — include when modeling persistent or relational entities and cardinalities.
- **Component / Flowchart (`flowchart LR` / `TD`)** — optional, useful when illustrating module boundaries, factory wiring, or proxy/strategy chains.

Under each diagram, add a concise 2–3 bullet explanation covering the key interactions and design reasoning. Ensure all Mermaid labels with special characters (parentheses, brackets) are properly quoted so they render cleanly.

## Step 4: Update `README.md` from the Actual Code

Update `lld/<slug>/README.md` so every section reflects the real implementation — **never invent requirements or alter the user's recorded requirements**:

- **Problem Statement & Requirements:** Preserve the user's exact requirements (and embedded requirements image if present). Flag any unimplemented requirement clearly instead of silently dropping it.
- **Core Entities & Relationships:** Match the actual structs, interfaces, and relationships in the code.
- **Class Diagram (Mermaid) & SVG Export:** Regenerate/update the Mermaid diagram from the real types and method signatures, link to `[doc.md](doc.md)` for the full set of interview diagrams, and generate a clean vector SVG at `lld/<slug>/diagrams/class-diagram.svg` (matching `meta.json`'s `diagram` path) directly from the code / `doc.md`.
- **Design Patterns Used:** Tie each pattern to the exact file(s) and type(s) implementing it.
- **Code Structure & Walkthrough:** Update the directory tree to list real files (including `doc.md`) and write a concise end-to-end execution walkthrough.
- **Running Locally & Trade-offs:** Ensure commands match the actual project and note concrete trade-offs or extensions based on the implementation.

## Step 5: Calibrate `difficulty` & Update `meta.json`

Using the **completed code + requirements**, assign `difficulty` against top product-based / FAANG-tier (e.g., Meta, Google, Amazon) LLD interview standards:

- **`easy`**: Single-component problem with straightforward entities, minimal state transitions, and little/no concurrency.
- **`medium`**: Multi-entity design combining multiple design patterns, pluggable strategies/extensibility, or moderate state and concurrency control.
- **`hard`**: Complex multi-workflow system involving strict concurrency/locking, idempotency, transactional guarantees, failure recovery/retries, or intricate rule engines commonly asked at senior-level loops.

Update `lld/<slug>/meta.json`:
- Set `difficulty` (`"easy"`, `"medium"`, or `"hard"`).
- Ensure `tags` reflect the language and patterns actually implemented in code.
- Ensure `summary` accurately describes the finished implementation (1–2 sentences).
- Check `diagram`: ensure the generated SVG file (e.g., `diagrams/class-diagram.svg`) exists and matches `meta.json`'s `diagram` path before setting `"published": true`.
- Confirm with the user whether to set `"published": true` if it is still `false`.

## Step 6: Validate & Regenerate `index.json`

Run from the repository root:
```bash
python3 scripts/build_index.py
```
(Or `python3 scripts/build_index.py --validate-only` if there are unresolved errors.)

## Step 7: Pre-Push Report

Report concisely:
1. Summary of updates made to `doc.md`, `README.md`, and `meta.json` (list which interview diagrams were generated).
2. Chosen `difficulty` with a 1–2 line rationale based on the completed code and requirements.
3. Build/test and `build_index.py` results (including any missing diagram or draft warnings).
4. Ask for confirmation before running `git add` / `git commit` / `git push` (if not already explicitly requested).
