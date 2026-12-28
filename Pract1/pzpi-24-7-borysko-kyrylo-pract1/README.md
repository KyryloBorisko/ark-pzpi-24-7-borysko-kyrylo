# Практичне заняття №1 — правила оформлення програмного коду мовою Go

Бориско Кирило, ПЗПІ-24-7.

Навчальний приклад: перевірка кількості товару та обчислення вартості замовлення в цілих центах. У `before/order.go` навмисно залишено погане форматування та невиразні імена. `after/order.go` містить покращений код. Межі ціни та кількості — умови прикладу, а не правила мови Go.

## Запуск

Потрібен Go 1.20 або новіший. Перевірено на Go 1.23.2. Виконуйте команди з цієї директорії, де розташовано `go.mod`:

```sh
go version
go run ./cmd/demo
go test -v ./...
go vet ./...
gofmt -d before/order.go
gofmt -l after cmd order_test.go
```

`go run` виводить однакові результати `3750 cents` для обох версій та повідомлення про некоректну кількість. Дві табличні тестові функції містять 15 сценаріїв. `go vet` не вивів діагностичних повідомлень; `gofmt -l after cmd order_test.go` не вивів імен файлів. Повний журнал запуску — `verification.txt`.

Не запускайте `gofmt -w` на початковому файлі, якщо хочете зберегти контраст під час захисту.

Джерела: [Effective Go](https://go.dev/doc/effective_go), [Go Code Review Comments](https://go.dev/wiki/CodeReviewComments), [Go Doc Comments](https://go.dev/doc/comment), [How to Write Go Code](https://go.dev/doc/code).
