package pract1_test

import (
	"testing"

	"pract1/after"
	"pract1/before"
)

func TestParseQuantity(t *testing.T) {
	cases := []struct {
		name, input string
		want        int
		wantErr     bool
	}{
		{"valid", "3", 3, false},
		{"minimum", "1", 1, false},
		{"maximum", "1000", 1000, false},
		{"zero", "0", 0, true},
		{"negative", "-1", 0, true},
		{"too_large", "1001", 0, true},
		{"text", "abc", 0, true},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			old, oldErr := before.Read_qty(tc.input)
			got, err := after.ParseQuantity(tc.input)
			if got != tc.want || (err != nil) != tc.wantErr || old != got || (oldErr != nil) != (err != nil) {
				t.Fatalf("before=(%d,%v), after=(%d,%v), want=(%d,%v)", old, oldErr, got, err, tc.want, tc.wantErr)
			}
			if err != nil && oldErr.Error() != err.Error() {
				t.Fatal("error messages differ")
			}
		})
	}
}

func TestTotalPrice(t *testing.T) {
	cases := []struct {
		name     string
		price    int64
		quantity int
		want     int64
		wantErr  bool
	}{
		{"valid", 1250, 3, 3750, false},
		{"free", 0, 1, 0, false},
		{"maximum", 1_000_000_000, 1000, 1_000_000_000_000, false},
		{"negative_price", -1, 3, 0, true},
		{"too_expensive", 1_000_000_001, 1, 0, true},
		{"zero_quantity", 1250, 0, 0, true},
		{"too_many", 1250, 1001, 0, true},
		{"both_invalid", -1, 0, 0, true},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			old, oldErr := before.Total_price(tc.price, tc.quantity)
			got, err := after.TotalPrice(tc.price, tc.quantity)
			if got != tc.want || (err != nil) != tc.wantErr || old != got || (oldErr != nil) != (err != nil) {
				t.Fatalf("before=(%d,%v), after=(%d,%v), want=(%d,%v)", old, oldErr, got, err, tc.want, tc.wantErr)
			}
			if err != nil && oldErr.Error() != err.Error() {
				t.Fatal("error messages differ")
			}
		})
	}
}
