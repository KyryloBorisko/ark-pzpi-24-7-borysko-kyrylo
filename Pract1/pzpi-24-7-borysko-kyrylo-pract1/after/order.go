// Package after demonstrates Go code conventions for order calculations.
package after

import (
	"fmt"
	"strconv"
)

const (
	maxQuantity   = 1000
	maxPriceCents = 1_000_000_000
)

// ParseQuantity parses a quantity between 1 and 1000.
func ParseQuantity(input string) (int, error) {
	quantity, err := strconv.Atoi(input)
	if err != nil {
		return 0, fmt.Errorf("quantity must be an integer from 1 to 1000")
	}
	if quantity < 1 || quantity > maxQuantity {
		return 0, fmt.Errorf("quantity must be an integer from 1 to 1000")
	}
	return quantity, nil
}

// TotalPrice returns the total order price in cents.
func TotalPrice(priceCents int64, quantity int) (int64, error) {
	if priceCents < 0 || priceCents > maxPriceCents {
		return 0, fmt.Errorf("price out of range")
	}
	if quantity < 1 || quantity > maxQuantity {
		return 0, fmt.Errorf("quantity out of range")
	}
	return priceCents * int64(quantity), nil
}
