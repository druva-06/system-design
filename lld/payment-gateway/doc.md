# Payment Gateway — Interview Diagrams

Visual reference derived directly from the Go implementation in `lld/payment-gateway/`.

## 1. Class Diagram

```mermaid
classDiagram
    class PaymentService {
        +ExecutePayment(ctx, gType, req) PaymentResponse, error
    }

    class GatewayFactory {
        <<function: gateway.NewPaymentGateway>>
        +NewPaymentGateway(gType) PaymentGateway, error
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

    class PaytmProvider {
        +Initate(ctx, req) string, error
        +Confirm(ctx, providerRefId) PaymentResponse, error
    }

    class RazorpayProvider {
        +Initate(ctx, req) string, error
        +Confirm(ctx, providerRefId) PaymentResponse, error
    }

    class PaymentRequest {
        +TransactionId string
        +Sender string
        +Receiver string
        +Amt float64
        +Currency string
    }

    class PaymentResponse {
        +TransactionId string
        +ProviderRefId string
        +Status string
    }

    class PaymentError {
        +Code string
        +Message string
        +Retryable bool
        +Error() string
    }

    class GatewayType {
        <<enum>>
        PAYTM
        RAZORPAY
    }

    PaymentService --> GatewayFactory : calls
    GatewayFactory --> RetryGateway : constructs & returns
    GatewayFactory --> StandardGateway : wires
    GatewayFactory --> PaymentProvider : selects by GatewayType
    RetryGateway ..|> PaymentGateway : implements
    RetryGateway --> PaymentGateway : wraps (next)
    StandardGateway ..|> PaymentGateway : implements
    StandardGateway --> PaymentProvider : delegates to
    PaytmProvider ..|> PaymentProvider : implements
    RazorpayProvider ..|> PaymentProvider : implements
    PaymentGateway ..> PaymentRequest : accepts
    PaymentGateway ..> PaymentResponse : returns
    PaymentGateway ..> PaymentError : returns on failure
    GatewayFactory ..> GatewayType : switches on
```

- **Open/Closed extensibility:** Adding a new provider only requires implementing `PaymentProvider` (`Initate` + `Confirm`) and adding a case in `gateway.NewPaymentGateway`.
- **Clean layering:** `PaymentService` talks only to `PaymentGateway`; `StandardGateway` owns the fixed payment lifecycle; `RetryGateway` isolates retry/backoff behavior from both.
- **Typed error contract:** `PaymentError` carries `Retryable`, unwrapped via `errors.As` inside `models.IsRetryable` so the retry proxy distinguishes transient vs terminal failures.

## 2. Sequence Diagram — Payment Execution & Retry Flow

```mermaid
sequenceDiagram
    actor Client
    participant Svc as PaymentService
    participant Factory as NewPaymentGateway
    participant Retry as RetryGateway
    participant Std as StandardGateway
    participant Prov as PaymentProvider

    Client->>Svc: ExecutePayment(ctx, gType, req)
    Svc->>Factory: NewPaymentGateway(gType)
    Factory-->>Svc: RetryGateway(StandardGateway(provider))

    Svc->>Retry: ProcessPayment(ctx, req)

    loop attempt = 0..maxRetries (2)
        Retry->>Std: ProcessPayment(ctx, req)
        Std->>Std: validate(req)
        alt Validation fails (e.g., Amt <= 0)
            Std-->>Retry: FAILED, PaymentError(Retryable=false)
            Retry-->>Svc: Fail fast (no retry)
        else Validation succeeds
            Std->>Prov: Initate(ctx, req)
            alt Provider returns retryable error (50% simulated)
                Prov-->>Std: "", PaymentError(Retryable=true)
                Std-->>Retry: FAILED, err
                alt attempt < maxRetries
                    Retry->>Retry: Wait baseDelay * 2^attempt (300ms, 600ms) or ctx.Done()
                else retries exhausted
                    Retry-->>Svc: FAILED, wrapped error
                end
            else Provider initiates successfully
                Prov-->>Std: providerRefId, nil
                Std->>Prov: Confirm(ctx, providerRefId)
                Prov-->>Std: PaymentResponse(SUCCESS), nil
                Std-->>Retry: PaymentResponse(SUCCESS), nil
                Retry-->>Svc: PaymentResponse(SUCCESS), nil
            end
        end
    end

    Svc-->>Client: PaymentResponse, error
```

- **Fail-fast validation:** Invalid requests (`Amt <= 0` or empty `TransactionId`) return non-retryable `*models.PaymentError`, so `RetryGateway` exits immediately on attempt 1.
- **Exponential backoff with cancellation:** Retryable provider failures wait `300ms`, then `600ms` (up to `maxRetries = 2`), respecting `ctx.Done()` during backoff.

## 3. Component Wiring Diagram

```mermaid
flowchart LR
    Main["main.go / Client"] --> Svc["service.PaymentService"]
    Svc --> Factory["gateway.NewPaymentGateway(gType)"]
    Factory --> Retry["gateway.RetryGateway\n(Proxy)"]
    Retry --> Std["gateway.StandardGateway\n(Template Method)"]
    Std --> Prov["provider.PaymentProvider\n(Strategy)"]
    Prov --> Paytm["provider.PaytmProvider"]
    Prov --> Razorpay["provider.RazorpayProvider"]
```

- **Single composition root:** `gateway.NewPaymentGateway` encapsulates provider selection and proxy wrapping so callers never construct concrete providers or retry proxies directly.
- **Extensible wrapper layer:** Additional cross-cutting concerns (logging, circuit breaker, metrics) can be introduced in the factory without modifying provider adapters.
