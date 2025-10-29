#!/bin/bash
set -e

# Actualizar sistema
apt-get update
apt-get install -y python3-pip python3-venv git

# Crear directorio de aplicación
cd /opt
git clone https://github.com/fm1299/autoscaling-gcp-lab.git webapp
cd webapp

# Instalar dependencias
pip3 install -r app/requirements.txt

# Crear servicio systemd
cat > /etc/systemd/system/webapp.service << 'EOF'
[Unit]
Description=Flask Web Application
After=network.target

[Service]
User=root
WorkingDirectory=/opt/webapp/app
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