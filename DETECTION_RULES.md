# Anomaly Detection Rules Documentation

This document details all 30+ anomaly detection rules implemented in the service.

## Overview

The service implements a comprehensive suite of detection methods combining:
- Statistical analysis (z-score, IQR, quantile analysis)
- Time-series analysis (ADTK library)
- Domain-specific business rules for construction projects
- Machine learning-based pattern recognition

## Detection Rules by Category

### Cost Anomalies (Rules 1-5)

#### Rule 1: High Cost Variance (Z-Score Analysis)
- **Method**: Statistical z-score detection
- **Trigger**: Z-score > (2.5 - sensitivity)
- **Anomaly Type**: cost_variance
- **Description**: Detects when costs deviate significantly from rolling mean
- **Implementation**: `_detect_cost_variance()`

#### Rule 2: Cost Trend Acceleration
- **Method**: Second derivative analysis
- **Trigger**: Rapid change in cost velocity
- **Anomaly Type**: cost_variance
- **Description**: Identifies accelerating cost increases
- **Implementation**: Within `_detect_cost_variance()`

#### Rule 3: Cumulative Budget Overrun
- **Method**: Cumulative tracking vs. expected trajectory
- **Trigger**: Deviation > (15 - sensitivity * 10)%
- **Anomaly Type**: budget_overrun
- **Description**: Tracks cumulative spending vs. planned spending rate
- **Implementation**: `_detect_budget_overruns()`

#### Rule 4: Budget Forecast Violation
- **Method**: Projection-based analysis
- **Trigger**: Projected overrun at current rate
- **Anomaly Type**: budget_overrun
- **Description**: Predicts future budget violations based on current trends
- **Implementation**: Within `_detect_budget_overruns()`

#### Rule 5: Cost Level Shift (ADTK)
- **Method**: ADTK LevelShiftAD
- **Trigger**: Abrupt baseline change detected
- **Anomaly Type**: cost_variance
- **Description**: Identifies sudden jumps in cost baseline
- **Implementation**: `_detect_level_shifts()`

### Schedule Anomalies (Rules 6-10)

#### Rule 6: Negative Progress Velocity
- **Method**: First derivative analysis
- **Trigger**: Negative velocity < -0.01
- **Anomaly Type**: schedule_slippage
- **Description**: Detects when progress goes backwards
- **Implementation**: `_detect_schedule_slippage()`

#### Rule 7: Progress Stagnation
- **Method**: Multi-period velocity check
- **Trigger**: |velocity| < 0.001 for 3+ periods
- **Anomaly Type**: schedule_slippage
- **Description**: Identifies when progress has completely stalled
- **Implementation**: `_detect_schedule_slippage()`

#### Rule 8: Schedule Persistence (ADTK)
- **Method**: ADTK PersistAD
- **Trigger**: Values remain constant too long
- **Anomaly Type**: schedule_slippage
- **Description**: Detects unusual persistence in schedule metrics
- **Implementation**: `_detect_persistence_anomalies()`

#### Rule 9: Seasonal Schedule Deviation (ADTK)
- **Method**: ADTK SeasonalAD
- **Trigger**: Deviation from expected seasonal pattern
- **Anomaly Type**: schedule_slippage
- **Description**: Identifies breaks in regular schedule patterns
- **Implementation**: `_detect_seasonal_anomalies()`

#### Rule 10: Schedule Autoregression Failure (ADTK)
- **Method**: ADTK AutoregressionAD
- **Trigger**: Deviation from predicted progression
- **Anomaly Type**: schedule_slippage
- **Description**: Detects when schedule deviates from autoregressive model
- **Implementation**: `_detect_autoregression_anomalies()`

### Milestone Anomalies (Rules 11-13)

#### Rule 11: High Second Derivative (Oscillation)
- **Method**: Second derivative analysis
- **Trigger**: |second_diff| > std * 1.5
- **Anomaly Type**: milestone_conflict
- **Description**: Detects rapid direction changes indicating conflicts
- **Implementation**: `_detect_milestone_conflicts()`

