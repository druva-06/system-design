package service

import (
	"context"
	"fmt"

	"github.com/druva-06/system-design/lld/payment-gateway/gateway"
	"github.com/druva-06/system-design/lld/payment-gateway/models"
)

// PaymentService is the client-facing entry point that decouples callers
// from gateway construction and provider-specific implementations.
type PaymentService struct{}

func NewPaymentService() *PaymentService {
	return &PaymentService{}
}

// ExecutePayment resolves the requested gateway via the factory and processes the payment.
func (s *PaymentService) ExecutePayment(
	ctx context.Context,
	gType models.GatewayType,
	req models.PaymentRequest,
) (models.PaymentResponse, error) {
	gw, err := gateway.NewPaymentGateway(gType)
	if err != nil {
		return models.PaymentResponse{Status: "FAILED"}, fmt.Errorf("gateway init failed: %w", err)
	}

	return gw.ProcessPayment(ctx, req)
}
