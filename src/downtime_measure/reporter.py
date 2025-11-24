"""HTML report generation for downtime metrics."""

from datetime import datetime
from pathlib import Path
from typing import List
from jinja2 import Template
from .monitor import Incident, Monitor
from .metrics import Metrics


class Reporter:
    """Generate HTML reports from monitoring data."""

    HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Downtime Measurement Report</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #f5f5f5;
            color: #333;
            line-height: 1.6;
            padding: 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        header .subtitle {
            opacity: 0.9;
            font-size: 1.1em;
        }
        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .metric-card {
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            transition: transform 0.2s;
        }
        .metric-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.15);
        }
        .metric-card h3 {
            color: #666;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 10px;
        }
        .metric-card .value {
            font-size: 2.5em;
            font-weight: bold;
            color: #333;
        }
        .metric-card .value.good {
            color: #10b981;
        }
        .metric-card .value.warning {
            color: #f59e0b;
        }
        .metric-card .value.bad {
            color: #ef4444;
        }
        .section {
            background: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .section h2 {
            color: #333;
            margin-bottom: 20px;
            font-size: 1.8em;
            border-bottom: 3px solid #667eea;
            padding-bottom: 10px;
        }
        .chart-container {
            position: relative;
            height: 400px;
            margin: 20px 0;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background: #f8f9fa;
            font-weight: 600;
            color: #333;
            text-transform: uppercase;
            font-size: 0.85em;
            letter-spacing: 0.5px;
        }
        tr:hover {
            background: #f8f9fa;
        }
        .badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: 600;
        }
        .badge.success {
            background: #d1fae5;
            color: #065f46;
        }
        .badge.warning {
            background: #fef3c7;
            color: #92400e;
        }
        .badge.danger {
            background: #fee2e2;
            color: #991b1b;
        }
        .metrics-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        .metric-item {
            padding: 15px;
            background: #f8f9fa;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }
        .metric-item strong {
            display: block;
            margin-bottom: 5px;
            color: #333;
        }
        .metric-item span {
            color: #666;
            font-size: 0.9em;
        }
        .no-data {
            text-align: center;
            padding: 40px;
            color: #999;
            font-style: italic;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Downtime Measurement Report</h1>
            <div class="subtitle">Generated on {{ report_time }}</div>
        </header>

        <div class="summary-grid">
            <div class="metric-card">
                <h3>Availability</h3>
                <div class="value {{ availability_class }}">{{ availability_percentage }}%</div>
            </div>
            <div class="metric-card">
                <h3>Total Downtime</h3>
                <div class="value">{{ total_downtime_formatted }}</div>
            </div>
            <div class="metric-card">
                <h3>Incidents</h3>
                <div class="value">{{ number_of_incidents }}</div>
            </div>
            <div class="metric-card">
                <h3>MTTR</h3>
                <div class="value">{{ mttr_formatted }}</div>
            </div>
            <div class="metric-card">
                <h3>MTBF</h3>
                <div class="value">{{ mtbf_formatted }}</div>
            </div>
            <div class="metric-card">
                <h3>RTO Compliance</h3>
                <div class="value {{ rto_class }}">{{ rto_compliance_rate }}%</div>
            </div>
        </div>

        <div class="section">
            <h2>Timeline Visualization</h2>
            <div class="chart-container">
                <canvas id="timelineChart"></canvas>
            </div>
        </div>

        <div class="section">
            <h2>Downtime Incidents</h2>
            {% if incidents %}
            <table>
                <thead>
                    <tr>
                        <th>#</th>
                        <th>Start Time</th>
                        <th>End Time</th>
                        <th>Duration</th>
                        <th>RTO Status</th>
                        <th>RPO Status</th>
                    </tr>
                </thead>
                <tbody>
                    {% for incident in incidents %}
                    <tr>
                        <td>{{ loop.index }}</td>
                        <td>{{ incident.start_time.strftime('%Y-%m-%d %H:%M:%S') }}</td>
                        <td>{{ incident.end_time.strftime('%Y-%m-%d %H:%M:%S') if incident.end_time else 'Ongoing' }}</td>
                        <td>{{ format_duration(incident.duration) if incident.duration else 'N/A' }}</td>
                        <td>
                            {% if incident.duration and incident.duration > rto_threshold %}
                            <span class="badge danger">Exceeded</span>
                            {% elif incident.duration %}
                            <span class="badge success">Within RTO</span>
                            {% else %}
                            <span class="badge warning">N/A</span>
                            {% endif %}
                        </td>
                        <td>
                            {% if incident.duration and incident.duration > rpo_threshold %}
                            <span class="badge danger">Exceeded</span>
                            {% elif incident.duration %}
                            <span class="badge success">Within RPO</span>
                            {% else %}
                            <span class="badge warning">N/A</span>
                            {% endif %}
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
            {% else %}
            <div class="no-data">No downtime incidents recorded. Perfect uptime! 🎉</div>
            {% endif %}
        </div>

        <div class="section">
            <h2>Detailed Metrics</h2>
            <div class="metrics-grid">
                <div class="metric-item">
                    <strong>Availability Percentage</strong>
                    <span>{{ availability_percentage }}%</span>
                </div>
                <div class="metric-item">
                    <strong>Downtime Percentage</strong>
                    <span>{{ downtime_percentage }}%</span>
                </div>
                <div class="metric-item">
                    <strong>Total Monitoring Duration</strong>
                    <span>{{ monitoring_duration_formatted }}</span>
                </div>
                <div class="metric-item">
                    <strong>Total Uptime</strong>
                    <span>{{ total_uptime_formatted }}</span>
                </div>
                <div class="metric-item">
                    <strong>Mean Time To Recovery (MTTR)</strong>
                    <span>{{ mttr_formatted }}</span>
                </div>
                <div class="metric-item">
                    <strong>Mean Time Between Failures (MTBF)</strong>
                    <span>{{ mtbf_formatted }}</span>
                </div>
                <div class="metric-item">
                    <strong>Longest Downtime</strong>
                    <span>{{ longest_downtime_formatted }}</span>
                </div>
                <div class="metric-item">
                    <strong>Shortest Downtime</strong>
                    <span>{{ shortest_downtime_formatted }}</span>
                </div>
                <div class="metric-item">
                    <strong>RTO Threshold</strong>
                    <span>{{ format_duration(rto_threshold) }}</span>
                </div>
                <div class="metric-item">
                    <strong>RPO Threshold</strong>
                    <span>{{ format_duration(rpo_threshold) }}</span>
                </div>
                <div class="metric-item">
                    <strong>RTO Compliance Rate</strong>
                    <span>{{ rto_compliance_rate }}% ({{ rto_compliant }}/{{ rto_total }})</span>
                </div>
                <div class="metric-item">
                    <strong>RPO Compliance Rate</strong>
                    <span>{{ rpo_compliance_rate }}% ({{ rpo_compliant }}/{{ rpo_total }})</span>
                </div>
            </div>
        </div>

        <div class="section">
            <h2>Downtime Duration Distribution</h2>
            <div class="chart-container">
                <canvas id="durationChart"></canvas>
            </div>
        </div>

        <div class="section">
            <h2>Availability Trend</h2>
            <div class="chart-container">
                <canvas id="availabilityChart"></canvas>
            </div>
        </div>
    </div>

    <script>
        // Timeline Chart
        const timelineCtx = document.getElementById('timelineChart').getContext('2d');
        new Chart(timelineCtx, {
            type: 'bar',
            data: {
                labels: {{ timeline_labels | tojson }},
                datasets: [{
                    label: 'Status',
                    data: {{ timeline_data | tojson }},
                    backgroundColor: {{ timeline_colors | tojson }},
                    borderColor: {{ timeline_colors | tojson }},
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 1,
                        ticks: {
                            callback: function(value) {
                                return value === 1 ? 'Up' : 'Down';
                            }
                        }
                    }
                },
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return context.parsed.y === 1 ? 'Service Up' : 'Service Down';
                            }
                        }
                    }
                }
            }
        });

        // Duration Distribution Chart
        const durationCtx = document.getElementById('durationChart').getContext('2d');
        new Chart(durationCtx, {
            type: 'bar',
            data: {
                labels: {{ duration_labels | tojson }},
                datasets: [{
                    label: 'Duration (seconds)',
                    data: {{ duration_data | tojson }},
                    backgroundColor: 'rgba(102, 126, 234, 0.6)',
                    borderColor: 'rgba(102, 126, 234, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });

        // Availability Trend Chart
        const availabilityCtx = document.getElementById('availabilityChart').getContext('2d');
        new Chart(availabilityCtx, {
            type: 'line',
            data: {
                labels: {{ availability_trend_labels | tojson }},
                datasets: [{
                    label: 'Availability %',
                    data: {{ availability_trend_data | tojson }},
                    borderColor: 'rgba(16, 185, 129, 1)',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            callback: function(value) {
                                return value + '%';
                            }
                        }
                    }
                }
            }
        });
    </script>
</body>
</html>
"""

    def __init__(self, monitor: Monitor, metrics: Metrics):
        """Initialize reporter with monitor and metrics."""
        self.monitor = monitor
        self.metrics = metrics

    def format_duration(self, seconds: float) -> str:
        """Format duration in seconds to human-readable string."""
        if seconds is None:
            return "N/A"
        if seconds < 60:
            return f"{seconds:.2f}s"
        elif seconds < 3600:
            minutes = seconds / 60
            return f"{minutes:.2f}m"
        else:
            hours = seconds / 3600
            return f"{hours:.2f}h"

    def generate_report(self, output_path: str):
        """Generate HTML report and save to file."""
        all_metrics = self.metrics.calculate_all()
        incidents = self.monitor.get_incidents()

        # Prepare timeline data
        timeline_labels = []
        timeline_data = []
        timeline_colors = []

        # Create timeline from incidents
        if incidents:
            for incident in incidents:
                if incident.duration is not None:
                    start_str = incident.start_time.strftime("%H:%M:%S")
                    end_str = incident.end_time.strftime("%H:%M:%S") if incident.end_time else "Ongoing"
                    timeline_labels.append(f"{start_str} - {end_str}")
                    timeline_data.append(0)  # Down
                    timeline_colors.append("rgba(239, 68, 68, 0.8)")
        else:
            timeline_labels = ["No incidents"]
            timeline_data = [1]
            timeline_colors = ["rgba(16, 185, 129, 0.8)"]

        # Duration distribution
        durations = [
            incident.duration
            for incident in incidents
            if incident.duration is not None
        ]
        if durations:
            duration_labels = [f"Incident {i+1}" for i in range(len(durations))]
            duration_data = durations
        else:
            duration_labels = ["No incidents"]
            duration_data = [0]

        # Availability trend (simplified - showing overall availability)
        availability_trend_labels = ["Overall"]
        availability_trend_data = [all_metrics["availability_percentage"]]

        # Determine availability class
        availability = all_metrics["availability_percentage"]
        if availability >= 99.9:
            availability_class = "good"
        elif availability >= 99.0:
            availability_class = "warning"
        else:
            availability_class = "bad"

        # RTO compliance class
        rto_compliance = all_metrics["rto_compliance"]
        rto_compliance_rate = rto_compliance.get("compliance_rate", 100.0)
        if rto_compliance_rate >= 95:
            rto_class = "good"
        elif rto_compliance_rate >= 80:
            rto_class = "warning"
        else:
            rto_class = "bad"

        template = Template(self.HTML_TEMPLATE)
        html = template.render(
            report_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            availability_percentage=f"{all_metrics['availability_percentage']:.4f}",
            availability_class=availability_class,
            total_downtime_formatted=self.format_duration(all_metrics["total_downtime"]),
            number_of_incidents=all_metrics["number_of_incidents"],
            mttr_formatted=self.format_duration(all_metrics["mttr"]) if all_metrics["mttr"] else "N/A",
            mtbf_formatted=self.format_duration(all_metrics["mtbf"]) if all_metrics["mtbf"] else "N/A",
            rto_compliance_rate=f"{rto_compliance_rate:.2f}",
            rto_class=rto_class,
            incidents=incidents,
            rto_threshold=self.metrics.config.rto_threshold,
            rpo_threshold=self.metrics.config.rpo_threshold,
            format_duration=self.format_duration,
            downtime_percentage=f"{all_metrics['downtime_percentage']:.4f}",
            monitoring_duration_formatted=self.format_duration(self.metrics.monitoring_duration),
            total_uptime_formatted=self.format_duration(all_metrics["total_uptime"]),
            longest_downtime_formatted=self.format_duration(all_metrics["longest_downtime"]) if all_metrics["longest_downtime"] else "N/A",
            shortest_downtime_formatted=self.format_duration(all_metrics["shortest_downtime"]) if all_metrics["shortest_downtime"] else "N/A",
            rto_compliant=rto_compliance.get("compliant", 0),
            rto_total=rto_compliance.get("compliant", 0) + rto_compliance.get("non_compliant", 0),
            rpo_compliance_data=all_metrics["rpo_compliance"],
            rpo_compliance_rate=f"{all_metrics['rpo_compliance']['compliance_rate']:.2f}",
            rpo_compliant=all_metrics["rpo_compliance"].get("compliant", 0),
            rpo_total=all_metrics["rpo_compliance"].get("compliant", 0) + all_metrics["rpo_compliance"].get("non_compliant", 0),
            timeline_labels=timeline_labels,
            timeline_data=timeline_data,
            timeline_colors=timeline_colors,
            duration_labels=duration_labels,
            duration_data=duration_data,
            availability_trend_labels=availability_trend_labels,
            availability_trend_data=availability_trend_data,
        )

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w") as f:
            f.write(html)

        print(f"\nReport generated: {output_path.absolute()}")

