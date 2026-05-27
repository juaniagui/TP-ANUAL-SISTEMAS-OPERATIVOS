# TPSO2C

Sistema implementado en Go, con arquitectura de microservicios para simular componentes de un sistema operativo:

- `kernel`
- `cpu`
- `memoria`
- `filesystem`
- `web` (panel para estado y logs)
- `utils` (codigo compartido)

## Requisitos

- Go `1.22`
- Docker y Docker Compose
- Make (opcional, para comandos rapidos en cada modulo)
- Python 3.11+ (solo si queres correr `web` fuera de Docker)

## Estructura del repositorio

Cada servicio principal (`cpu`, `kernel`, `memoria`, `filesystem`) mantiene una estructura similar:

- `cmd/app`: punto de entrada
- `internal/core`: entidades, casos de uso y gateways
- `entrypoint/handler`: handlers HTTP
- `infra`: configuracion e infraestructura
- `config.json`: configuracion del modulo
- `Makefile`: build/test/run local
- `Dockerfile`: build de contenedor

Ademas:

- `docker-compose.yml`: orquestacion de todos los servicios
- `scripprueba/`: scripts de prueba
- `mount_dir/`: directorio montado para filesystem
- `web/`: UI para consultar estado y logs de contenedores

## Arquitectura y puertos

Servicios y puertos por defecto:

- `kernel`: `3061`
- `memoria`: `3062`
- `filesystem`: `3063`
- `cpu`: `3064`
- `web`: `8080`

La red de Docker Compose es `tpso2c-network`.

## Levantar todo con Docker Compose

Desde la raiz del repo:

```bash
docker compose up --build
```

En segundo plano:

```bash
docker compose up --build -d
```

Detener y eliminar contenedores:

```bash
docker compose down
```

Accesos utiles:

- Web UI: `http://localhost:8080`
- Health Kernel: `http://localhost:3061/health`
- Health Memoria: `http://localhost:3062/health`
- Health Filesystem: `http://localhost:3063/health`
- Health CPU: `http://localhost:3064/health`

## Ejecutar servicios en local (sin Docker)

Cada modulo tiene su propio `Makefile`.

Ejemplo para `kernel`:

```bash
cd kernel
make run
```

Comandos disponibles por modulo:

- `make build`
- `make run`
- `make test`
- `make fmt`
- `make vet`
- `make clean`

Notas:

- Para ejecutar sin Docker, revisar IPs y puertos en cada `config.json`.
- En Docker Compose se usan nombres de servicio (`memoria`, `cpu`, etc.) como hostnames.

## Configuracion

Archivos principales:

- `kernel/config.json`
- `cpu/config.json`
- `memoria/config.json`
- `filesystem/config.json`

Parametros comunes:

- `ip` y `port`: bind local del servicio
- `ip_*` y `port_*`: dependencias hacia otros servicios
- `log_level`: nivel de log

Parametros destacados:

- `kernel`: `sheduler_algorithm`, `quantum`
- `memoria`: `memory_size`, `scheme`, `search_algorithm`, `partitions`
- `filesystem`: `mount_dir`, `block_size`, `block_count`, `block_access_delay`

## Scripts de apoyo

En la raiz existen dos scripts Python:

- `cambioconfig.py`: aplica perfiles de configuracion predefinidos
- `setip.py`: actualiza IPs/puertos en los JSON

Importante: ambos scripts contienen rutas absolutas hardcodeadas de otro entorno (`/home/utnso/...`). Si los queres usar en este repo, primero adapta esas rutas.

## Pruebas

Ejecutar pruebas por modulo:

```bash
cd cpu && make test
cd kernel && make test
cd memoria && make test
cd filesystem && make test
```

Tambien hay pruebas en utilidades compartidas:

```bash
cd utils && go test ./... -v
```

## Scripts de prueba del TP

El directorio `scripprueba/` incluye programas y casos de prueba como:

- `FIBO_*`
- `MEM_*`
- `PLANI_*`
- `RECURSOS_*`
- `PRUEBA_FS`

Referencia oficial: [Documento de Pruebas Preliminares](https://faq.utnso.com.ar/tp-last-of-c-pruebas)

## Go workspace

El archivo `go.work` agrupa modulos:

- `./cpu`
- `./filesystem`
- `./kernel`
- `./memoria`
- `./utils`

Esto permite desarrollo local entre modulos sin publicar dependencias intermedias.

## Logs

- Cada servicio monta su carpeta `logs/` local.
- El servicio `web` consulta estado y logs de Docker usando el socket montado (`/var/run/docker.sock`).

## Troubleshooting rapido

- Si un servicio no levanta, verificar `config.json` y puertos libres.
- Si `kernel` no arranca, revisar que `memoria`, `filesystem` y `cpu` esten healthy.
- Si no ves logs en la UI, validar que el contenedor `web` tenga acceso al socket Docker.
- Para reconstruir desde cero:

```bash
docker compose down
docker compose up --build
```
