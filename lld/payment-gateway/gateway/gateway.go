package gateway

import (
	"context"

	"github.com/druva-06/system-design/lld/payment-gateway/models"
	"github.com/druva-06/system-design/lld/payment-gateway/provider"
)

// PaymentGateway is the common interface exposed by both StandardGateway and proxies (e.g., RetryGateway).
type PaymentGateway interface {
	ProcessPayment(ctx context.Context, req models.PaymentRequest) (models.PaymentResponse, error)
}

// StandardGateway enforces the standard payment workflow (Template Method pattern):
// validate -> initiate -> confirm, delegating provider-specific calls to PaymentProvider.
type StandardGateway struct {
	provider provider.PaymentProvider
}

// ProcessPayment executes the fixed lifecycle steps for every payment request.
func (g *StandardGateway) ProcessPayment(ctx context.Context, req models.PaymentRequest) (models.PaymentResponse, error) {
	// Step 1: Validate request locally before calling the external provider.
	if err := g.validate(req); err != nil {
		return models.PaymentResponse{TransactionId: req.TransactionId, Status: "FAILED"}, err
	}

	// Step 2: Initiate payment with the selected provider.
	refId, err := g.provider.Initate(ctx, req)
	if err != nil {
		return models.PaymentResponse{TransactionId: req.TransactionId, Status: "FAILED"}, err
	}

	// Step 3: Confirm payment and attach the caller's transaction ID.
	resp, err := g.provider.Confirm(ctx, refId)
	resp.TransactionId = req.TransactionId
	return resp, err
}

// validate checks basic request invariants and returns non-retryable errors so callers fail fast.
func (g *StandardGateway) validate(req models.PaymentRequest) error {
	if req.Amt <= 0 {
		return &models.PaymentError{Code: "INVALID_AMOUNT", Message: "amount must be > 0", Retryable: false}
	}
	if req.TransactionId == "" {
		return &models.PaymentError{Code: "MISSING_ID", Message: "transaction ID required", Retryable: false}
	}
	return nil
}
