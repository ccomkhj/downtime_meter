"""Network theory metrics calculations."""

from datetime import datetime
from typing import List, Optional
from .monitor import Incident
from .config import Config


class Metrics:
    """Calculate network theory metrics from monitoring data."""

    def __init__(self, incidents: List[Incident], monitoring_duration: float, config: Config):
        """Initialize metrics calculator."""
        self.incidents = incidents
        self.monitoring_duration = monitoring_duration
        self.config = config

    def calculate_all(self) -> dict:
        """Calculate all metrics and return as dictionary."""
        return {
            "availability_percentage": self.availability_percentage(),
            "downtime_percentage": self.downtime_percentage(),
            "total_downtime": self.total_downtime(),
            "total_uptime": self.total_uptime(),
            "number_of_incidents": self.number_of_incidents(),
            "mttr": self.mttr(),
            "mtbf": self.mtbf(),
            "longest_downtime": self.longest_downtime(),
            "shortest_downtime": self.shortest_downtime(),
            "rto_compliance": self.rto_compliance(),
            "rpo_compliance": self.rpo_compliance(),
            "incidents_exceeding_rto": self.incidents_exceeding_rto(),
            "incidents_exceeding_rpo": self.incidents_exceeding_rpo(),
        }

    def total_downtime(self) -> float:
        """Calculate total downtime in seconds."""
        return sum(
            incident.duration
            for incident in self.incidents
            if incident.duration is not None
        )

    def total_uptime(self) -> float:
        """Calculate total uptime in seconds."""
        return max(0.0, self.monitoring_duration - self.total_downtime())

    def availability_percentage(self) -> float:
        """Calculate availability percentage."""
        if self.monitoring_duration == 0:
            return 0.0
        uptime = self.total_uptime()
        return (uptime / self.monitoring_duration) * 100.0

    def downtime_percentage(self) -> float:
        """Calculate downtime percentage."""
        return 100.0 - self.availability_percentage()

    def number_of_incidents(self) -> int:
        """Get number of downtime incidents."""
        return len(self.incidents)

    def mttr(self) -> Optional[float]:
        """Calculate Mean Time To Recovery (MTTR) in seconds."""
        completed_incidents = [
            incident
            for incident in self.incidents
            if incident.duration is not None
        ]
        if not completed_incidents:
            return None
        total_downtime = sum(incident.duration for incident in completed_incidents)
        return total_downtime / len(completed_incidents)

    def mtbf(self) -> Optional[float]:
        """Calculate Mean Time Between Failures (MTBF) in seconds."""
        if len(self.incidents) < 2:
            return None

        # Calculate time between incidents
        intervals = []
        for i in range(1, len(self.incidents)):
            prev_end = self.incidents[i - 1].end_time
            curr_start = self.incidents[i].start_time
            if prev_end is not None:
                interval = (curr_start - prev_end).total_seconds()
                intervals.append(interval)

        if not intervals:
            return None

        return sum(intervals) / len(intervals)

    def longest_downtime(self) -> Optional[float]:
        """Get longest downtime duration in seconds."""
        durations = [
            incident.duration
            for incident in self.incidents
            if incident.duration is not None
        ]
        return max(durations) if durations else None

    def shortest_downtime(self) -> Optional[float]:
        """Get shortest downtime duration in seconds."""
        durations = [
            incident.duration
            for incident in self.incidents
            if incident.duration is not None
        ]
        return min(durations) if durations else None

    def rto_compliance(self) -> dict:
        """Calculate RTO (Recovery Time Objective) compliance."""
        completed_incidents = [
            incident
            for incident in self.incidents
            if incident.duration is not None
        ]
        if not completed_incidents:
            return {"compliant": 0, "non_compliant": 0, "compliance_rate": 100.0}

        compliant = sum(
            1
            for incident in completed_incidents
            if incident.duration <= self.config.rto_threshold
        )
        non_compliant = len(completed_incidents) - compliant
        compliance_rate = (compliant / len(completed_incidents)) * 100.0

        return {
            "compliant": compliant,
            "non_compliant": non_compliant,
            "compliance_rate": compliance_rate,
            "threshold": self.config.rto_threshold,
        }

    def rpo_compliance(self) -> dict:
        """Calculate RPO (Recovery Point Objective) compliance."""
        completed_incidents = [
            incident
            for incident in self.incidents
            if incident.duration is not None
        ]
        if not completed_incidents:
            return {"compliant": 0, "non_compliant": 0, "compliance_rate": 100.0}

        compliant = sum(
            1
            for incident in completed_incidents
            if incident.duration <= self.config.rpo_threshold
        )
        non_compliant = len(completed_incidents) - compliant
        compliance_rate = (compliant / len(completed_incidents)) * 100.0

        return {
            "compliant": compliant,
            "non_compliant": non_compliant,
            "compliance_rate": compliance_rate,
            "threshold": self.config.rpo_threshold,
        }

    def incidents_exceeding_rto(self) -> List[Incident]:
        """Get list of incidents that exceeded RTO threshold."""
        return [
            incident
            for incident in self.incidents
            if incident.duration is not None
            and incident.duration > self.config.rto_threshold
        ]

    def incidents_exceeding_rpo(self) -> List[Incident]:
        """Get list of incidents that exceeded RPO threshold."""
        return [
            incident
            for incident in self.incidents
            if incident.duration is not None
            and incident.duration > self.config.rpo_threshold
        ]

