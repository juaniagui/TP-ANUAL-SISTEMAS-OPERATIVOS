FROM golang:1.22-alpine as builder

WORKDIR /app

RUN apk add --no-cache gcc musl-dev

# Copiar archivos de configuración del workspace
COPY go.work .
COPY go.mod .
COPY go.sum .

# Copiar todos los módulos necesarios
COPY ./kernel ./kernel
COPY ./utils ./utils
COPY ./cpu ./cpu
COPY ./memoria ./memoria
COPY ./filesystem ./filesystem

# Compilar
WORKDIR /app/kernel
RUN go mod download
RUN CGO_ENABLED=1 GOOS=linux go build -o build/app ./cmd/app

# Stage final
FROM alpine:latest

WORKDIR /app

# Instalar curl para healthcheck
RUN apk --no-cache add curl bash

# Copiar binario compilado
COPY --from=builder /app/kernel/build/app .
COPY ./kernel/config.json .
COPY ./scripprueba /app/scripprueba

# Exponer puerto
EXPOSE 3061

CMD ["./app"]