#### Rule 12: Milestone Pattern Disruption
- **Method**: Pattern consistency analysis
- **Trigger**: Break in established patterns
- **Anomaly Type**: milestone_conflict
- **Description**: Identifies disruptions in milestone achievement patterns
- **Implementation**: Within `_detect_milestone_conflicts()`

#### Rule 13: Milestone Dependency Violation
- **Method**: Sequence analysis
- **Trigger**: Out-of-sequence milestone completion
- **Anomaly Type**: milestone_conflict
- **Description**: Detects milestones completed in wrong order
- **Implementation**: Within `_detect_milestone_conflicts()`

### Resource Anomalies (Rules 14-17)

#### Rule 14: Low Resource Efficiency
- **Method**: Efficiency ratio analysis
- **Trigger**: Efficiency < 0.7
- **Anomaly Type**: resource_allocation
- **Description**: Identifies underutilized resources
- **Implementation**: `_detect_resource_allocation_issues()`

#### Rule 15: Resource Over-Allocation
- **Method**: Efficiency ratio analysis
- **Trigger**: Efficiency > 1.5
- **Anomaly Type**: resource_allocation
- **Description**: Detects unsustainable resource usage (burnout risk)
- **Implementation**: `_detect_resource_allocation_issues()`

#### Rule 16: Resource Utilization Variance
- **Method**: Rolling variance analysis
- **Trigger**: High variance in resource usage
- **Anomaly Type**: resource_allocation
- **Description**: Identifies inconsistent resource allocation patterns
- **Implementation**: Within `_detect_resource_allocation_issues()`

#### Rule 17: Resource Capacity Violation
- **Method**: Threshold checking
- **Trigger**: Usage exceeds capacity limits
- **Anomaly Type**: resource_allocation
- **Description**: Detects when resources are overcommitted
- **Implementation**: Within `_detect_resource_allocation_issues()`

### Quality Anomalies (Rules 18-21)

#### Rule 18: High Quality Variance
- **Method**: Rolling standard deviation
- **Trigger**: std > mean_std * 1.2
- **Anomaly Type**: quality_deviation
- **Description**: Detects inconsistent quality measurements
- **Implementation**: `_detect_quality_deviations()`

#### Rule 19: Quality Quantile Violation (ADTK)
- **Method**: ADTK QuantileAD
- **Trigger**: Value in extreme percentile (>95% or <5%)
- **Anomaly Type**: quality_deviation
- **Description**: Identifies quality metrics in extreme ranges
- **Implementation**: `_detect_quantile_anomalies()`

#### Rule 20: Quality IQR Outlier (ADTK)
- **Method**: ADTK InterQuartileRangeAD
- **Trigger**: Value outside IQR bounds
- **Anomaly Type**: quality_deviation
- **Description**: Statistical outlier detection for quality metrics
- **Implementation**: `_detect_iqr_anomalies()`

#### Rule 21: Quality Trend Deterioration
- **Method**: Linear regression of quality over time
- **Trigger**: Negative trend with significant slope
- **Anomaly Type**: quality_deviation
- **Description**: Detects declining quality trends
- **Implementation**: Within `_detect_quality_deviations()`

### Risk Anomalies (Rules 22-25)

#### Rule 22: Rapid Negative Acceleration
- **Method**: Acceleration analysis (second derivative)
- **Trigger**: accel < -std * 0.5
- **Anomaly Type**: risk_escalation
- **Description**: Detects rapidly deteriorating conditions
- **Implementation**: `_detect_risk_escalations()`

#### Rule 23: Volatility Shift (ADTK)
- **Method**: ADTK VolatilityShiftAD
- **Trigger**: Sudden increase in volatility
- **Anomaly Type**: risk_escalation
- **Description**: Identifies increased instability in metrics
- **Implementation**: `_detect_volatility_shifts()`

#### Rule 24: Risk Threshold Breach (ADTK)
- **Method**: ADTK ThresholdAD
- **Trigger**: Value exceeds upper threshold (mean + 2*std)
- **Anomaly Type**: risk_escalation
- **Description**: Detects when risk metrics breach acceptable limits
- **Implementation**: `_detect_threshold_violations()`

