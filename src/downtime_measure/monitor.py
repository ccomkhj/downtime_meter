"""Core monitoring logic for health endpoint checking."""

import time
from datetime import datetime
from typing import List, Optional, Tuple
import httpx
from .config import Config


class Incident:
    """Represents a downtime incident."""

    def __init__(self, start_time: datetime):
        """Initialize a downtime incident."""
        self.start_time = start_time
        self.end_time: Optional[datetime] = None
        self.duration: Optional[float] = None  # in seconds

    def end(self, end_time: datetime):
        """Mark the incident as ended."""
        self.end_time = end_time
        self.duration = (end_time - self.start_time).total_seconds()

    def is_ongoing(self) -> bool:
        """Check if the incident is still ongoing."""
        return self.end_time is None


class Monitor:
    """Monitors a health endpoint and tracks downtime incidents."""

    def __init__(self, config: Config):
        """Initialize the monitor with configuration."""
        self.config = config
        self.incidents: List[Incident] = []
        self.current_incident: Optional[Incident] = None
        self.is_running = False
        self.start_time: Optional[datetime] = None
        self.last_check_time: Optional[datetime] = None
        self.consecutive_failures = 0
        self.total_checks = 0
        self.successful_checks = 0
        self.failed_checks = 0

    def check_health(self) -> Tuple[bool, Optional[float]]:
        """Check the health endpoint and return (is_healthy, response_time)."""
        import time as time_module
        start_time = time_module.time()
        try:
            response = httpx.get(
                self.config.health_endpoint_url,
                timeout=self.config.request_timeout,
            )
            response_time = time_module.time() - start_time
            is_healthy = response.status_code == 200
            return is_healthy, response_time
        except (httpx.RequestError, httpx.TimeoutException, Exception) as e:
            response_time = time_module.time() - start_time
            return False, response_time

    def start(self):
        """Start monitoring."""
        self.is_running = True
        self.start_time = datetime.now()
        print("=" * 80)
        print("DOWNTIME MEASUREMENT SYSTEM")
        print("=" * 80)
        print(f"Monitoring: {self.config.health_endpoint_url}")
        print(f"Check interval: {self.config.check_interval}s")
        print(f"Request timeout: {self.config.request_timeout}s")
        print(f"Failure threshold: {self.config.failure_threshold} consecutive failures")
        print("=" * 80)
        print("Press Ctrl+C to stop and generate report")
        print("=" * 80)
        print()

        try:
            while self.is_running:
                self._perform_check()
                time.sleep(self.config.check_interval)
        except KeyboardInterrupt:
            print("\n\nStopping monitor...")
            self.stop()

    def _perform_check(self):
        """Perform a single health check."""
        check_time = datetime.now()
        self.last_check_time = check_time
        self.total_checks += 1

        is_healthy, response_time = self.check_health()
        timestamp = check_time.strftime('%Y-%m-%d %H:%M:%S')

        if is_healthy:
            self.successful_checks += 1
            self.consecutive_failures = 0

            # If we were down, mark the incident as ended
            if self.current_incident is not None:
                self.current_incident.end(check_time)
                print(
                    f"[{timestamp}] ✓ Service RECOVERED | "
                    f"Downtime: {self.current_incident.duration:.2f}s | "
                    f"Response: {response_time*1000:.0f}ms | "
                    f"Checks: {self.total_checks} (✓{self.successful_checks} ✗{self.failed_checks})"
                )
                self.current_incident = None
            else:
                # Service is up and healthy
                print(
                    f"[{timestamp}] ✓ UP | "
                    f"Response: {response_time*1000:.0f}ms | "
                    f"Checks: {self.total_checks} (✓{self.successful_checks} ✗{self.failed_checks})"
                )
        else:
            self.failed_checks += 1
            self.consecutive_failures += 1

            # Check if we should mark as down
            if (
                self.consecutive_failures >= self.config.failure_threshold
                and self.current_incident is None
            ):
                # Service just went down
                self.current_incident = Incident(check_time)
                self.incidents.append(self.current_incident)
                print(
                    f"[{timestamp}] ✗ Service DOWN | "
                    f"Consecutive failures: {self.consecutive_failures} | "
                    f"Response: {response_time*1000:.0f}ms | "
                    f"Checks: {self.total_checks} (✓{self.successful_checks} ✗{self.failed_checks})"
                )

            # If already down, update the ongoing incident
            elif self.current_incident is not None:
                # Still down
                downtime_so_far = (check_time - self.current_incident.start_time).total_seconds()
                print(
                    f"[{timestamp}] ✗ STILL DOWN | "
                    f"Downtime: {downtime_so_far:.2f}s | "
                    f"Consecutive failures: {self.consecutive_failures} | "
                    f"Response: {response_time*1000:.0f}ms | "
                    f"Checks: {self.total_checks} (✓{self.successful_checks} ✗{self.failed_checks})"
                )
            else:
                # Failed but not yet marked as down (below threshold)
                print(
                    f"[{timestamp}] ⚠ FAILED (not yet down) | "
                    f"Consecutive failures: {self.consecutive_failures}/{self.config.failure_threshold} | "
                    f"Response: {response_time*1000:.0f}ms | "
                    f"Checks: {self.total_checks} (✓{self.successful_checks} ✗{self.failed_checks})"
                )

    def stop(self):
        """Stop monitoring."""
        self.is_running = False

        # If there's an ongoing incident, mark it as ended
        if self.current_incident is not None and self.current_incident.is_ongoing():
            end_time = datetime.now()
            self.current_incident.end(end_time)
            print(
                f"Monitoring stopped. Ongoing incident ended. "
                f"Duration: {self.current_incident.duration:.2f}s"
            )

    def get_incidents(self) -> List[Incident]:
        """Get all recorded incidents."""
        return self.incidents.copy()

    def get_monitoring_duration(self) -> float:
        """Get total monitoring duration in seconds."""
        if self.start_time is None:
            return 0.0
        end_time = self.last_check_time or datetime.now()
        return (end_time - self.start_time).total_seconds()

