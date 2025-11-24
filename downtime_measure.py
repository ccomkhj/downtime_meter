#!/usr/bin/env python3
"""Main entry point for downtime measurement system."""

import sys
import signal
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from downtime_measure.config import Config
from downtime_measure.monitor import Monitor
from downtime_measure.metrics import Metrics
from downtime_measure.reporter import Reporter


def main():
    """Main function to run the downtime measurement system."""
    # Load configuration
    try:
        config = Config()
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("Please create a config.toml file in the project root.")
        sys.exit(1)
    except Exception as e:
        print(f"Error loading configuration: {e}")
        sys.exit(1)

    # Initialize monitor
    monitor = Monitor(config)

    # Set up signal handler for graceful shutdown
    def signal_handler(sig, frame):
        print("\n\nReceived interrupt signal. Generating report...")
        monitor.stop()
        generate_report(monitor, config)
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Start monitoring
    try:
        monitor.start()
    except Exception as e:
        print(f"Error during monitoring: {e}")
        monitor.stop()
        generate_report(monitor, config)
        sys.exit(1)

    # Generate report on normal exit
    generate_report(monitor, config)


def generate_report(monitor: Monitor, config: Config):
    """Generate and save the HTML report."""
    monitoring_duration = monitor.get_monitoring_duration()
    incidents = monitor.get_incidents()

    if monitoring_duration == 0:
        print("No monitoring data available. Report not generated.")
        return

    # Calculate metrics
    metrics = Metrics(incidents, monitoring_duration, config)

    # Generate report
    reporter = Reporter(monitor, metrics)
    reporter.generate_report(config.report_output_path)

    # Print summary to console
    all_metrics = metrics.calculate_all()
    print("\n" + "=" * 60)
    print("MONITORING SUMMARY")
    print("=" * 60)
    print(f"Monitoring Duration: {reporter.format_duration(monitoring_duration)}")
    print(f"Availability: {all_metrics['availability_percentage']:.4f}%")
    print(f"Total Downtime: {reporter.format_duration(all_metrics['total_downtime'])}")
    print(f"Number of Incidents: {all_metrics['number_of_incidents']}")
    if all_metrics['mttr']:
        print(f"MTTR: {reporter.format_duration(all_metrics['mttr'])}")
    if all_metrics['mtbf']:
        print(f"MTBF: {reporter.format_duration(all_metrics['mtbf'])}")
    print("=" * 60)


if __name__ == "__main__":
    main()