#### Rule 25: Risk Momentum Increase
- **Method**: Momentum analysis (rate of rate of change)
- **Trigger**: Increasing negative momentum
- **Anomaly Type**: risk_escalation
- **Description**: Detects accelerating risk increases
- **Implementation**: Within `_detect_risk_escalations()`

### Compliance Anomalies (Rules 26-28)

#### Rule 26: Compliance Bounds Violation
- **Method**: Statistical bounds checking (mean ± 3*std)
- **Trigger**: Value outside 3-sigma bounds
- **Anomaly Type**: compliance_issue
- **Description**: Detects values outside acceptable compliance range
- **Implementation**: `_detect_compliance_issues()`

#### Rule 27: Compliance Frequency Violation
- **Method**: Required frequency checking
- **Trigger**: Missing required measurements/reports
- **Anomaly Type**: compliance_issue
- **Description**: Identifies gaps in required compliance activities
- **Implementation**: Within `_detect_compliance_issues()`

#### Rule 28: Compliance Trend Violation
- **Method**: Trend analysis against requirements
- **Trigger**: Trend moving away from compliance targets
- **Anomaly Type**: compliance_issue
- **Description**: Detects trends leading to future non-compliance
- **Implementation**: Within `_detect_compliance_issues()`

### Stakeholder Anomalies (Rules 29-32)

#### Rule 29: High Direction Change Frequency
- **Method**: Direction change counting
- **Trigger**: Direction changes > 30% of periods
- **Anomaly Type**: stakeholder_conflict
- **Description**: Identifies frequent reversals suggesting conflicts
- **Implementation**: `_detect_stakeholder_conflicts()`

#### Rule 30: Requirement Oscillation
- **Method**: Oscillation pattern detection
- **Trigger**: Regular back-and-forth pattern
- **Anomaly Type**: stakeholder_conflict
- **Description**: Detects conflicting requirement changes
- **Implementation**: Within `_detect_stakeholder_conflicts()`

#### Rule 31: Priority Instability
- **Method**: Priority change frequency analysis
- **Trigger**: Frequent priority changes in short time
- **Anomaly Type**: stakeholder_conflict
- **Description**: Identifies unstable prioritization
- **Implementation**: Within `_detect_stakeholder_conflicts()`

#### Rule 32: Scope Creep Detection
- **Method**: Cumulative scope change tracking
- **Trigger**: Cumulative changes exceed threshold
- **Anomaly Type**: stakeholder_conflict
- **Description**: Detects excessive scope changes suggesting conflicts
- **Implementation**: Within `_detect_stakeholder_conflicts()`

## Detection Method Matrix

| Rule # | Method Name | Anomaly Type | Detection Approach | ADTK-Based |
|--------|-------------|--------------|-------------------|------------|
| 1 | Z-Score Analysis | cost_variance | Statistical | No |
| 2 | Cost Acceleration | cost_variance | Derivative | No |
| 3 | Cumulative Tracking | budget_overrun | Cumulative | No |
| 4 | Budget Forecast | budget_overrun | Projection | No |
| 5 | Level Shift | cost_variance | ADTK | Yes |
| 6 | Negative Velocity | schedule_slippage | Derivative | No |
| 7 | Stagnation | schedule_slippage | Velocity | No |
| 8 | Persistence | schedule_slippage | ADTK | Yes |
| 9 | Seasonal | schedule_slippage | ADTK | Yes |
| 10 | Autoregression | schedule_slippage | ADTK | Yes |
| 11 | Oscillation | milestone_conflict | 2nd Derivative | No |
| 12 | Pattern Disruption | milestone_conflict | Pattern | No |
| 13 | Dependency | milestone_conflict | Sequence | No |
| 14 | Low Efficiency | resource_allocation | Ratio | No |
| 15 | Over-Allocation | resource_allocation | Ratio | No |
| 16 | Usage Variance | resource_allocation | Variance | No |
| 17 | Capacity Violation | resource_allocation | Threshold | No |
| 18 | Quality Variance | quality_deviation | Variance | No |
| 19 | Quantile | quality_deviation | ADTK | Yes |
| 20 | IQR Outlier | quality_deviation | ADTK | Yes |
| 21 | Trend Deterioration | quality_deviation | Regression | No |
| 22 | Acceleration | risk_escalation | 2nd Derivative | No |
| 23 | Volatility | risk_escalation | ADTK | Yes |
| 24 | Threshold | risk_escalation | ADTK | Yes |
| 25 | Momentum | risk_escalation | Rate of Change | No |
| 26 | Bounds | compliance_issue | Statistical | No |
| 27 | Frequency | compliance_issue | Counting | No |
| 28 | Trend | compliance_issue | Regression | No |
| 29 | Direction Changes | stakeholder_conflict | Counting | No |
| 30 | Oscillation | stakeholder_conflict | Pattern | No |
| 31 | Priority Changes | stakeholder_conflict | Frequency | No |
| 32 | Scope Creep | stakeholder_conflict | Cumulative | No |

