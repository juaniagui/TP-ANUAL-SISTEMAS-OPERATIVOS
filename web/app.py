#!/usr/bin/env python3

from flask import Flask, render_template, jsonify
from flask_cors import CORS
import os
import json
from pathlib import Path
from datetime import datetime
import subprocess
import threading
import time
import shutil
from collections import defaultdict

# With docker-compose bind mounts, index.html lives at /app/index.html.
app = Flask(__name__, template_folder='.')
CORS(app)

# Configuración
BASE_DIR = Path(__file__).parent.parent

# Cache de logs en tiempo real
logs_cache = defaultdict(list)
MAX_LOGS = 500


def get_docker_bin():
    docker_bin = shutil.which('docker') or shutil.which('docker.io')
    return docker_bin


def read_docker_logs(service_name):
    """Lee logs de Docker de un contenedor"""
    try:
        docker_bin = get_docker_bin()
        if not docker_bin:
            return ["Docker CLI no disponible en contenedor web"]

        container_name = f'tpso2c-{service_name}'
        result = subprocess.run(
            [docker_bin, 'logs', '--tail', '100', container_name],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            output = result.stdout.strip()
            return output.split('\n') if output else [f"Sin logs para {container_name}"]
        return [result.stdout.strip() or f"No se pudieron leer logs de {container_name}"]
    except Exception as e:
        return [f"Error reading logs: {str(e)}"]

def monitor_logs():
    """Monitorea logs de servicios en tiempo real"""
    services = ['memoria', 'cpu', 'kernel', 'filesystem']
    
    while True:
        for service in services:
            logs = read_docker_logs(service)
            logs_cache[service] = logs[-MAX_LOGS:]  # Mantener últimos 500 logs
        time.sleep(2)

@app.route('/')
def index():
    """Sirve el HTML principal"""
    return render_template('index.html')

@app.route('/api/logs/<service>', methods=['GET'])
def get_logs(service):
    """Obtiene logs de un servicio"""
    if service not in logs_cache:
        return jsonify({'error': f'Service {service} not found'}), 404
    
    return jsonify({
        'service': service,
        'logs': logs_cache.get(service, []),
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/health', methods=['GET'])
def health():
    """Health check del servidor web"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/services', methods=['GET'])
def services_status():
    """Obtiene estado de todos los servicios"""
    services = {}
    docker_bin = get_docker_bin()

    for service in ['memoria', 'cpu', 'kernel', 'filesystem']:
        if not docker_bin:
            services[service] = {
                'name': service,
                'running': False,
                'status': 'Docker CLI no disponible'
            }
            continue

        try:
            result = subprocess.run(
                [docker_bin, 'ps', '--filter', f'name=tpso2c-{service}', '--format', '{{.Status}}'],
                capture_output=True,
                text=True,
                timeout=5
            )
            status = result.stdout.strip()
            services[service] = {
                'name': service,
                'running': 'Up' in status,
                'status': status if status else 'Not running'
            }
        except Exception:
            services[service] = {
                'name': service,
                'running': False,
                'status': 'Unknown'
            }

    return jsonify(services)

@app.route('/api/clear/<service>', methods=['POST'])
def clear_logs(service):
    """Limpia logs en cache de un servicio"""
    if service in logs_cache:
        logs_cache[service] = []
        return jsonify({'status': 'ok', 'message': f'Logs for {service} cleared'})
    return jsonify({'error': 'Service not found'}), 404

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Iniciar monitoreo de logs en background
    monitor_thread = threading.Thread(target=monitor_logs, daemon=True)
    monitor_thread.start()
    
    # Esperar un momento para que se carguen los primeros logs
    time.sleep(2)
    
    # Iniciar servidor Flask
    app.run(host='0.0.0.0', port=8080, debug=False)
