"""
Machine Learning Module for SOS Report Analyzer

Provides ML-based anomaly detection and predictive analysis.
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any, Tuple
from collections import defaultdict, Counter
import statistics


class MLAnalyzer:
    """Machine Learning based analyzer for anomaly detection and predictions."""

    def __init__(self, training_data_file: str = "ml_training_data.json"):
        """
        Initialize the ML Analyzer.

        Args:
            training_data_file: Path to file storing training data
        """
        self.training_data_file = training_data_file
        self.training_data = self._load_training_data()
        self.model_stats = self._calculate_model_stats()

    def _load_training_data(self) -> List[Dict[str, Any]]:
        """Load training data from file."""
        if os.path.exists(self.training_data_file):
            try:
                with open(self.training_data_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        return []

    def _save_training_data(self):
        """Save training data to file."""
        try:
            with open(self.training_data_file, 'w') as f:
                json.dump(self.training_data, f, indent=2)
        except IOError as e:
            print(f"Warning: Could not save training data: {e}")

    def _calculate_model_stats(self) -> Dict[str, Any]:
        """Calculate statistics from training data."""
        if not self.training_data:
            return {}

        stats = {
            'total_samples': len(self.training_data),
            'severity_distribution': defaultdict(int),
            'category_distribution': defaultdict(int),
            'issue_patterns': defaultdict(int)
        }

        all_findings_counts = []

        for sample in self.training_data:
            findings = sample.get('findings', [])
            all_findings_counts.append(len(findings))

            for finding in findings:
                stats['severity_distribution'][finding.get('severity', 'UNKNOWN')] += 1
                stats['category_distribution'][finding.get('category', 'UNKNOWN')] += 1

                # Track issue patterns
                issue_key = f"{finding.get('category', 'UNKNOWN')}:{finding.get('severity', 'UNKNOWN')}"
                stats['issue_patterns'][issue_key] += 1

        # Calculate baseline metrics
        if all_findings_counts:
            stats['baseline_findings'] = {
                'mean': statistics.mean(all_findings_counts),
                'median': statistics.median(all_findings_counts),
                'stdev': statistics.stdev(all_findings_counts) if len(all_findings_counts) > 1 else 0
            }

        # Convert defaultdicts to regular dicts
        stats['severity_distribution'] = dict(stats['severity_distribution'])
        stats['category_distribution'] = dict(stats['category_distribution'])
        stats['issue_patterns'] = dict(stats['issue_patterns'])

        return stats

    def add_training_sample(self, findings: List[Dict[str, Any]], metadata: Dict[str, Any] = None):
        """
        Add a new sample to training data.

        Args:
            findings: List of findings from analysis
            metadata: Optional metadata
        """
        sample = {
            'timestamp': datetime.now().isoformat(),
            'findings': findings,
            'findings_count': len(findings),
            'metadata': metadata or {}
        }

        self.training_data.append(sample)
        self._save_training_data()

        # Recalculate stats
        self.model_stats = self._calculate_model_stats()

    def detect_anomalies(self, findings: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Detect anomalies in current findings based on historical patterns.

        Args:
            findings: List of current findings

        Returns:
            Dict containing anomaly detection results
        """
        if not self.model_stats or 'baseline_findings' not in self.model_stats:
            return {
                'status': 'insufficient_data',
                'message': 'Need more training data for anomaly detection'
            }

        anomalies = {
            'timestamp': datetime.now().isoformat(),
            'detected_anomalies': [],
            'anomaly_score': 0.0
        }

        baseline = self.model_stats['baseline_findings']
        current_count = len(findings)

        # Check for unusual number of findings
        mean = baseline['mean']
        stdev = baseline['stdev']

        if stdev > 0:
            z_score = abs((current_count - mean) / stdev)

            if z_score > 2:  # More than 2 standard deviations
                anomalies['detected_anomalies'].append({
                    'type': 'unusual_findings_count',
                    'severity': 'HIGH' if z_score > 3 else 'MEDIUM',
                    'description': f'Unusual number of findings: {current_count} (expected: {mean:.1f} ± {stdev:.1f})',
                    'z_score': round(z_score, 2)
                })
                anomalies['anomaly_score'] += z_score

        # Check for unusual severity distribution
        current_severity = Counter(f.get('severity', 'UNKNOWN') for f in findings)
        expected_severity = self.model_stats['severity_distribution']

        for severity, count in current_severity.items():
            if severity in expected_severity:
                expected_count = expected_severity[severity] / self.model_stats['total_samples']
                expected_ratio = expected_count / mean if mean > 0 else 0
                current_ratio = count / current_count if current_count > 0 else 0

                if current_ratio > expected_ratio * 2:  # More than 2x expected
                    anomalies['detected_anomalies'].append({
                        'type': 'unusual_severity_distribution',
                        'severity': 'MEDIUM',
                        'description': f'Unusually high {severity} severity issues: {count} ({current_ratio*100:.1f}%)',
                        'expected_ratio': f'{expected_ratio*100:.1f}%',
                        'actual_ratio': f'{current_ratio*100:.1f}%'
                    })
                    anomalies['anomaly_score'] += 1.5

        # Check for unusual categories
        current_categories = Counter(f.get('category', 'UNKNOWN') for f in findings)
        expected_categories = set(self.model_stats['category_distribution'].keys())

        for category, count in current_categories.items():
            if category not in expected_categories:
                anomalies['detected_anomalies'].append({
                    'type': 'new_category',
                    'severity': 'MEDIUM',
                    'description': f'New issue category detected: {category} ({count} occurrence(s))',
                    'category': category,
                    'count': count
                })
                anomalies['anomaly_score'] += 1.0

        # Check for rare issue patterns
        for finding in findings:
            issue_key = f"{finding.get('category', 'UNKNOWN')}:{finding.get('severity', 'UNKNOWN')}"

            if issue_key not in self.model_stats['issue_patterns']:
                anomalies['detected_anomalies'].append({
                    'type': 'rare_issue_pattern',
                    'severity': 'LOW',
                    'description': f'Rare issue pattern: {finding.get("category", "Unknown")} with {finding.get("severity", "Unknown")} severity',
                    'pattern': issue_key
                })
                anomalies['anomaly_score'] += 0.5

        # Normalize anomaly score
        if anomalies['detected_anomalies']:
            anomalies['anomaly_score'] = round(anomalies['anomaly_score'], 2)
            anomalies['status'] = 'anomalies_detected'
        else:
            anomalies['status'] = 'normal'

        return anomalies

    def predict_failures(self, findings: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Predict potential system failures based on current findings.

        Args:
            findings: List of current findings

        Returns:
            Dict containing failure predictions
        """
        predictions = {
            'timestamp': datetime.now().isoformat(),
            'failure_predictions': [],
            'risk_level': 'LOW'
        }

        # Check for critical combinations
        severity_counts = Counter(f.get('severity', 'UNKNOWN') for f in findings)
        category_counts = Counter(f.get('category', 'UNKNOWN') for f in findings)

        # Predict storage failures
        storage_critical = sum(1 for f in findings
                              if f.get('severity') == 'CRITICAL'
                              and any(cat in f.get('category', '')
                                    for cat in ['Disk', 'Filesystem', 'LVM', 'RAID']))

        if storage_critical >= 2:
            predictions['failure_predictions'].append({
                'type': 'storage_failure',
                'probability': 'HIGH',
                'description': 'Multiple critical storage issues detected. Storage failure imminent.',
                'recommendation': 'Immediate attention required. Backup data and prepare for storage maintenance.',
                'time_frame': '24-48 hours'
            })
            predictions['risk_level'] = 'CRITICAL'

        # Predict Ceph cluster issues
        ceph_high = sum(1 for f in findings
                       if f.get('severity') in ['CRITICAL', 'HIGH']
                       and 'Ceph' in f.get('category', ''))

        if ceph_high >= 3:
            predictions['failure_predictions'].append({
                'type': 'ceph_cluster_degradation',
                'probability': 'MEDIUM',
                'description': 'Multiple high-severity Ceph issues. Cluster may degrade further.',
                'recommendation': 'Review Ceph cluster health. Check OSD status and placement groups.',
                'time_frame': '1-3 days'
            })
            if predictions['risk_level'] == 'LOW':
                predictions['risk_level'] = 'HIGH'

        # Predict capacity issues
        capacity_warnings = sum(1 for f in findings
                               if 'capacity' in f.get('message', '').lower()
                               or 'usage' in f.get('message', '').lower()
                               or 'full' in f.get('message', '').lower())

        if capacity_warnings >= 3:
            predictions['failure_predictions'].append({
                'type': 'capacity_exhaustion',
                'probability': 'MEDIUM',
                'description': 'Multiple capacity warnings. System may run out of space.',
                'recommendation': 'Plan capacity expansion or cleanup. Monitor disk usage closely.',
                'time_frame': '3-7 days'
            })
            if predictions['risk_level'] not in ['CRITICAL', 'HIGH']:
                predictions['risk_level'] = 'MEDIUM'

        # Predict performance degradation
        if len(findings) > 15 and severity_counts.get('HIGH', 0) >= 5:
            predictions['failure_predictions'].append({
                'type': 'performance_degradation',
                'probability': 'LOW',
                'description': 'High number of issues may impact system performance.',
                'recommendation': 'Monitor system performance metrics. Plan maintenance window.',
                'time_frame': '1-2 weeks'
            })

        return predictions

    def prioritize_issues(self, findings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Use ML to intelligently prioritize issues.

        Args:
            findings: List of findings

        Returns:
            Sorted list of findings with priority scores
        """
        prioritized = []

        for finding in findings:
            priority_score = 0

            # Base score from severity
            severity_scores = {
                'CRITICAL': 100,
                'HIGH': 70,
                'MEDIUM': 40,
                'LOW': 20,
                'INFO': 5
            }
            priority_score += severity_scores.get(finding.get('severity', 'INFO'), 10)

            # Boost score for storage-related issues
            if any(cat in finding.get('category', '') for cat in ['Disk', 'Filesystem', 'RAID', 'LVM']):
                priority_score += 20

            # Boost score for Ceph critical components
            if 'Ceph-OSD' in finding.get('category', '') or 'Ceph-PG' in finding.get('category', ''):
                priority_score += 15

            # Boost score for recurring issues (if in training data)
            if self.model_stats:
                issue_key = f"{finding.get('category', 'UNKNOWN')}:{finding.get('severity', 'UNKNOWN')}"
                if issue_key in self.model_stats.get('issue_patterns', {}):
                    frequency = self.model_stats['issue_patterns'][issue_key]
                    if frequency >= 3:  # Recurring issue
                        priority_score += 10

            # Boost score for capacity-related issues
            message_lower = finding.get('message', '').lower()
            if any(keyword in message_lower for keyword in ['full', 'capacity', '90%', '95%', 'critical']):
                priority_score += 15

            finding_copy = finding.copy()
            finding_copy['priority_score'] = priority_score
            prioritized.append(finding_copy)

        # Sort by priority score (highest first)
        prioritized.sort(key=lambda x: x['priority_score'], reverse=True)

        return prioritized

    def get_ml_insights(self, findings: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get comprehensive ML-based insights.

        Args:
            findings: List of current findings

        Returns:
            Dict containing all ML insights
        """
        insights = {
            'timestamp': datetime.now().isoformat(),
            'anomaly_detection': self.detect_anomalies(findings),
            'failure_predictions': self.predict_failures(findings),
            'prioritized_issues': self.prioritize_issues(findings)[:10],  # Top 10
            'model_stats': {
                'training_samples': len(self.training_data),
                'categories_known': len(self.model_stats.get('category_distribution', {})),
                'patterns_learned': len(self.model_stats.get('issue_patterns', {}))
            }
        }

        return insights
