
import psutil
import logging
from datetime import datetime

# Monitoring thresholds
CPU_THRESHOLD = 80
MEMORY_THRESHOLD = 80
DISK_THRESHOLD = 80
PROCESS_THRESHOLD = 0

# Configure logging
logging.basicConfig(
    filename="logs/system_health.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def monitor_system():

    print("\n========== SYSTEM HEALTH REPORT ==========")

    # CPU usage
    cpu = psutil.cpu_percent(interval=1)

    # Memory usage
    memory = psutil.virtual_memory().percent

    # Disk usage
    disk = psutil.disk_usage("/").percent

    # Running process count
    processes = len(psutil.pids())

    print(f"CPU Usage       : {cpu}%")
    print(f"Memory Usage    : {memory}%")
    print(f"Disk Usage      : {disk}%")
    print(f"Running Processes: {processes}")

    metrics = {
        "CPU": (cpu, CPU_THRESHOLD),
        "Memory": (memory, MEMORY_THRESHOLD),
        "Disk": (disk, DISK_THRESHOLD),
        "Processes": (processes, PROCESS_THRESHOLD)
    }

    for name, (value, threshold) in metrics.items():

        if value > threshold:
            message = f"ALERT: {name} usage/count exceeded threshold! Value: {value}"
            print(message)
            logging.warning(message)

        else:
            message = f"{name} is healthy. Value: {value}"
            print(message)
            logging.info(message)

    print("==========================================")

if __name__ == "__main__":
    monitor_system()
