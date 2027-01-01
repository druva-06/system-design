package models

import (
	"errors"
	"fmt"
)

type PaymentError struct {
	Code      string
	Message   string
	Retryable bool
}

func (e *PaymentError) Error() string {
	return fmt.Sprintf("[%s] %s (retryable=%v)", e.Code, e.Message, e.Retryable)
}

func IsRetryable(err error) bool {
	var pErr *PaymentError     // 1. Create a target variable for our custom error type
	if errors.As(err, &pErr) { // 2. Unwrap `err` (even if nested) to see if a *PaymentError is inside
		return pErr.Retryable // 3. If found, return its Retryable flag (true or false)
	}
	return false // 4. For any unknown/standard Go error, default to NOT retrying
}
