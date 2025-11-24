# Downtime Measure

A Python tool for measuring service downtime and calculating zero-downtime performance metrics using network theory principles.

## Features

- **Continuous Health Monitoring**: Periodically checks a health endpoint to detect service availability
- **Comprehensive Metrics**: Calculates network theory metrics including:
  - Availability Percentage
  - Mean Time To Recovery (MTTR)
  - Mean Time Between Failures (MTBF)
  - Recovery Time Objective (RTO) compliance
  - Recovery Point Objective (RPO) compliance
  - Total downtime, uptime, and incident statistics
- **HTML Dashboard Report**: Generates a beautiful, interactive HTML report with:
  - Summary metrics cards
  - Timeline visualizations
  - Detailed incident tables
  - Charts and graphs
  - Compliance tracking

## Installation

This project uses [uv](https://github.com/astral-sh/uv) for dependency management.

1. Install uv (if not already installed):
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. Install dependencies:
   ```bash
   uv sync
   ```

## Configuration

Create a `config.toml` file in the project root with the following structure:

```toml
[monitor]
# Health endpoint URL to check
health_endpoint_url = "http://localhost:8000/health"

# Interval between health checks (in seconds)
check_interval = 5

# Request timeout (in seconds)
request_timeout = 3

# Number of consecutive failures before marking as down
failure_threshold = 1

[report]
# Output path for HTML report
output_path = "downtime_report.html"

# Generate report periodically (in seconds, 0 to disable)
periodic_report_interval = 0

[metrics]
# Recovery Time Objective (RTO) - Maximum acceptable downtime in seconds
rto_threshold = 300

# Recovery Point Objective (RPO) - Maximum acceptable data loss time in seconds
rpo_threshold = 60
```

## Usage

1. Configure your health endpoint URL in `config.toml`

2. Run the monitoring tool:
   ```bash
   uv run python downtime_measure.py
   ```

   Or if installed as a package:
   ```bash
   uv run downtime-measure
   ```

3. The tool will continuously monitor the health endpoint. Press `Ctrl+C` to stop monitoring and generate the report.

4. The HTML report will be generated at the path specified in `config.toml` (default: `downtime_report.html`)

## Metrics Explained

### Availability Percentage
The percentage of time the service was available during the monitoring period.

### MTTR (Mean Time To Recovery)
The average time it takes for the service to recover from a failure.

### MTBF (Mean Time Between Failures)
The average time between consecutive failures.

### RTO (Recovery Time Objective)
The maximum acceptable downtime duration. Incidents exceeding this threshold are flagged as non-compliant.

### RPO (Recovery Point Objective)
The maximum acceptable data loss time. Incidents exceeding this threshold indicate potential data loss.

## Project Structure

```
downtime_measure/
├── pyproject.toml          # Project configuration with uv
├── config.toml             # Configuration file
├── src/
│   └── downtime_measure/
│       ├── __init__.py
│       ├── monitor.py      # Core monitoring logic
│       ├── metrics.py       # Network theory metrics calculations
│       ├── reporter.py     # HTML report generation
│       └── config.py       # Configuration loader
├── downtime_measure.py     # Main entry point script
└── README.md
```

## Requirements

- Python 3.9+
- uv (for dependency management)
- httpx (for HTTP requests)
- toml (for configuration parsing)
- jinja2 (for HTML templating)

## License

This project is open source and available under the MIT License.

