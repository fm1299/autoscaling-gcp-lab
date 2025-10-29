import pulumi
import pulumi_gcp as gcp

# Script de inicio que despliega la aplicación Flask
startup_script = """#!/bin/bash
set -e

# Actualizar sistema
apt-get update
apt-get install -y python3-pip python3-venv

# Crear directorio de aplicación
mkdir -p /opt/webapp
cd /opt/webapp

# Crear app.py
cat > app.py << 'PYEOF'
from flask import Flask, render_template, jsonify
import threading
import time
import math

app = Flask(__name__)

is_loading = False
load_thread = None

def calculate_primes(max_number):
    primes = []
    for num in range(2, max_number):
        is_prime = True
        for i in range(2, int(math.sqrt(num)) + 1):
            if num % i == 0:
                is_prime = False
                break
        if is_prime:
            primes.append(num)
    return primes

def fibonacci_recursive(n):
    if n <= 1:
        return n
    return fibonacci_recursive(n-1) + fibonacci_recursive(n-2)

def cpu_intensive_task():
    global is_loading
    while is_loading:
        primes = calculate_primes(50000)
        for i in range(30):
            fibonacci_recursive(i)
        result = 0
        for i in range(10000000):
            result += math.sqrt(i) * math.sin(i) * math.cos(i)
        time.sleep(0.1)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start_load')
def start_load():
    global is_loading, load_thread
    if not is_loading:
        is_loading = True
        load_thread = threading.Thread(target=cpu_intensive_task, daemon=True)
        load_thread.start()
        return jsonify({'status': 'success', 'message': 'Carga de CPU iniciada', 'loading': True})
    return jsonify({'status': 'info', 'message': 'La carga ya está activa', 'loading': True})

@app.route('/stop_load')
def stop_load():
    global is_loading
    is_loading = False
    return jsonify({'status': 'success', 'message': 'Carga de CPU detenida', 'loading': False})

@app.route('/status')
def status():
    return jsonify({'loading': is_loading})

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80, debug=False)
PYEOF

# Crear directorio de templates
mkdir -p templates

# Crear index.html
cat > templates/index.html << 'HTMLEOF'
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Demo Autoscaling GCP</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        .container {
            background: white;
            padding: 40px;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            max-width: 500px;
            width: 100%;
            text-align: center;
        }
        h1 { color: #333; margin-bottom: 10px; font-size: 28px; }
        .subtitle { color: #666; margin-bottom: 30px; font-size: 14px; }
        .status {
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 30px;
            font-weight: bold;
            transition: all 0.3s ease;
        }
        .status.idle { background: #e8f5e9; color: #2e7d32; }
        .status.active {
            background: #ffebee;
            color: #c62828;
            animation: pulse 2s infinite;
        }
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.7; }
        }
        .button-group { display: flex; gap: 15px; margin-bottom: 30px; }
        button {
            flex: 1;
            padding: 15px 30px;
            font-size: 16px;
            font-weight: bold;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .btn-start {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        .btn-start:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4);
        }
        .btn-stop {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: white;
        }
        .btn-stop:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(245, 87, 108, 0.4);
        }
        button:active { transform: translateY(0); }
        button:disabled { opacity: 0.5; cursor: not-allowed; }
        .info {
            background: #f5f5f5;
            padding: 20px;
            border-radius: 10px;
            font-size: 14px;
            color: #666;
            line-height: 1.6;
        }
        .info strong { color: #333; }
        .loading-indicator { display: none; margin-top: 20px; }
        .loading-indicator.active { display: block; }
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Demo Autoscaling GCP</h1>
        <p class="subtitle">Generador de Carga CPU con Pulumi</p>
        
        <div id="status" class="status idle">⚡ Sistema en Reposo</div>
        
        <div class="button-group">
            <button id="startBtn" class="btn-start" onclick="startLoad()">
                ▶️ Iniciar Carga
            </button>
            <button id="stopBtn" class="btn-stop" onclick="stopLoad()" disabled>
                ⏹️ Detener Carga
            </button>
        </div>
        
        <div class="loading-indicator" id="loadingIndicator">
            <div class="spinner"></div>
            <p style="margin-top: 10px; color: #666;">Procesando algoritmos intensivos...</p>
        </div>
        
        <div class="info">
            <strong>💡 ¿Cómo funciona?</strong><br>
            Al hacer clic en "Iniciar Carga", se ejecutan algoritmos que consumen mucho CPU:
            <ul style="text-align: left; margin-top: 10px; padding-left: 20px;">
                <li>Cálculo de números primos hasta 50,000</li>
                <li>Secuencias de Fibonacci recursivas</li>
                <li>Operaciones matemáticas intensivas</li>
            </ul>
            <br>
            <strong>Cuando la carga supere el 60% de CPU, GCP creará nuevas instancias automáticamente.</strong>
        </div>
    </div>
    
    <script>
        let statusCheckInterval;
        
        function updateUI(isLoading) {
            const status = document.getElementById('status');
            const startBtn = document.getElementById('startBtn');
            const stopBtn = document.getElementById('stopBtn');
            const loadingIndicator = document.getElementById('loadingIndicator');
            
            if (isLoading) {
                status.className = 'status active';
                status.textContent = '🔥 Carga CPU Alta - Ejecutando Algoritmos';
                startBtn.disabled = true;
                stopBtn.disabled = false;
                loadingIndicator.classList.add('active');
            } else {
                status.className = 'status idle';
                status.textContent = '⚡ Sistema en Reposo';
                startBtn.disabled = false;
                stopBtn.disabled = true;
                loadingIndicator.classList.remove('active');
            }
        }
        
        function startLoad() {
            fetch('/start_load')
                .then(response => response.json())
                .then(data => {
                    updateUI(data.loading);
                    alert('✅ ' + data.message);
                })
                .catch(error => {
                    console.error('Error:', error);
                    alert('❌ Error al iniciar la carga');
                });
        }
        
        function stopLoad() {
            fetch('/stop_load')
                .then(response => response.json())
                .then(data => {
                    updateUI(data.loading);
                    alert('✅ ' + data.message);
                })
                .catch(error => {
                    console.error('Error:', error);
                    alert('❌ Error al detener la carga');
                });
        }
        
        function checkStatus() {
            fetch('/status')
                .then(response => response.json())
                .then(data => updateUI(data.loading))
                .catch(error => console.error('Error checking status:', error));
        }
        
        statusCheckInterval = setInterval(checkStatus, 3000);
        checkStatus();
    </script>
</body>
</html>
HTMLEOF

# Crear requirements.txt
cat > requirements.txt << 'EOF'
Flask==3.0.3
gunicorn==21.2.0
EOF

# Instalar dependencias
pip3 install -r requirements.txt

# Crear servicio systemd
cat > /etc/systemd/system/webapp.service << 'EOF'
[Unit]
Description=Flask Web Application
After=network.target

[Service]
User=root
WorkingDirectory=/opt/webapp
ExecStart=/usr/local/bin/gunicorn --bind 0.0.0.0:80 --workers 2 app:app
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Iniciar servicio
systemctl daemon-reload
systemctl enable webapp
systemctl start webapp

echo "✅ Aplicación Flask desplegada correctamente"
"""

