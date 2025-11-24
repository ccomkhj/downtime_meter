"""Configuration loading and management."""

import toml
from pathlib import Path
from typing import Optional


class Config:
    """Configuration manager for downtime measurement."""

    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration from TOML file."""
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config.toml"
        else:
            config_path = Path(config_path)

        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        with open(config_path, "r") as f:
            self._config = toml.load(f)

    @property
    def health_endpoint_url(self) -> str:
        """Get health endpoint URL."""
        return self._config["monitor"]["health_endpoint_url"]

    @property
    def check_interval(self) -> float:
        """Get check interval in seconds."""
        return float(self._config["monitor"]["check_interval"])

    @property
    def request_timeout(self) -> float:
        """Get request timeout in seconds."""
        return float(self._config["monitor"]["request_timeout"])

    @property
    def failure_threshold(self) -> int:
        """Get failure threshold (consecutive failures before marking as down)."""
        return int(self._config["monitor"]["failure_threshold"])

    @property
    def report_output_path(self) -> str:
        """Get report output path."""
        return self._config["report"]["output_path"]

    @property
    def periodic_report_interval(self) -> float:
        """Get periodic report interval in seconds (0 to disable)."""
        return float(self._config["report"]["periodic_report_interval"])

    @property
    def rto_threshold(self) -> float:
        """Get Recovery Time Objective threshold in seconds."""
        return float(self._config["metrics"]["rto_threshold"])

    @property
    def rpo_threshold(self) -> float:
        """Get Recovery Point Objective threshold in seconds."""
        return float(self._config["metrics"]["rpo_threshold"])

