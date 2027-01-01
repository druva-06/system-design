package gateway

import (
	"fmt"

	"time"

	"github.com/druva-06/system-design/lld/payment-gateway/models"
	"github.com/druva-06/system-design/lld/payment-gateway/provider"
)

// NewPaymentGateway (Factory pattern) constructs the requested provider adapter,
// wraps it in StandardGateway for the fixed payment flow, and wraps it with the
// RetryGateway proxy for exponential-backoff retries on transient errors.
func NewPaymentGateway(gType models.GatewayType) (PaymentGateway, error) {
	var p provider.PaymentProvider

	switch gType {
	case models.Paytm:
		p = &provider.PaytmProvider{}
	case models.Razorpay:
		p = &provider.RazorpayProvider{}
	default:
		return nil, fmt.Errorf("unsupported gateway: %s", gType)
	}

	standard := &StandardGateway{provider: p}
	retryable := &RetryGateway{
		next:       standard,
		maxRetries: 2,
		baseDelay:  300 * time.Millisecond,
	}

	return retryable, nil
}