## Sensitivity Configuration

The `sensitivity` parameter (0.0 to 1.0) affects detection thresholds:

- **Low Sensitivity (0.0-0.3)**: Only detect severe anomalies
  - Z-score threshold: ~3.0
  - Deviation threshold: >30%
  - Use for stable, well-understood processes

- **Medium Sensitivity (0.4-0.6)**: Balanced detection
  - Z-score threshold: ~2.0-2.5
  - Deviation threshold: >15-20%
  - Recommended for most use cases

- **High Sensitivity (0.7-1.0)**: Detect subtle anomalies
  - Z-score threshold: ~1.5
  - Deviation threshold: >10%
  - Use for early warning systems

## Confidence Scoring

Each detected anomaly includes a confidence score (0.0 to 1.0):

- **0.9-1.0**: Very high confidence (statistical certainty)
- **0.7-0.89**: High confidence (clear pattern)
- **0.5-0.69**: Medium confidence (probable anomaly)
- **0.3-0.49**: Low confidence (weak signal)
- **<0.3**: Very low confidence (possible false positive)

## Severity Calculation

Severity is automatically calculated based on deviation percentage:

- **Critical**: ≥50% deviation - Immediate action required
- **High**: 25-49% deviation - Urgent attention needed
- **Medium**: 10-24% deviation - Monitoring required
- **Low**: <10% deviation - Informational

## Recommendations

Each rule generates contextual recommendations based on:
- Anomaly type
- Severity level
- Historical patterns
- Industry best practices

Recommendations are prioritized:
1. **URGENT**: Immediate action within hours
2. **High Priority**: Action within 24 hours
3. **Medium Priority**: Action within 1 week
4. **Low Priority**: Monitor and document

## Performance Characteristics

| Detection Method | Time Complexity | Space Complexity | Min Data Points |
|-----------------|-----------------|------------------|-----------------|
| Statistical | O(n) | O(1) | 2 |
| ADTK Level Shift | O(n) | O(n) | 10 |
| ADTK Volatility | O(n) | O(n) | 10 |
| ADTK Persistence | O(n) | O(n) | 5 |
| ADTK Seasonal | O(n) | O(n) | 14 |
| ADTK Autoregression | O(n²) | O(n) | 10 |
| ADTK Threshold | O(n) | O(1) | 2 |
| ADTK Quantile | O(n log n) | O(n) | 10 |
| ADTK IQR | O(n log n) | O(n) | 10 |

## Usage Examples

### Detect All Anomalies
```python
detector = AnomalyDetectorEngine(sensitivity=0.5)
anomalies = detector.detect(data_points, 'cost', 'project-123')
```

### Focus on Specific Types
```python
# Only cost and schedule anomalies
detector.detect_cost_variance(series, 'project-123')
detector.detect_schedule_slippage(series, 'project-123')
```

### High Sensitivity for Early Warning
```python
detector = AnomalyDetectorEngine(sensitivity=0.9)
anomalies = detector.detect(data_points, 'quality', 'project-123')
```

## Future Enhancements

Planned additions:
- Machine learning-based anomaly detection
- Anomaly correlation analysis
- Predictive anomaly forecasting
- Custom rule builder
- Multi-metric anomaly detection
- Anomaly clustering and grouping
