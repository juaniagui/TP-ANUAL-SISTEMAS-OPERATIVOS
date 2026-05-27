FROM python:3.11-slim

WORKDIR /app

# Cliente Docker para leer logs/estado desde el socket montado
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates && \
    curl -fsSL https://download.docker.com/linux/static/stable/x86_64/docker-24.0.7.tgz | tar -xz -C /usr/local/bin --strip-components=1 docker/docker && \
    rm -rf /var/lib/apt/lists/*

# Instalar dependencias
COPY ./web/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar archivos
COPY ./web/app.py .
COPY ./web/index.html ./templates/

# Crear directorio de templates si no existe
RUN mkdir -p templates

# Exponer puerto
EXPOSE 8080

# Comando para iniciar
CMD ["python", "app.py"]
