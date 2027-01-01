# Payment Gateway

## Problem Statement

Design a unified **Payment Gateway** client library that allows an application to integrate with multiple payment providers (e.g., Paytm, Razorpay) through a single, consistent interface. Callers can initiate and process payments without being tightly coupled to any individual provider's implementation, validation rules, or retry mechanics.

## Purpose & Why This Design Exists

Applications rarely depend on a single payment provider forever — they add new gateways for better rates, regional coverage, or failover. Scattering provider-specific code across business logic makes onboarding a new gateway risky and hard to maintain. This design isolates provider differences behind clean abstractions and a reusable payment execution pipeline.

## Functional & Non-Functional Requirements

### Requirements
- **Multiple Providers:** Should support multiple providers (Paytm, Razorpay, etc.).
- **Extensibility:** We can easily add new gateways in future.
- **Standard Payment Flow:** There should be a standard payment flow, with required validations.
- **Error Handling & Retries:** Have an error handling & retries mechanism.

### Non-Functional Requirements
- **Extensibility (Open/Closed Principle):** New payment providers can be added by implementing `provider.PaymentProvider` and registering them in `gateway.NewPaymentGateway`.
- **Reliability & Fault Tolerance:** Transient provider failures are retried with exponential backoff while respecting context cancellation; non-retryable validation errors fail fast.
- **Maintainability:** Clear separation between the client facade, factory wiring, standard payment lifecycle, retry wrapper, and concrete providers.
- **Testability:** `PaymentProvider` and `PaymentGateway` interfaces allow easy mocking in unit tests.

## Core Entities & Relationships

- **`service.PaymentService`**: Client-facing entry point exposing `ExecutePayment(ctx, gType, req)`.
- **`gateway.PaymentGateway`**: Common interface implemented by `StandardGateway` and `RetryGateway`.
- **`gateway.StandardGateway`**: Executes the fixed payment lifecycle (`validate` → `Initate` → `Confirm`) and delegates provider calls to `PaymentProvider`.
- **`gateway.RetryGateway`**: Wraps a `PaymentGateway` to retry retryable `*models.PaymentError` failures using exponential backoff (`baseDelay * 2^attempt`).
- **`gateway.NewPaymentGateway`**: Factory function that selects the provider by `models.GatewayType` and wires `RetryGateway(StandardGateway(provider))`.
- **`provider.PaymentProvider`**: Strategy interface (`Initate`, `Confirm`) implemented by `PaytmProvider` and `RazorpayProvider`.
- **`models.PaymentRequest` / `models.PaymentResponse` / `models.GatewayType`**: Core request, response, and provider enum types.
- **`models.PaymentError` / `models.IsRetryable`**: Custom error carrying a `Retryable` flag checked via `errors.As`.

## Class Diagram

See [doc.md](doc.md) for the full set of interview-ready diagrams (Class Diagram, Sequence Diagram with retry/backoff flow, and Component Wiring Diagram).

```mermaid
classDiagram
    class PaymentService {
        +ExecutePayment(ctx, gType, req) PaymentResponse, error
    }
    class PaymentGateway {
        <<interface>>
        +ProcessPayment(ctx, req) PaymentResponse, error
    }
    class RetryGateway {
        -next PaymentGateway
        -maxRetries int
        -baseDelay time.Duration
        +ProcessPayment(ctx, req) PaymentResponse, error
    }
    class StandardGateway {
        -provider PaymentProvider
        +ProcessPayment(ctx, req) PaymentResponse, error
        -validate(req) error
    }
    class PaymentProvider {
        <<interface>>
        +Initate(ctx, req) string, error
        +Confirm(ctx, providerRefId) PaymentResponse, error
    }
    class PaytmProvider
    class RazorpayProvider

    PaymentService --> PaymentGateway : uses
    RetryGateway ..|> PaymentGateway
    RetryGateway --> PaymentGateway : wraps
    StandardGateway ..|> PaymentGateway
    StandardGateway --> PaymentProvider : delegates
    PaytmProvider ..|> PaymentProvider
    RazorpayProvider ..|> PaymentProvider
```

## Design Patterns Used

