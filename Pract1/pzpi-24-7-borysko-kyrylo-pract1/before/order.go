package before
import "fmt"
import "strconv"

// parse
func Read_qty(s string)(int,error){
 n,e:=strconv.Atoi(s)
 if e==nil{
 if n>0 && n<=1000{return n,nil}
 }
 return 0,fmt.Errorf("quantity must be an integer from 1 to 1000")
}

func Total_price(p int64,q int)(int64,error){
 if p>=0 && p<=1000000000{
 if q>0 && q<=1000{return p*int64(q),nil}
 return 0,fmt.Errorf("quantity out of range")
 }
 return 0,fmt.Errorf("price out of range")
}
