# Project Title

## Problem Statement

Describe the system being designed, target users, and primary goals.

## Scale & Back-of-the-Envelope Estimates

- **Monthly Active Users (MAU)**:
- **Read / Write QPS**:
- **Storage Estimates (per day / 5 years)**:
- **Bandwidth Estimates**:

## API Design

```text
POST   /v1/resources
GET    /v1/resources/{id}
```

Document key request/response payloads, auth, pagination, and rate limiting.

## Data Model / Schema

Describe storage choices (SQL vs NoSQL, blob storage, cache keys) and primary tables/collections with indexes.

## High-Level Architecture

> Export your final diagram as SVG to `diagrams/architecture.svg` (and ensure the path matches `meta.json`'s `diagram` field).

```mermaid
flowchart LR
    Client["Client"] --> Gateway["API Gateway"]
    Gateway --> Service["Core Service"]
    Service --> DB[("Database")]
```

## Deep Dives

### Caching
- What is cached, TTL, eviction policy, and invalidation strategy.

### Sharding & Partitioning
- Partition key, hot-key mitigation, and rebalancing.

### Queues & Async Processing
- Message broker choice, idempotency, retries, and dead-letter queues.

### Fault Tolerance & Reliability
- Replication, failover, circuit breakers, and backpressure.

### Consistency Model
- Strong vs eventual consistency trade-offs across workflows.

## Monitoring & Observability

- Key metrics (latency p50/p95/p99, error rate, saturation, queue lag).
- Logging, distributed tracing, and alerting thresholds.

## Trade-offs & Alternatives

- Alternatives considered and why the chosen architecture fits best.
- Known limitations and future evolution paths.
