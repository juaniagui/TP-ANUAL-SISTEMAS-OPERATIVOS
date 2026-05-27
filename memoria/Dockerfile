FROM golang:1.22-alpine as builder

WORKDIR /app

RUN apk add --no-cache gcc musl-dev

# Copiar archivos de configuración del workspace
COPY go.work .
COPY go.mod .
COPY go.sum .

# Copiar todos los módulos necesarios
COPY ./memoria ./memoria
COPY ./utils ./utils
COPY ./cpu ./cpu
COPY ./kernel ./kernel
COPY ./filesystem ./filesystem

# Compilar
WORKDIR /app/memoria
RUN go mod download
RUN CGO_ENABLED=1 GOOS=linux go build -o build/app ./cmd/app

# Stage final
FROM alpine:latest

WORKDIR /app

# Instalar curl para healthcheck
RUN apk --no-cache add curl

# Copiar binario compilado
COPY --from=builder /app/memoria/build/app .
COPY ./memoria/config.json .
COPY ./scripprueba /app/scripprueba

# Exponer puerto
EXPOSE 3062

CMD ["./app"]
