package models

// PaymentRequest holds the input data required to execute a payment transaction.
type PaymentRequest struct {
	TransactionId string
	Sender        string
	Receiver      string
	Amt           float64
	Currency      string
}

// PaymentResponse represents the final outcome returned to callers after payment processing.
type PaymentResponse struct {
	TransactionId string
	ProviderRefId string
	Status        string // "SUCESS", "FAILED"
}

// GatewayType identifies which concrete payment provider to use.
type GatewayType string

const (
	Paytm    GatewayType = "PAYTM"
	Razorpay GatewayType = "RAZORPAY"
)