- **Factory Design Pattern** ([gateway/factory.go](gateway/factory.go)): `NewPaymentGateway` centralizes creation of the concrete `PaymentProvider`, wraps it in `StandardGateway`, and decorates it with `RetryGateway`.
- **Strategy Design Pattern** ([provider/provider.go](provider/provider.go), [provider/paytm.go](provider/paytm.go), [provider/razorpay.go](provider/razorpay.go)): `PaymentProvider` defines an interchangeable strategy interface so providers can be swapped or added without changing gateway logic.
- **Proxy Design Pattern** ([gateway/retry_decorator.go](gateway/retry_decorator.go)): `RetryGateway` wraps any `PaymentGateway` to add exponential-backoff retries, fail-fast checks, and context cancellation transparently.
- **Template Method Design Pattern** ([gateway/gateway.go](gateway/gateway.go)): `StandardGateway.ProcessPayment` enforces the fixed lifecycle (`validate` → `Initate` → `Confirm`) while delegating provider-specific execution steps to `PaymentProvider`.

## Code Structure & Walkthrough

```text
lld/payment-gateway/
├── go.mod
├── main.go                       # Demonstrates happy path, retries, and fail-fast validation
├── meta.json                     # Portfolio metadata
├── README.md                     # Documentation & requirements
├── doc.md                        # Interview diagrams (class, sequence, component wiring)
├── diagrams/
│   └── class-diagram.svg         # Generated UML class diagram (portfolio preview)
├── models/
│   ├── payment.go                # PaymentRequest, PaymentResponse, GatewayType
│   └── errors.go                 # PaymentError and IsRetryable helper
├── provider/
│   ├── provider.go               # PaymentProvider interface
│   ├── paytm.go                  # PaytmProvider (50% simulated retryable init failure)
│   └── razorpay.go               # RazorpayProvider (50% simulated retryable init failure)
├── gateway/
│   ├── gateway.go                # PaymentGateway interface & StandardGateway flow
│   ├── retry_decorator.go        # RetryGateway with exponential backoff
│   └── factory.go                # NewPaymentGateway factory & wiring
└── service/
    └── payment_service.go        # Client-facing PaymentService facade
```

**Execution Flow:**
1. Caller invokes `PaymentService.ExecutePayment(ctx, gType, req)`.
2. `gateway.NewPaymentGateway(gType)` instantiates the matching provider, wraps it in `StandardGateway`, and wraps that in `RetryGateway` (`maxRetries: 2`, `baseDelay: 300ms`).
3. `RetryGateway.ProcessPayment` calls `StandardGateway.ProcessPayment`.
4. `StandardGateway` validates `Amt > 0` and non-empty `TransactionId` (returning non-retryable `*models.PaymentError` on failure), calls `provider.Initate`, then calls `provider.Confirm` and sets `resp.TransactionId`.
5. On failure, `RetryGateway` checks `models.IsRetryable(err)`: non-retryable errors fail fast; retryable errors back off exponentially (`300ms`, `600ms`) while respecting `ctx.Done()`.

## Running Locally

```bash
cd lld/payment-gateway
go run .
go build ./...
go test ./...
```

*(Note: Both `PaytmProvider.Initate` and `RazorpayProvider.Initate` simulate a 50% transient failure rate using `rand.IntN(10) < 5`, so repeated runs demonstrate both immediate successes and exponential-backoff retries.)*

## Trade-offs & Extensions

- **Trade-offs:**
  - Providers are simulated in-memory with a 50/50 random failure on `Initate` to exercise retry behavior deterministically without external API keys.
  - `maxRetries` (`2`) and `baseDelay` (`300ms`) are configured directly inside `gateway.NewPaymentGateway` for simplicity rather than injected via options.
  - No unit tests (`*_test.go`) are included yet.
- **Possible Extensions:**
  - Add idempotency keys so retried `Initate` calls cannot double-charge.
  - Add jitter to exponential backoff and a circuit breaker decorator around `RetryGateway`.
  - Support automatic fallback/failover from one provider to another after retries exhaust.
  - Inject retry/config options and add unit tests with mock `PaymentProvider` implementations.
  - Clean up minor typos (`Initate` → `Initiate`, comment `"SUCESS"` → `"SUCCESS"`).
