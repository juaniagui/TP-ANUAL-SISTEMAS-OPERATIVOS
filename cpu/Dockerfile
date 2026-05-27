FROM golang:1.22-alpine as builder

WORKDIR /app

RUN apk add --no-cache gcc musl-dev

# Copiar archivos de configuración del workspace
COPY go.work .
COPY go.mod .
COPY go.sum .

# Copiar todos los módulos necesarios
COPY ./cpu ./cpu
COPY ./utils ./utils
COPY ./kernel ./kernel
COPY ./memoria ./memoria
COPY ./filesystem ./filesystem

# Compilar
WORKDIR /app/cpu
RUN go mod download
RUN CGO_ENABLED=1 GOOS=linux go build -o build/app ./cmd/app

# Stage final
FROM alpine:latest

WORKDIR /app

# Instalar curl para healthcheck
RUN apk --no-cache add curl

# Copiar binario compilado
COPY --from=builder /app/cpu/build/app .
COPY ./cpu/config.json .

# Exponer puerto
EXPOSE 3064

# Health endpoint script
RUN echo '#!/bin/sh\necho "{\"status\":\"ok\"}"' > /app/health.sh && chmod +x /app/health.sh

CMD ["./app"]
