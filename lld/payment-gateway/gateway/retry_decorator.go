package gateway

import (
	"context"
	"fmt"
	"time"

	"github.com/druva-06/system-design/lld/payment-gateway/models"
)

// RetryGateway (Proxy pattern) wraps a PaymentGateway and retries
// retryable failures using exponential backoff: baseDelay * 2^attempt.
type RetryGateway struct {
	next       PaymentGateway
	maxRetries int
	baseDelay  time.Duration
}

// ProcessPayment invokes the wrapped gateway up to maxRetries+1 total attempts,
// failing fast on non-retryable errors or context cancellation.
func (r *RetryGateway) ProcessPayment(ctx context.Context, req models.PaymentRequest) (models.PaymentResponse, error) {
	var resp models.PaymentResponse
	var err error

	for attempt := 0; attempt <= r.maxRetries; attempt++ {
		resp, err = r.next.ProcessPayment(ctx, req)
		if err == nil {
			return resp, nil
		}

		// Fail fast on non-retryable errors (e.g., validation failures)
		if !models.IsRetryable(err) {
			return resp, err
		}

		if attempt < r.maxRetries {
			delay := r.baseDelay * time.Duration(1<<attempt) // Exponential backoff
			fmt.Printf("Attempt %d failed (%v). Retrying in %v...\n", attempt+1, err, delay)

			select {
			case <-time.After(delay):
			case <-ctx.Done():
				return resp, ctx.Err()
			}
		}
	}

	return resp, fmt.Errorf("payment failed after %d retries: %w", r.maxRetries, err)
}
