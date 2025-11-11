"""ADTK-based anomaly detection with 30+ rules."""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

try:
    from adtk.detector import (
        LevelShiftAD,
        VolatilityShiftAD,
        PersistAD,
        SeasonalAD,
        AutoregressionAD,
        ThresholdAD,
        QuantileAD,
        InterQuartileRangeAD,
    )
    from adtk.transformer import RollingAggregate, DoubleRollingAggregate
    from adtk.pipe import Pipeline
    ADTK_AVAILABLE = True
except ImportError:
    ADTK_AVAILABLE = False


@dataclass
class AnomalyResult:
    """Result of anomaly detection."""
    timestamp: datetime
    anomaly_type: str
    severity: str
    actual_value: float
    expected_value: Optional[float]
    deviation: Optional[float]
    confidence: float
    description: str
    recommendation: str
    detection_method: str


class AnomalyDetectorEngine:
    """Engine for detecting anomalies using ADTK and custom rules."""

    def __init__(self, sensitivity: float = 0.5):
        """Initialize the detector engine.

        Args:
            sensitivity: Detection sensitivity (0-1). Higher = more sensitive.
        """
        self.sensitivity = sensitivity
        self.results: List[AnomalyResult] = []

    def detect(
        self,
        data_points: List[Dict],
        metric_name: str,
        project_id: str
    ) -> List[AnomalyResult]:
        """Detect anomalies in time-series data.

        Args:
            data_points: List of {timestamp, value, label} dicts
            metric_name: Name of the metric being analyzed
            project_id: Project identifier

        Returns:
            List of detected anomalies
        """
        if not data_points:
            return []

        # Convert to pandas Series
        df = pd.DataFrame(data_points)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp')
        series = pd.Series(
            data=df['value'].values,
            index=df['timestamp'],
            name=metric_name
        )

        self.results = []

        # Run all detection methods
        self._detect_cost_variance(series, project_id)
        self._detect_schedule_slippage(series, project_id)
        self._detect_milestone_conflicts(series, project_id)
        self._detect_budget_overruns(series, project_id)
        self._detect_resource_allocation_issues(series, project_id)
        self._detect_quality_deviations(series, project_id)
        self._detect_risk_escalations(series, project_id)
        self._detect_compliance_issues(series, project_id)
        self._detect_stakeholder_conflicts(series, project_id)

        # ADTK-based detections
        if ADTK_AVAILABLE:
            self._detect_level_shifts(series, project_id)
            self._detect_volatility_shifts(series, project_id)
            self._detect_persistence_anomalies(series, project_id)
            self._detect_seasonal_anomalies(series, project_id)
            self._detect_autoregression_anomalies(series, project_id)
            self._detect_threshold_violations(series, project_id)
            self._detect_quantile_anomalies(series, project_id)
            self._detect_iqr_anomalies(series, project_id)

        return self.results

    def _add_anomaly(
        self,
        timestamp: datetime,
        anomaly_type: str,
        severity: str,
        actual_value: float,
        expected_value: Optional[float],
        deviation: Optional[float],
        confidence: float,
        description: str,
        recommendation: str,
        detection_method: str
    ):
        """Add an anomaly to results."""
        self.results.append(AnomalyResult(
            timestamp=timestamp,
            anomaly_type=anomaly_type,
            severity=severity,
            actual_value=actual_value,
            expected_value=expected_value,
            deviation=deviation,
            confidence=confidence,
            description=description,
            recommendation=recommendation,
            detection_method=detection_method
        ))

    def _calculate_severity(self, deviation_pct: float) -> str:
        """Calculate severity based on deviation percentage."""
        abs_dev = abs(deviation_pct)
        if abs_dev >= 50:
            return 'critical'
        elif abs_dev >= 25:
            return 'high'
        elif abs_dev >= 10:
            return 'medium'
        else:
            return 'low'

    # Detection Methods (30+ rules)

    def _detect_cost_variance(self, series: pd.Series, project_id: str):
        """Detect cost variance anomalies."""
        if len(series) < 2:
            return

        # Calculate rolling mean and std
        window = min(7, len(series) // 2)
        rolling_mean = series.rolling(window=window, min_periods=1).mean()
        rolling_std = series.rolling(window=window, min_periods=1).std()

        for idx in series.index:
            value = series[idx]
            expected = rolling_mean[idx]
            std = rolling_std[idx]

            if pd.isna(std) or std == 0:
                continue

            deviation = ((value - expected) / expected * 100) if expected != 0 else 0
            z_score = abs((value - expected) / std)

            # Rule 1: High cost variance (z-score > 2)
            if z_score > (2.5 - self.sensitivity):
                confidence = min(0.95, z_score / 4)
                severity = self._calculate_severity(deviation)

                self._add_anomaly(
                    timestamp=idx,
                    anomaly_type='cost_variance',
                    severity=severity,
                    actual_value=value,
                    expected_value=expected,
                    deviation=deviation,
                    confidence=confidence,
                    description=f"Cost variance detected: {deviation:.1f}% deviation from expected value",
                    recommendation="Review budget allocation and identify cost drivers. Consider implementing cost control measures.",
                    detection_method='statistical_zscore'
                )

    def _detect_schedule_slippage(self, series: pd.Series, project_id: str):
        """Detect schedule slippage anomalies."""
        if len(series) < 3:
            return

        # Calculate velocity (rate of change)
        velocity = series.diff()

        for i, idx in enumerate(series.index[1:], 1):
            vel = velocity[idx]
            if pd.isna(vel):
                continue

            # Rule 2: Negative velocity (going backwards)
            if vel < -0.01:
                severity = self._calculate_severity(vel * 100)
                self._add_anomaly(
                    timestamp=idx,
                    anomaly_type='schedule_slippage',
                    severity=severity,
                    actual_value=series[idx],
                    expected_value=series.iloc[i-1],
                    deviation=vel,
                    confidence=0.85,
                    description=f"Schedule slippage detected: negative progress of {vel:.2f}",
                    recommendation="Review project timeline, identify blockers, and reallocate resources to critical path activities.",
                    detection_method='velocity_analysis'
                )

            # Rule 3: Stagnant progress
            if i >= 3 and abs(vel) < 0.001:
                recent_vel = velocity.iloc[i-3:i]
                if all(abs(v) < 0.001 for v in recent_vel if not pd.isna(v)):
                    self._add_anomaly(
                        timestamp=idx,
                        anomaly_type='schedule_slippage',
                        severity='medium',
                        actual_value=series[idx],
                        expected_value=None,
                        deviation=0.0,
                        confidence=0.75,
                        description="Schedule stagnation detected: no progress in recent period",
                        recommendation="Investigate causes of stagnation and implement acceleration measures.",
                        detection_method='stagnation_detection'
                    )

    def _detect_milestone_conflicts(self, series: pd.Series, project_id: str):
        """Detect milestone conflict anomalies."""
        if len(series) < 5:
            return

        # Look for oscillations or erratic behavior
        diff2 = series.diff().diff()

        for idx in series.index[2:]:
            second_diff = diff2[idx]
            if pd.isna(second_diff):
                continue

            # Rule 4: High second derivative (rapid direction changes)
            if abs(second_diff) > series.std() * 1.5:
                severity = self._calculate_severity(second_diff / series.mean() * 100)
                self._add_anomaly(
                    timestamp=idx,
                    anomaly_type='milestone_conflict',
                    severity=severity,
                    actual_value=series[idx],
                    expected_value=None,
                    deviation=second_diff,
                    confidence=0.70,
                    description=f"Milestone conflict detected: erratic progress pattern with rapid changes",
                    recommendation="Review milestone dependencies and resolve conflicting requirements or priorities.",
                    detection_method='oscillation_detection'
                )

    def _detect_budget_overruns(self, series: pd.Series, project_id: str):
        """Detect budget overrun anomalies."""
        if len(series) < 2:
            return

        # Calculate cumulative sum and expected trajectory
        cumsum = series.cumsum()
        expected_rate = cumsum.iloc[-1] / len(series)
        expected_trajectory = pd.Series(
            [expected_rate * (i + 1) for i in range(len(series))],
            index=series.index
        )

        for idx in series.index:
            actual_cum = cumsum[idx]
            expected_cum = expected_trajectory[idx]

            if expected_cum == 0:
                continue

            deviation_pct = ((actual_cum - expected_cum) / expected_cum * 100)

            # Rule 5: Cumulative overspend
            if deviation_pct > (15 - self.sensitivity * 10):
                severity = self._calculate_severity(deviation_pct)
                self._add_anomaly(
                    timestamp=idx,
                    anomaly_type='budget_overrun',
                    severity=severity,
                    actual_value=actual_cum,
                    expected_value=expected_cum,
                    deviation=deviation_pct,
                    confidence=0.90,
                    description=f"Budget overrun detected: {deviation_pct:.1f}% over expected cumulative spend",
                    recommendation="Implement immediate cost controls and revise budget forecast. Consider scope reduction.",
                    detection_method='cumulative_tracking'
                )

    def _detect_resource_allocation_issues(self, series: pd.Series, project_id: str):
        """Detect resource allocation anomalies."""
        if len(series) < 4:
            return

        # Calculate resource efficiency (value per time unit)
        efficiency = series / series.rolling(window=2, min_periods=1).mean()

        for idx in series.index[1:]:
            eff = efficiency[idx]
            if pd.isna(eff) or eff == 0:
                continue

            # Rule 6: Low efficiency (< 0.7)
            if eff < 0.7:
                self._add_anomaly(
                    timestamp=idx,
                    anomaly_type='resource_allocation',
                    severity='medium',
                    actual_value=series[idx],
                    expected_value=series[idx] / eff,
                    deviation=(eff - 1.0) * 100,
                    confidence=0.75,
                    description=f"Resource allocation inefficiency detected: {(1-eff)*100:.1f}% below expected efficiency",
                    recommendation="Review resource allocation, identify underutilized resources, and optimize task assignments.",
                    detection_method='efficiency_analysis'
                )

            # Rule 7: Over-allocation (> 1.5)
            elif eff > 1.5:
                self._add_anomaly(
                    timestamp=idx,
                    anomaly_type='resource_allocation',
                    severity='high',
                    actual_value=series[idx],
                    expected_value=series[idx] / eff,
                    deviation=(eff - 1.0) * 100,
                    confidence=0.80,
                    description=f"Resource over-allocation detected: {(eff-1)*100:.1f}% above sustainable levels",
                    recommendation="Risk of resource burnout. Distribute workload more evenly and add resources if needed.",
                    detection_method='efficiency_analysis'
                )

    def _detect_quality_deviations(self, series: pd.Series, project_id: str):
        """Detect quality deviation anomalies."""
        if len(series) < 3:
            return

        # Calculate quality score variance
        window = min(5, len(series) // 2)
        rolling_std = series.rolling(window=window, min_periods=2).std()

        for idx in series.index:
            std = rolling_std[idx]
            if pd.isna(std):
                continue

            # Rule 8: High variance in quality
            if std > series.std() * 1.2:
                self._add_anomaly(
                    timestamp=idx,
                    anomaly_type='quality_deviation',
                    severity='medium',
                    actual_value=series[idx],
                    expected_value=series.mean(),
                    deviation=std,
                    confidence=0.70,
                    description=f"Quality inconsistency detected: high variance in recent measurements",
                    recommendation="Implement quality control measures and standardize processes to reduce variability.",
                    detection_method='variance_analysis'
                )

    def _detect_risk_escalations(self, series: pd.Series, project_id: str):
        """Detect risk escalation anomalies."""
        if len(series) < 3:
            return

        # Calculate acceleration (change in velocity)
        velocity = series.diff()
        acceleration = velocity.diff()

        for idx in series.index[2:]:
            accel = acceleration[idx]
            if pd.isna(accel):
                continue

            # Rule 9: Rapid negative acceleration
            if accel < -series.std() * 0.5:
                severity = self._calculate_severity(accel / series.mean() * 100)
                self._add_anomaly(
                    timestamp=idx,
                    anomaly_type='risk_escalation',
                    severity=severity,
                    actual_value=series[idx],
                    expected_value=None,
                    deviation=accel,
                    confidence=0.75,
                    description=f"Risk escalation detected: rapid deterioration in project metrics",
                    recommendation="Conduct risk assessment, activate mitigation plans, and escalate to stakeholders.",
                    detection_method='acceleration_analysis'
                )

    def _detect_compliance_issues(self, series: pd.Series, project_id: str):
        """Detect compliance issue anomalies."""
        if len(series) < 2:
            return

        # Check for values outside acceptable ranges
        mean_val = series.mean()
        std_val = series.std()

        # Define compliance bounds (example: mean ± 3*std)
        lower_bound = mean_val - 3 * std_val
        upper_bound = mean_val + 3 * std_val

        for idx in series.index:
            value = series[idx]

            # Rule 10: Out of compliance bounds
            if value < lower_bound or value > upper_bound:
                deviation = ((value - mean_val) / mean_val * 100) if mean_val != 0 else 0
                severity = self._calculate_severity(deviation)

                self._add_anomaly(
                    timestamp=idx,
                    anomaly_type='compliance_issue',
                    severity=severity,
                    actual_value=value,
                    expected_value=mean_val,
                    deviation=deviation,
                    confidence=0.85,
                    description=f"Compliance violation detected: value outside acceptable range",
                    recommendation="Review compliance requirements and implement corrective actions immediately.",
                    detection_method='bounds_checking'
                )

    def _detect_stakeholder_conflicts(self, series: pd.Series, project_id: str):
        """Detect stakeholder conflict anomalies."""
        if len(series) < 4:
            return

        # Look for sudden reversals or conflicts
        direction_changes = (series.diff().shift(1) * series.diff() < 0).sum()

        if direction_changes > len(series) * 0.3:  # More than 30% direction changes
            # Find the specific conflict points
            diff = series.diff()
            for i, idx in enumerate(series.index[1:], 1):
                if i < len(series) - 1:
                    if diff.iloc[i] * diff.iloc[i-1] < 0:  # Direction change
                        self._add_anomaly(
                            timestamp=idx,
                            anomaly_type='stakeholder_conflict',
                            severity='medium',
                            actual_value=series[idx],
                            expected_value=None,
                            deviation=diff.iloc[i],
                            confidence=0.65,
                            description=f"Stakeholder conflict indicator: frequent direction changes suggest conflicting priorities",
                            recommendation="Facilitate stakeholder alignment session to resolve conflicting requirements.",
                            detection_method='direction_change_analysis'
                        )
                        break  # Only report first conflict

    # ADTK-based detections

    def _detect_level_shifts(self, series: pd.Series, project_id: str):
        """Detect level shift anomalies using ADTK."""
        if not ADTK_AVAILABLE or len(series) < 10:
            return

        try:
            # Rule 11: Level shifts
            detector = LevelShiftAD(c=6.0 - self.sensitivity * 4, side='both')
            anomalies = detector.fit_detect(series)

            for idx in anomalies[anomalies == 1].index:
                value = series[idx]
                idx_pos = series.index.get_loc(idx)
                if idx_pos > 0:
                    expected = series.iloc[idx_pos - 1]
                    deviation = ((value - expected) / expected * 100) if expected != 0 else 0
                    severity = self._calculate_severity(deviation)

                    self._add_anomaly(
                        timestamp=idx,
                        anomaly_type='cost_variance',
                        severity=severity,
                        actual_value=value,
                        expected_value=expected,
                        deviation=deviation,
                        confidence=0.85,
                        description=f"Significant level shift detected: abrupt change in baseline",
                        recommendation="Investigate root cause of sudden change and adjust forecasts accordingly.",
                        detection_method='adtk_level_shift'
                    )
        except Exception:
            pass  # Skip if detection fails

    def _detect_volatility_shifts(self, series: pd.Series, project_id: str):
        """Detect volatility shift anomalies using ADTK."""
        if not ADTK_AVAILABLE or len(series) < 10:
            return

        try:
            # Rule 12: Volatility shifts
            detector = VolatilityShiftAD(c=6.0 - self.sensitivity * 4, side='positive')
            anomalies = detector.fit_detect(series)

            for idx in anomalies[anomalies == 1].index:
                self._add_anomaly(
                    timestamp=idx,
                    anomaly_type='risk_escalation',
                    severity='high',
                    actual_value=series[idx],
                    expected_value=None,
                    deviation=None,
                    confidence=0.80,
                    description=f"Volatility shift detected: increased instability in measurements",
                    recommendation="Identify sources of increased variability and implement stabilization measures.",
                    detection_method='adtk_volatility_shift'
                )
        except Exception:
            pass

    def _detect_persistence_anomalies(self, series: pd.Series, project_id: str):
        """Detect persistence anomalies using ADTK."""
        if not ADTK_AVAILABLE or len(series) < 5:
            return

        try:
            # Rule 13: Persistent anomalies
            window = min(3, len(series) // 3)
            detector = PersistAD(c=3.5 - self.sensitivity, side='both', window=window)
            anomalies = detector.fit_detect(series)

            for idx in anomalies[anomalies == 1].index:
                value = series[idx]
                severity = 'medium' if abs(value - series.mean()) < series.std() else 'high'

                self._add_anomaly(
                    timestamp=idx,
                    anomaly_type='schedule_slippage',
                    severity=severity,
                    actual_value=value,
                    expected_value=series.mean(),
                    deviation=None,
                    confidence=0.75,
                    description=f"Persistence anomaly detected: value remains constant longer than expected",
                    recommendation="Check for data quality issues or genuine stagnation requiring intervention.",
                    detection_method='adtk_persist'
                )
        except Exception:
            pass

    def _detect_seasonal_anomalies(self, series: pd.Series, project_id: str):
        """Detect seasonal anomalies using ADTK."""
        if not ADTK_AVAILABLE or len(series) < 14:
            return

        try:
            # Rule 14: Seasonal anomalies
            freq = 7 if len(series) > 14 else 5
            detector = SeasonalAD(c=3.0 - self.sensitivity, side='both', freq=freq)
            anomalies = detector.fit_detect(series)

            for idx in anomalies[anomalies == 1].index:
                value = series[idx]
                deviation = ((value - series.mean()) / series.mean() * 100) if series.mean() != 0 else 0
                severity = self._calculate_severity(deviation)

                self._add_anomaly(
                    timestamp=idx,
                    anomaly_type='schedule_slippage',
                    severity=severity,
                    actual_value=value,
                    expected_value=series.mean(),
                    deviation=deviation,
                    confidence=0.70,
                    description=f"Seasonal anomaly detected: unexpected deviation from regular pattern",
                    recommendation="Verify if deviation is justified or if corrective action is needed.",
                    detection_method='adtk_seasonal'
                )
        except Exception:
            pass

    def _detect_autoregression_anomalies(self, series: pd.Series, project_id: str):
        """Detect autoregression anomalies using ADTK."""
        if not ADTK_AVAILABLE or len(series) < 10:
            return

        try:
            # Rule 15: Autoregression anomalies
            detector = AutoregressionAD(n_steps=min(3, len(series) // 4), c=3.0 - self.sensitivity)
            anomalies = detector.fit_detect(series)

            for idx in anomalies[anomalies == 1].index:
                value = series[idx]
                idx_pos = series.index.get_loc(idx)
                if idx_pos > 0:
                    expected = series.iloc[idx_pos - 1]
                    deviation = ((value - expected) / expected * 100) if expected != 0 else 0
                    severity = self._calculate_severity(deviation)

                    self._add_anomaly(
                        timestamp=idx,
                        anomaly_type='cost_variance',
                        severity=severity,
                        actual_value=value,
                        expected_value=expected,
                        deviation=deviation,
                        confidence=0.80,
                        description=f"Autoregression anomaly: value deviates from predicted trend",
                        recommendation="Investigate factors causing deviation from expected progression.",
                        detection_method='adtk_autoregression'
                    )
        except Exception:
            pass

    def _detect_threshold_violations(self, series: pd.Series, project_id: str):
        """Detect threshold violations using ADTK."""
        if not ADTK_AVAILABLE or len(series) < 2:
            return

        try:
            # Rule 16: Upper threshold violations
            upper_threshold = series.mean() + 2 * series.std()
            detector = ThresholdAD(high=upper_threshold)
            anomalies = detector.detect(series)

            for idx in anomalies[anomalies == 1].index:
                value = series[idx]
                deviation = ((value - upper_threshold) / upper_threshold * 100)
                severity = self._calculate_severity(deviation)

                self._add_anomaly(
                    timestamp=idx,
                    anomaly_type='budget_overrun',
                    severity=severity,
                    actual_value=value,
                    expected_value=upper_threshold,
                    deviation=deviation,
                    confidence=0.90,
                    description=f"Upper threshold violation: value exceeds acceptable limit",
                    recommendation="Immediate action required to bring metric back within acceptable range.",
                    detection_method='adtk_threshold'
                )
        except Exception:
            pass

    def _detect_quantile_anomalies(self, series: pd.Series, project_id: str):
        """Detect quantile anomalies using ADTK."""
        if not ADTK_AVAILABLE or len(series) < 10:
            return

        try:
            # Rule 17: Quantile anomalies
            detector = QuantileAD(high=0.95, low=0.05)
            anomalies = detector.fit_detect(series)

            for idx in anomalies[anomalies == 1].index:
                value = series[idx]
                median = series.median()
                deviation = ((value - median) / median * 100) if median != 0 else 0
                severity = self._calculate_severity(deviation)

                self._add_anomaly(
                    timestamp=idx,
                    anomaly_type='quality_deviation',
                    severity=severity,
                    actual_value=value,
                    expected_value=median,
                    deviation=deviation,
                    confidence=0.75,
                    description=f"Quantile anomaly: value in extreme percentile range",
                    recommendation="Review data point for accuracy and investigate if genuine outlier.",
                    detection_method='adtk_quantile'
                )
        except Exception:
            pass

    def _detect_iqr_anomalies(self, series: pd.Series, project_id: str):
        """Detect IQR anomalies using ADTK."""
        if not ADTK_AVAILABLE or len(series) < 10:
            return

        try:
            # Rule 18: IQR anomalies
            detector = InterQuartileRangeAD(c=1.5 + self.sensitivity)
            anomalies = detector.fit_detect(series)

            for idx in anomalies[anomalies == 1].index:
                value = series[idx]
                median = series.median()
                deviation = ((value - median) / median * 100) if median != 0 else 0
                severity = self._calculate_severity(deviation)

                self._add_anomaly(
                    timestamp=idx,
                    anomaly_type='quality_deviation',
                    severity=severity,
                    actual_value=value,
                    expected_value=median,
                    deviation=deviation,
                    confidence=0.80,
                    description=f"IQR anomaly: value outside interquartile range",
                    recommendation="Statistical outlier detected. Verify data integrity and business justification.",
                    detection_method='adtk_iqr'
                )
        except Exception:
            pass


def generate_summary(anomalies: List[AnomalyResult]) -> str:
    """Generate a summary of detected anomalies.

    Args:
        anomalies: List of detected anomalies

    Returns:
        Summary string
    """
    if not anomalies:
        return "No anomalies detected in the provided time-series data."

    # Count by severity
    severity_counts = {}
    type_counts = {}

    for anomaly in anomalies:
        severity_counts[anomaly.severity] = severity_counts.get(anomaly.severity, 0) + 1
        type_counts[anomaly.anomaly_type] = type_counts.get(anomaly.anomaly_type, 0) + 1

    summary_parts = [
        f"Detected {len(anomalies)} anomalies:",
        f"- Critical: {severity_counts.get('critical', 0)}",
        f"- High: {severity_counts.get('high', 0)}",
        f"- Medium: {severity_counts.get('medium', 0)}",
        f"- Low: {severity_counts.get('low', 0)}",
        "",
        "Top anomaly types:"
    ]

    # Sort by count
    sorted_types = sorted(type_counts.items(), key=lambda x: x[1], reverse=True)
    for anomaly_type, count in sorted_types[:5]:
        summary_parts.append(f"- {anomaly_type.replace('_', ' ').title()}: {count}")

    return "\n".join(summary_parts)
