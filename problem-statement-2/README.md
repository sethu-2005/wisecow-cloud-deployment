# Linux System Monitoring and Application Health Checker

## Project Overview

This problem statement contains two Python utilities. The system health monitor reads CPU, memory, disk, and process information and writes threshold alerts to a log file. The application health checker sends an HTTP request to a user-provided URL and reports whether the endpoint is UP or DOWN.

The implementation uses Python standard-library modules plus `psutil` for system metrics.

## Problem Statement

The objectives are to monitor Linux system resources, detect unhealthy values using configured thresholds, record alert information, and check whether an application endpoint is reachable over HTTP.

## Objectives

- Report CPU, memory, disk, and process activity.
- Generate warnings when measured values exceed script thresholds.
- Log health reports and alerts for later review.
- Accept an application URL through the command line.
- Validate HTTP status codes and connection outcomes.

## Technology Stack

| Technology | Use |
|---|---|
| Python 3 | Runs both monitoring utilities |
| `psutil` | Reads CPU, memory, disk, and process data |
| `urllib.request` | Sends HTTP requests |
| `urllib.error` | Handles HTTP and network errors |
| `logging` | Writes monitoring and health-check events to log files |
| `argparse` | Reads command-line arguments |

## Project Directory Structure

```text
problem-statement-2/
|-- README.md
|-- system-health-monitor/
|   |-- system_monitor.py
|   |-- requirements.txt
|   `-- logs/
|       `-- system_health.log
|-- application-health-checker/
|   |-- health_checker.py
|   |-- requirements.txt
|   `-- logs/
|       `-- application_health.log
`-- screenshots/
```

## System Health Monitoring

From the repository root, enter [system-health-monitor](system-health-monitor), install the dependency, and run the script:

```bash
cd problem-statement-2/system-health-monitor
python3 -m pip install -r requirements.txt
python3 system_monitor.py
```

[system_monitor.py](system-health-monitor/system_monitor.py) performs a single health snapshot each time it runs. It does not continuously monitor or repeat the measurements. It prints one report and writes every healthy or warning result to `logs/system_health.log`.

## Metrics Monitored

| Metric | Implementation |
|---|---|
| CPU usage | `psutil.cpu_percent(interval=1)` |
| Memory usage | `psutil.virtual_memory().percent` |
| Disk utilization | `psutil.disk_usage("/").percent` |
| Running process count | `len(psutil.pids())` |

The script is intended for Linux, Ubuntu, or WSL. In these environments, `disk_usage("/")` measures the root filesystem.

## Threshold Configuration

The thresholds are constants in [system_monitor.py](system-health-monitor/system_monitor.py):

| Metric | Threshold | Comparison |
|---|---:|---|
| CPU | `80` | Alert when value is greater than `80` |
| Memory | `80` | Alert when value is greater than `80` |
| Disk | `80` | Alert when value is greater than `80` |
| Processes | `0` | Alert when process count is greater than `0` |

Because the process threshold is `0`, every running process count in the script's implementation is greater than the threshold. As a result, the process metric generates an alert on a normal run. The disk, CPU, and memory values are percentage values.

## Alert Generation

For each metric, the script compares:

```python
value > threshold
```

An exceeded metric prints and logs:

```text
ALERT: <Metric> usage/count exceeded threshold! Value: <value>
```

The warning is written with `logging.WARNING`. Values within the threshold print a healthy message and are written with `logging.INFO`.

## Application Health Checker

From the repository root, enter [application-health-checker](application-health-checker), and run the checker:

```bash
cd problem-statement-2/application-health-checker
python3 health_checker.py <application-url>
```

Example:

```bash
python3 health_checker.py http://localhost:8000
```

The URL is the required positional `url` argument. The optional `--timeout` argument defaults to `5` seconds:

```bash
python3 health_checker.py http://localhost:8000 --timeout 10
```

The script creates a `urllib.request.Request` with a `Python-Health-Checker` user-agent and calls `urllib.request.urlopen`.

## HTTP Status Code Validation

[health_checker.py](application-health-checker/health_checker.py) evaluates the returned HTTP status code:

- Status `200` to `399`, inclusive: `UP`
- Status outside `200` to `399`, inclusive: `DOWN`

The script catches `urllib.error.HTTPError` separately and reports `DOWN - HTTP Error: <code>`. `urllib.error.URLError`, `TimeoutError`, and `OSError` are reported as unavailable:

```text
DOWN - Application unavailable: <error>
```

UP results are written with `logging.INFO`. DOWN HTTP and connection failures are written with `logging.ERROR`. Logs are stored in `logs/application_health.log`.

## Installation and Prerequisites

- Python 3
- `pip`
- The `psutil` package for the system monitor
- Linux, Ubuntu, or WSL for the intended disk and process monitoring behavior
- A reachable application URL for an UP check
- An unavailable or refused endpoint for a DOWN test

Install the system-monitor dependency:

```bash
cd problem-statement-2/system-health-monitor
python3 -m pip install -r requirements.txt
```

The application health checker uses Python standard-library modules. Its requirements file is currently empty.

## Step-by-Step Execution

System health check:

```bash
cd problem-statement-2/system-health-monitor
python3 system_monitor.py
cat logs/system_health.log
```

Application checks:

```bash
cd problem-statement-2/application-health-checker
python3 health_checker.py http://localhost:8000
python3 health_checker.py http://localhost:9999
python3 health_checker.py http://localhost:8000 --timeout 10
cat logs/application_health.log
```

## Sample Output

System health:

```text
========== SYSTEM HEALTH REPORT ==========
CPU Usage       : 20.1%
Memory Usage    : 60.6%
Disk Usage      : 83.6%
Running Processes: 316
CPU is healthy. Value: 20.1
Memory is healthy. Value: 60.6
ALERT: Disk usage/count exceeded threshold! Value: 83.6
ALERT: Processes usage/count exceeded threshold! Value: 316
==========================================
```

Application UP:

```text
========== APPLICATION HEALTH CHECK ==========
Application URL: http://localhost:8000
UP - Application is responding. HTTP Status: 200
==============================================
```

Application DOWN:

```text
========== APPLICATION HEALTH CHECK ==========
Application URL: http://localhost:9999
DOWN - Application unavailable: <urlopen error>
==============================================
```

## Screenshots and Execution Evidence

![System health report](screenshots/01-system-health.png)

**Caption:** System health report showing CPU and memory within their thresholds, with disk and process alerts.

![System alert report](screenshots/02-system-alert.png)

**Caption:** Repeated console execution demonstrating the configured disk and process alerts.

![System health log](screenshots/03-system-log.png)

**Caption:** Logged system-health samples, including healthy entries and disk/process warnings.

![Application UP check](screenshots/04-app-up.png)

**Caption:** Application health check receiving HTTP `200` and reporting the endpoint as UP.

![Application DOWN check](screenshots/05-app-down.png)

**Caption:** Application health check reporting a refused connection for an unavailable localhost endpoint.

![Application health log](screenshots/06-app-log.png)

**Caption:** Application-health log containing UP HTTP `200` entries and DOWN connection failures.

## Troubleshooting

### `psutil` is not installed

```bash
cd problem-statement-2/system-health-monitor
python3 -m pip install -r requirements.txt
python3 -c "import psutil; print(psutil.__version__)"
```

### Log file is not created

Run each script from its own project directory. The scripts use relative `logs/` filenames and expect the `logs/` directory to exist.

### Application check returns DOWN

- Confirm the URL scheme and port.
- Confirm the application is running.
- Confirm the URL can be reached from the machine running the script.
- Increase `--timeout` when the endpoint is slow.
- Check firewall and proxy settings.

### Health result differs between runs

CPU, memory, disk, and process values change with system activity. A healthy or alert result may change without modifying the script.

## Practical Applications

- Perform quick host resource checks during Linux administration.
- Review resource logs after application incidents.
- Validate a local web application or service endpoint.
- Automate follow-up monitoring by scheduling the scripts.
- Combine console output and logs during troubleshooting.

## Conclusion

The system monitor and application health checker provide lightweight, local checks using Python. Their behavior is deterministic according to the configured constants and HTTP status logic, and their console and log output supports basic operational review.
