package main

import (
	"context"
	"fmt"

	"github.com/druva-06/system-design/lld/payment-gateway/models"
	"github.com/druva-06/system-design/lld/payment-gateway/service"
)

func main() {
	svc := service.NewPaymentService()
	ctx := context.Background()

	fmt.Println("--- Scenario 1: Happy Path (Paytm) ---")
	req1 := models.PaymentRequest{TransactionId: "TXN_101", Amt: 500, Currency: "INR", Sender: "Alice", Receiver: "Bob"}
	resp, err := svc.ExecutePayment(ctx, models.Paytm, req1)
	fmt.Printf("Result: %+v | Err: %v\n\n", resp, err)

	fmt.Println("--- Scenario 2: Retryable Error (Razorpay Timeout) ---")
	req2 := models.PaymentRequest{TransactionId: "TXN_102", Amt: 1200, Currency: "INR", Sender: "Alice", Receiver: "Bob"}
	resp, err = svc.ExecutePayment(ctx, models.Razorpay, req2)
	fmt.Printf("Result: %+v | Err: %v\n\n", resp, err)

	fmt.Println("--- Scenario 3: Non-Retryable Validation Error (Fail Fast) ---")
	req3 := models.PaymentRequest{TransactionId: "TXN_103", Amt: -50, Currency: "INR", Sender: "Alice", Receiver: "Bob"}
	resp, err = svc.ExecutePayment(ctx, models.Paytm, req3)
	fmt.Printf("Result: %+v | Err: %v\n", resp, err)
}
