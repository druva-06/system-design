package provider

import (
	"context"

	"github.com/druva-06/system-design/lld/payment-gateway/models"
)

// PaymentProvider defines the strategy interface implemented by each concrete
// payment provider (e.g., Paytm, Razorpay). Adding a new provider only requires
// implementing these two methods and registering it in gateway.NewPaymentGateway.
type PaymentProvider interface {
	Initate(ctx context.Context, req models.PaymentRequest) (string, error)
	Confirm(ctx context.Context, providerRefId string) (models.PaymentResponse, error)
}
