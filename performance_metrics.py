"""
Performance Metrics Module for SOS Report Analyzer

Tracks and analyzes system performance metrics over time.
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List, Tuple
from collections import defaultdict
import statistics


class PerformanceMetrics:
    """Analyzes and tracks system performance metrics."""

    def __init__(self, metrics_file: str = "performance_metrics.json"):
        """
        Initialize the PerformanceMetrics tracker.

        Args:
            metrics_file: Path to file storing performance metrics
        """
        self.metrics_file = metrics_file
        self.metrics_history = self._load_metrics()

    def _load_metrics(self) -> List[Dict[str, Any]]:
        """Load historical metrics from file."""
        if os.path.exists(self.metrics_file):
            try:
                with open(self.metrics_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        return []

    def _save_metrics(self):
        """Save metrics to file."""
        try:
            with open(self.metrics_file, 'w') as f:
                json.dump(self.metrics_history, f, indent=2)
        except IOError as e:
            print(f"Warning: Could not save metrics: {e}")

    def calculate_health_score(self, findings: List[Dict[str, Any]]) -> float:
        """
        Calculate overall system health score (0-100).

        Args:
            findings: List of findings from analysis

        Returns:
            Health score between 0 (critical) and 100 (perfect health)
        """
        if not findings:
            return 100.0

        # Weight by severity
        severity_weights = {
            'CRITICAL': 20,
            'HIGH': 10,
            'MEDIUM': 5,
            'LOW': 2,
            'INFO': 0.5
        }

        total_penalty = 0
        for finding in findings:
            severity = finding.get('severity', 'INFO')
            penalty = severity_weights.get(severity, 1)
            total_penalty += penalty

        # Calculate score (cap at 0)
        score = max(0, 100 - total_penalty)

        return round(score, 2)

    def calculate_category_scores(self, findings: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Calculate health scores for each category.

        Args:
            findings: List of findings from analysis

        Returns:
            Dict mapping categories to health scores
        """
        category_findings = defaultdict(list)

        for finding in findings:
            category = finding.get('category', 'Unknown')
            category_findings[category].append(finding)

        category_scores = {}
        for category, cat_findings in category_findings.items():
            category_scores[category] = self.calculate_health_score(cat_findings)

        return category_scores

    def calculate_performance_metrics(self, findings: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate comprehensive performance metrics.

        Args:
            findings: List of findings from analysis

        Returns:
            Dict containing performance metrics
        """
        metrics = {
            'timestamp': datetime.now().isoformat(),
            'health_score': self.calculate_health_score(findings),
            'category_scores': self.calculate_category_scores(findings),
            'total_issues': len(findings)
        }

        # Severity breakdown
        severity_counts = defaultdict(int)
        for finding in findings:
            severity_counts[finding.get('severity', 'UNKNOWN')] += 1

        metrics['severity_breakdown'] = dict(severity_counts)

        # Calculate risk level
        if metrics['health_score'] >= 90:
            risk_level = 'LOW'
        elif metrics['health_score'] >= 70:
            risk_level = 'MEDIUM'
        elif metrics['health_score'] >= 50:
            risk_level = 'HIGH'
        else:
            risk_level = 'CRITICAL'

        metrics['risk_level'] = risk_level

        # Identify most problematic categories
        if metrics['category_scores']:
            worst_category = min(metrics['category_scores'].items(), key=lambda x: x[1])
            metrics['most_problematic_category'] = {
                'name': worst_category[0],
                'score': worst_category[1]
            }

        return metrics

    def add_metrics(self, findings: List[Dict[str, Any]], metadata: Dict[str, Any] = None):
        """
        Add new performance metrics to history.

        Args:
            findings: List of findings from analysis
            metadata: Optional metadata
        """
        metrics = self.calculate_performance_metrics(findings)

        if metadata:
            metrics['metadata'] = metadata

        self.metrics_history.append(metrics)
        self._save_metrics()

    def get_health_score_trend(self) -> List[Tuple[str, float]]:
        """
        Get health score trend over time.

        Returns:
            List of (timestamp, score) tuples
        """
        return [(m['timestamp'], m['health_score']) for m in self.metrics_history]

    def get_average_health_score(self, last_n: int = None) -> float:
        """
        Calculate average health score.

        Args:
            last_n: Only consider last N entries (None for all)

        Returns:
            Average health score
        """
        if not self.metrics_history:
            return 100.0

        data = self.metrics_history[-last_n:] if last_n else self.metrics_history
        scores = [m['health_score'] for m in data]

        return round(statistics.mean(scores), 2)

    def get_category_performance(self, category: str) -> Dict[str, Any]:
        """
        Get performance metrics for a specific category.

        Args:
            category: Category name

        Returns:
            Dict containing category performance data
        """
        category_scores = []

        for entry in self.metrics_history:
            scores = entry.get('category_scores', {})
            if category in scores:
                category_scores.append({
                    'timestamp': entry['timestamp'],
                    'score': scores[category]
                })

        if not category_scores:
            return {
                'category': category,
                'status': 'no_data',
                'message': f'No data available for category: {category}'
            }

        scores = [s['score'] for s in category_scores]

        return {
            'category': category,
            'average_score': round(statistics.mean(scores), 2),
            'min_score': min(scores),
            'max_score': max(scores),
            'latest_score': scores[-1],
            'trend': category_scores
        }

    def get_performance_summary(self) -> Dict[str, Any]:
        """
        Get comprehensive performance summary.

        Returns:
            Dict containing performance summary
        """
        if not self.metrics_history:
            return {
                'status': 'no_data',
                'message': 'No performance data available'
            }

        latest = self.metrics_history[-1]

        summary = {
            'latest_health_score': latest['health_score'],
            'latest_risk_level': latest['risk_level'],
            'average_health_score': self.get_average_health_score(),
            'total_analyses': len(self.metrics_history)
        }

        # Calculate trend
        if len(self.metrics_history) >= 2:
            scores = [m['health_score'] for m in self.metrics_history]
            mid = len(scores) // 2
            first_half_avg = statistics.mean(scores[:mid])
            second_half_avg = statistics.mean(scores[mid:])

            if second_half_avg > first_half_avg + 5:
                trend = 'improving'
            elif second_half_avg < first_half_avg - 5:
                trend = 'degrading'
            else:
                trend = 'stable'

            summary['health_trend'] = trend

        # Most problematic categories
        if 'category_scores' in latest:
            sorted_categories = sorted(
                latest['category_scores'].items(),
                key=lambda x: x[1]
            )
            summary['top_issues'] = [
                {'category': cat, 'score': score}
                for cat, score in sorted_categories[:5]
            ]

        return summary

    def generate_benchmark_report(self) -> Dict[str, Any]:
        """
        Generate benchmark report comparing current vs historical performance.

        Returns:
            Dict containing benchmark analysis
        """
        if not self.metrics_history:
            return {
                'status': 'no_data',
                'message': 'Insufficient data for benchmarking'
            }

        latest = self.metrics_history[-1]
        historical_avg = self.get_average_health_score()

        report = {
            'timestamp': datetime.now().isoformat(),
            'current_health_score': latest['health_score'],
            'historical_average': historical_avg,
            'deviation': round(latest['health_score'] - historical_avg, 2)
        }

        # Performance rating
        if latest['health_score'] >= historical_avg:
            report['performance_rating'] = 'Above Average'
        else:
            report['performance_rating'] = 'Below Average'

        # Category benchmarks
        if 'category_scores' in latest:
            category_benchmarks = {}

            for category, current_score in latest['category_scores'].items():
                category_perf = self.get_category_performance(category)

                if category_perf.get('status') != 'no_data':
                    avg_score = category_perf['average_score']
                    category_benchmarks[category] = {
                        'current': current_score,
                        'average': avg_score,
                        'deviation': round(current_score - avg_score, 2),
                        'status': 'above_avg' if current_score >= avg_score else 'below_avg'
                    }

            report['category_benchmarks'] = category_benchmarks

        return report
