# Project Title

## Problem Statement

Describe the problem you are designing in a concise paragraph.

## Functional & Non-Functional Requirements

### Functional Requirements
- Requirement 1
- Requirement 2

### Non-Functional Requirements
- Concurrency / thread safety
- Extensibility / maintainability
- Performance expectations

## Core Entities & Relationships

- **EntityA**: Responsibility and key fields
- **EntityB**: Responsibility and key fields
- Relationship summary (1:1, 1:N, M:N)

## Class Diagram

> Export your final diagram as SVG to `diagrams/class-diagram.svg` (and ensure the path matches `meta.json`'s `diagram` field).

```mermaid
classDiagram
    class Service {
        +Execute() error
    }
    class Entity {
        +ID string
    }
    Service --> Entity : manages
```

## Design Patterns Used

- **Pattern Name**: Why it was chosen and where it is applied.

## Code Structure & Walkthrough

```text
.
├── go.mod
├── main.go
└── diagrams/
    └── class-diagram.svg
```

Summarize how control flows through the main components.

## Running Locally

```bash
go run .
go test ./...
```

## Trade-offs & Extensions

- Key design trade-offs made for simplicity or clarity.
- Ideas for extending this design (persistence, concurrency improvements, new strategies).