# Obtener imagen de Debian
debian_image = gcp.compute.get_image(
    family="debian-11",
    project="debian-cloud"
)

# Instance Template
instance_template = gcp.compute.InstanceTemplate("autoscale-template",
    name_prefix="autoscale-demo-",
    machine_type="e2-medium",
    tags=["http-server", "autoscale-demo"],
    disks=[{
        "source_image": debian_image.id,
        "auto_delete": True,
        "boot": True,
        "disk_size_gb": 10
    }],
    network_interfaces=[{
        "network": "default",
        "access_configs": [{}]
    }],
    metadata={
        "startup-script": startup_script
    },
    service_account={
        "scopes": [
            "https://www.googleapis.com/auth/devstorage.read_only",
            "https://www.googleapis.com/auth/logging.write",
            "https://www.googleapis.com/auth/monitoring.write"
        ]
    }
)

# Regla de firewall
firewall = gcp.compute.Firewall("allow-http-autoscale",
    name="allow-http-autoscale",
    network="default",
    allows=[{
        "protocol": "tcp",
        "ports": ["80"]
    }],
    source_ranges=["0.0.0.0/0"],
    target_tags=["http-server"]
)

# Health Check
health_check = gcp.compute.HealthCheck("autoscale-health",
    name="autoscale-health-check",
    timeout_sec=5,
    check_interval_sec=10,
    healthy_threshold=2,
    unhealthy_threshold=3,
    http_health_check={
        "port": 80,
        "request_path": "/health"
    }
)

# Regional Instance Group Manager
instance_group = gcp.compute.RegionInstanceGroupManager("autoscale-group",
    name="autoscale-demo-group",
    region="us-central1",
    distribution_policy_zones=[
        "us-central1-a",
        "us-central1-b",
        "us-central1-f"
    ],
    versions=[{
        "instance_template": instance_template.id,
        "name": "primary"
    }],
    base_instance_name="autoscale-vm",
    auto_healing_policies={
        "health_check": health_check.id,
        "initial_delay_sec": 300
    }
)

# Autoscaler
autoscaler = gcp.compute.RegionAutoscaler("autoscale-policy",
    name="autoscale-demo-policy",
    region="us-central1",
    target=instance_group.id,
    autoscaling_policy={
        "max_replicas": 8,
        "min_replicas": 2,
        "cooldown_period": 90,
        "cpu_utilization": {
            "target": 0.6
        },
        "scale_in_control": {
            "max_scaled_in_replicas": {
                "fixed": 1
            },
            "time_window_sec": 180
        }
    }
)

# Exportar información útil
pulumi.export("instance_group_name", instance_group.name)
pulumi.export("region", "us-central1")
pulumi.export("min_instances", 2)
pulumi.export("max_instances", 8)
pulumi.export("cpu_target", "60%")
pulumi.export("get_instances_command", 
    "gcloud compute instances list --filter='name~autoscale-vm' --format='table(name,networkInterfaces[0].accessConfigs[0].natIP,status)'")
