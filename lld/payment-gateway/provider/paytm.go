package provider

import (
	"context"
	"fmt"
	"math/rand/v2"

	"github.com/druva-06/system-design/lld/payment-gateway/models"
)

// PaytmProvider implements PaymentProvider for Paytm.
type PaytmProvider struct{}

// Initate starts a Paytm payment and simulates a 50% transient failure rate
// (values 0–4 fail out of 0–9) using a retryable *models.PaymentError.
func (p *PaytmProvider) Initate(ctx context.Context, req models.PaymentRequest) (string, error) {
	fmt.Printf("[Paytm] Initiating %.2f %s for TXN %s\n", req.Amt, req.Currency, req.TransactionId)
	if rand.IntN(10) < 5 {
		return "", &models.PaymentError{
			Code:      "PAYTM_INIT_FAILED",
			Message:   "failed to initiate payment",
			Retryable: true,
		}
	}
	return "PAYTM_REF_123", nil
}

// Confirm finalizes an initiated Paytm payment using the provider reference ID.
func (p *PaytmProvider) Confirm(ctx context.Context, providerRefId string) (models.PaymentResponse, error) {
	fmt.Printf("[Paytm] Confirming %s\n", providerRefId)
	return models.PaymentResponse{ProviderRefId: providerRefId, Status: "SUCCESS"}, nil
}
