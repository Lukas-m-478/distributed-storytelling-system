import subprocess
import json
import time
import math

SERVICES = ["plot-agent", "character-agent", "dialogue-agent"]

MIN_REPLICAS = 1
MAX_REPLICAS = 3

SCALE_UP = 0.70
SCALE_DOWN = 0.30

INTERVAL = 30
COOLDOWN = 120

last_scaled = {service: 0 for service in SERVICES}


def get_cpu_usage(service):
    query = (
        'sum(rate(container_cpu_usage_seconds_total'
        '{container_label_com_docker_swarm_service_name="'
        + service + '"}[2m]))'
    )

    output = subprocess.check_output([
        "docker", "run", "--rm",
        "--network", "storytelling-overlay",
        "curlimages/curl",
        "-fsSG", "--max-time", "10",
        "http://prometheus:9090/api/v1/query",
        "--data-urlencode", "query=" + query
    ], text=True, timeout=60)

    data = json.loads(output)

    if data["status"] != "success":
        return None

    results = data["data"]["result"]

    if not results:
        return None

    value = float(results[0]["value"][1])

    return value if math.isfinite(value) else None


def get_replicas(service):
    output = subprocess.check_output([
        "docker", "service", "inspect",
        service, "--format",
        "{{.Spec.Mode.Replicated.Replicas}}"
    ], text=True)

    return int(output.strip())


def scale_service(service, replicas):
    subprocess.run([
        "docker", "service", "scale",
        "--detach=true",
        f"{service}={replicas}"
    ], check=True)

    last_scaled[service] = time.monotonic()

    print(f"Scaled {service} to {replicas} replicas")


print("Automatic scaling controller started.")

while True:
    for service in SERVICES:
        try:
            replicas = get_replicas(service)
            cpu = get_cpu_usage(service)

            if cpu is None or replicas == 0:
                print(f"{service}: No usable metrics")
                continue

            average_cpu = cpu / replicas

            print(
                f"{service}: CPU={average_cpu * 100:.2f}% "
                f"| Replicas={replicas}"
            )

            if time.monotonic() - last_scaled[service] < COOLDOWN:
                continue

            if average_cpu > SCALE_UP and replicas < MAX_REPLICAS:
                scale_service(service, replicas + 1)

            elif average_cpu < SCALE_DOWN and replicas > MIN_REPLICAS:
                scale_service(service, replicas - 1)

        except Exception as error:
            print(f"Error monitoring {service}: {error}")

    time.sleep(INTERVAL)
