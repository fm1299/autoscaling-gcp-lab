import pulumi
import pulumi_gcp as gcp
import os

# Leer el startup script desde el archivo externo
script_path = os.path.join(os.path.dirname(__file__), '..', 'scripts', 'startup-script.sh')
with open(script_path, 'r') as f:
    startup_script = f.read()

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
