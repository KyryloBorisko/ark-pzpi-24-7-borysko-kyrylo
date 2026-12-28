package main

import (
	"fmt"
	"log"

	"pract1/after"
	"pract1/before"
)

func main() {
	oldQuantity, err := before.Read_qty("3")
	if err != nil {
		log.Fatal(err)
	}
	newQuantity, err := after.ParseQuantity("3")
	if err != nil {
		log.Fatal(err)
	}
	oldTotal, err := before.Total_price(1250, oldQuantity)
	if err != nil {
		log.Fatal(err)
	}
	newTotal, err := after.TotalPrice(1250, newQuantity)
	if err != nil {
		log.Fatal(err)
	}
	fmt.Printf("before: %d cents\nafter:  %d cents\n", oldTotal, newTotal)
	_, err = after.ParseQuantity("abc")
	fmt.Println("invalid quantity:", err)
}
