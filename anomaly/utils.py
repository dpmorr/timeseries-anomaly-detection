"""Utility functions for anomaly detection service."""

from typing import List, Dict, Any
from datetime import datetime, timedelta
import pandas as pd


def validate_time_series(data_points: List[Dict[str, Any]]) -> tuple[bool, str]:
    """Validate time-series data points.

    Args:
        data_points: List of data point dictionaries

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not data_points:
        return False, "Data points list is empty"

    if len(data_points) < 2:
        return False, "At least 2 data points are required"

    # Check for required fields
    for i, point in enumerate(data_points):
        if 'timestamp' not in point:
            return False, f"Data point {i} missing 'timestamp' field"
        if 'value' not in point:
            return False, f"Data point {i} missing 'value' field"

        # Validate types
        try:
            if isinstance(point['timestamp'], str):
                datetime.fromisoformat(point['timestamp'].replace('Z', '+00:00'))
            elif not isinstance(point['timestamp'], datetime):
                return False, f"Data point {i} has invalid timestamp type"
        except (ValueError, AttributeError):
            return False, f"Data point {i} has invalid timestamp format"

        try:
            float(point['value'])
        except (ValueError, TypeError):
            return False, f"Data point {i} has invalid value (must be numeric)"

    # Check for duplicate timestamps
    timestamps = [point['timestamp'] for point in data_points]
    if len(timestamps) != len(set(str(t) for t in timestamps)):
        return False, "Duplicate timestamps found in data"

    return True, ""


def fill_missing_timestamps(
    data_points: List[Dict[str, Any]],
    freq: str = 'D'
) -> List[Dict[str, Any]]:
    """Fill missing timestamps in time-series data.

    Args:
        data_points: List of data point dictionaries
        freq: Frequency string (D=daily, H=hourly, etc.)

    Returns:
        List of data points with filled timestamps
    """
    if not data_points:
        return []

    # Convert to DataFrame
    df = pd.DataFrame(data_points)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values('timestamp')
    df = df.set_index('timestamp')

    # Resample to fill gaps
    df = df.resample(freq).mean()
    df = df.interpolate(method='linear')

    # Convert back to list of dicts
    result = []
    for timestamp, row in df.iterrows():
        result.append({
            'timestamp': timestamp,
            'value': row['value'],
            'label': row.get('label', '')
        })

    return result


def calculate_statistics(values: List[float]) -> Dict[str, float]:
    """Calculate basic statistics for a list of values.

    Args:
        values: List of numeric values

    Returns:
        Dictionary of statistics
    """
    if not values:
        return {}

    series = pd.Series(values)

    return {
        'mean': float(series.mean()),
        'median': float(series.median()),
        'std': float(series.std()),
        'min': float(series.min()),
        'max': float(series.max()),
        'q1': float(series.quantile(0.25)),
        'q3': float(series.quantile(0.75)),
        'iqr': float(series.quantile(0.75) - series.quantile(0.25)),
    }


def detect_data_quality_issues(
    data_points: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """Detect data quality issues in time-series data.

    Args:
        data_points: List of data point dictionaries

    Returns:
        List of detected issues
    """
    issues = []

    if not data_points:
        return issues

    # Extract values
    values = [point['value'] for point in data_points]
    timestamps = [point['timestamp'] for point in data_points]

    # Check for missing values (NaN, None)
    missing_count = sum(1 for v in values if v is None or (isinstance(v, float) and pd.isna(v)))
    if missing_count > 0:
        issues.append({
            'type': 'missing_values',
            'severity': 'medium',
            'description': f"Found {missing_count} missing values",
            'recommendation': 'Consider filling missing values or removing incomplete records'
        })

    # Check for constant values
    if len(set(values)) == 1:
        issues.append({
            'type': 'constant_values',
            'severity': 'high',
            'description': 'All values are identical',
            'recommendation': 'Verify data source - constant values prevent meaningful anomaly detection'
        })

    # Check for time gaps
    if len(timestamps) >= 2:
        df = pd.DataFrame({'timestamp': pd.to_datetime(timestamps)})
        df = df.sort_values('timestamp')
        time_diffs = df['timestamp'].diff().dt.total_seconds().dropna()

        if len(time_diffs) > 0:
            median_diff = time_diffs.median()
            # Check for gaps > 3x the median interval
            large_gaps = (time_diffs > median_diff * 3).sum()

            if large_gaps > 0:
                issues.append({
                    'type': 'time_gaps',
                    'severity': 'low',
                    'description': f"Found {large_gaps} large time gaps in data",
                    'recommendation': 'Consider resampling or filling time gaps for better detection'
                })

    # Check for outliers using IQR method
    stats = calculate_statistics(values)
    if stats:
        iqr = stats['iqr']
        lower_bound = stats['q1'] - 1.5 * iqr
        upper_bound = stats['q3'] + 1.5 * iqr
        outlier_count = sum(1 for v in values if v < lower_bound or v > upper_bound)

        if outlier_count > len(values) * 0.05:  # More than 5% outliers
            issues.append({
                'type': 'high_outlier_rate',
                'severity': 'medium',
                'description': f"High rate of statistical outliers ({outlier_count}/{len(values)})",
                'recommendation': 'Review data for errors or consider preprocessing'
            })

    return issues


def create_recommendation(
    anomaly_type: str,
    severity: str,
    context: Dict[str, Any] = None
) -> str:
    """Create a recommendation based on anomaly type and severity.

    Args:
        anomaly_type: Type of anomaly
        severity: Severity level
        context: Additional context

    Returns:
        Recommendation string
    """
    recommendations = {
        'cost_variance': {
            'critical': 'URGENT: Conduct immediate cost audit. Freeze non-essential spending and escalate to executive team.',
            'high': 'Review budget allocation urgently. Identify cost drivers and implement control measures within 24 hours.',
            'medium': 'Schedule cost review meeting. Analyze variance causes and adjust forecasts accordingly.',
            'low': 'Monitor cost trends. Document variance and include in next status report.',
        },
        'schedule_slippage': {
            'critical': 'URGENT: Activate recovery plan. Reallocate critical resources and expedite critical path activities.',
            'high': 'Immediate action required. Review project timeline, identify blockers, and implement acceleration measures.',
            'medium': 'Schedule recovery meeting. Assess impact on milestones and develop mitigation plan.',
            'low': 'Monitor schedule variance. Document causes and update project plan.',
        },
        'budget_overrun': {
            'critical': 'URGENT: Implement immediate cost controls. Consider scope reduction and secure additional funding.',
            'high': 'Urgent budget review required. Revise financial forecast and implement strict spending controls.',
            'medium': 'Conduct budget analysis. Identify savings opportunities and adjust allocations.',
            'low': 'Monitor budget closely. Review spending patterns in next financial review.',
        },
        'resource_allocation': {
            'critical': 'URGENT: Resource crisis detected. Redistribute workload immediately to prevent burnout.',
            'high': 'Review resource allocation urgently. Balance workload and consider additional resources.',
            'medium': 'Optimize resource distribution. Identify underutilized resources and reassign tasks.',
            'low': 'Monitor resource efficiency. Document patterns for future planning.',
        },
        'quality_deviation': {
            'critical': 'URGENT: Quality emergency. Halt affected work, conduct root cause analysis, implement corrective actions.',
            'high': 'Immediate quality review required. Implement enhanced QC measures and review processes.',
            'medium': 'Schedule quality audit. Standardize processes to reduce variability.',
            'low': 'Monitor quality metrics. Document deviations and review in next quality meeting.',
        },
        'risk_escalation': {
            'critical': 'URGENT: High-risk situation. Activate risk mitigation plans and escalate to stakeholders immediately.',
            'high': 'Immediate risk assessment required. Update risk register and implement mitigation measures.',
            'medium': 'Conduct risk review. Develop contingency plans for identified risks.',
            'low': 'Monitor risk indicators. Update risk register in next review cycle.',
        },
        'compliance_issue': {
            'critical': 'URGENT: Compliance violation detected. Implement corrective actions immediately and notify relevant authorities.',
            'high': 'Urgent compliance review required. Address violations and document corrective actions.',
            'medium': 'Schedule compliance audit. Review requirements and implement necessary changes.',
            'low': 'Monitor compliance metrics. Document issues for next compliance review.',
        },
        'stakeholder_conflict': {
            'critical': 'URGENT: Critical conflict detected. Facilitate emergency stakeholder alignment session.',
            'high': 'Immediate stakeholder meeting required. Resolve conflicting priorities and document agreements.',
            'medium': 'Schedule stakeholder workshop. Align on objectives and clarify requirements.',
            'low': 'Monitor stakeholder feedback. Document concerns for next steering committee meeting.',
        },
        'milestone_conflict': {
            'critical': 'URGENT: Milestone dependencies broken. Conduct emergency planning session to resolve conflicts.',
            'high': 'Immediate milestone review required. Resolve conflicts and update project schedule.',
            'medium': 'Review milestone dependencies. Adjust schedule to eliminate conflicts.',
            'low': 'Monitor milestone progress. Document conflicts for resolution in next planning cycle.',
        },
    }

    # Get recommendation for this type and severity
    type_recs = recommendations.get(anomaly_type, {})
    recommendation = type_recs.get(severity, 'Review and take appropriate action based on project context.')

    return recommendation


def format_anomaly_summary(
    anomalies: List[Any],
    project_id: str,
    metric_name: str
) -> str:
    """Format a detailed summary of anomalies for reporting.

    Args:
        anomalies: List of detected anomalies
        project_id: Project identifier
        metric_name: Metric name

    Returns:
        Formatted summary string
    """
    if not anomalies:
        return f"No anomalies detected for {metric_name} in project {project_id}."

    # Group by severity and type
    by_severity = {}
    by_type = {}

    for anomaly in anomalies:
        severity = anomaly.severity if hasattr(anomaly, 'severity') else anomaly.get('severity')
        anom_type = anomaly.anomaly_type if hasattr(anomaly, 'anomaly_type') else anomaly.get('anomaly_type')

        by_severity[severity] = by_severity.get(severity, 0) + 1
        by_type[anom_type] = by_type.get(anom_type, 0) + 1

    # Build summary
    lines = [
        f"Anomaly Detection Summary: {metric_name}",
        f"Project: {project_id}",
        f"Total Anomalies: {len(anomalies)}",
        "",
        "Severity Breakdown:",
    ]

    for severity in ['critical', 'high', 'medium', 'low']:
        count = by_severity.get(severity, 0)
        if count > 0:
            lines.append(f"  {severity.upper()}: {count}")

    lines.extend([
        "",
        "Top Anomaly Types:",
    ])

    # Sort by count
    sorted_types = sorted(by_type.items(), key=lambda x: x[1], reverse=True)
    for anom_type, count in sorted_types[:5]:
        type_name = anom_type.replace('_', ' ').title()
        lines.append(f"  {type_name}: {count}")

    return "\n".join(lines)
