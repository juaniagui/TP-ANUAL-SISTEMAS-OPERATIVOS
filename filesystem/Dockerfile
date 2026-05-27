FROM golang:1.22-alpine as builder

WORKDIR /app

RUN apk add --no-cache gcc musl-dev

# Copiar archivos de configuración del workspace
COPY go.work .
COPY go.mod .
COPY go.sum .

# Copiar todos los módulos necesarios
COPY ./filesystem ./filesystem
COPY ./utils ./utils
COPY ./cpu ./cpu
COPY ./kernel ./kernel
COPY ./memoria ./memoria

# Compilar
WORKDIR /app/filesystem
RUN go mod download
RUN CGO_ENABLED=1 GOOS=linux go build -o build/app ./cmd/app

# Stage final
FROM alpine:latest

WORKDIR /app

# Instalar curl para healthcheck
RUN apk --no-cache add curl

# Copiar binario compilado
COPY --from=builder /app/filesystem/build/app .
COPY ./filesystem/config.json .

# Crear directorio de montaje
RUN mkdir -p /app/mount_dir

# Exponer puerto
EXPOSE 3063

CMD ["./app"]
