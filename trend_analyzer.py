"""
Trend Analysis Module for SOS Report Analyzer

Analyzes historical patterns and trends across multiple SOS reports.
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any, Tuple
from collections import defaultdict
import statistics


class TrendAnalyzer:
    """Analyzes trends across multiple SOS report analyses."""

    def __init__(self, history_file: str = "analysis_history.json"):
        """
        Initialize the TrendAnalyzer.

        Args:
            history_file: Path to file storing historical analysis data
        """
        self.history_file = history_file
        self.history = self._load_history()

    def _load_history(self) -> List[Dict[str, Any]]:
        """Load historical analysis data from file."""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        return []

    def _save_history(self):
        """Save historical analysis data to file."""
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.history, f, indent=2)
        except IOError as e:
            print(f"Warning: Could not save history: {e}")

    def add_analysis(self, findings: List[Dict[str, Any]], metadata: Dict[str, Any] = None):
        """
        Add a new analysis to the history.

        Args:
            findings: List of findings from the analysis
            metadata: Optional metadata about the SOS report
        """
        entry = {
            'timestamp': datetime.now().isoformat(),
            'findings_count': len(findings),
            'findings': findings,
            'metadata': metadata or {}
        }

        # Add severity breakdown
        severity_counts = defaultdict(int)
        category_counts = defaultdict(int)

        for finding in findings:
            severity_counts[finding.get('severity', 'UNKNOWN')] += 1
            category_counts[finding.get('category', 'UNKNOWN')] += 1

        entry['severity_breakdown'] = dict(severity_counts)
        entry['category_breakdown'] = dict(category_counts)

        self.history.append(entry)
        self._save_history()

    def get_severity_trend(self) -> Dict[str, List[Tuple[str, int]]]:
        """
        Get trends for each severity level over time.

        Returns:
            Dict mapping severity levels to list of (timestamp, count) tuples
        """
        trends = defaultdict(list)

        for entry in self.history:
            timestamp = entry['timestamp']
            for severity, count in entry.get('severity_breakdown', {}).items():
                trends[severity].append((timestamp, count))

        return dict(trends)

    def get_category_trend(self) -> Dict[str, List[Tuple[str, int]]]:
        """
        Get trends for each category over time.

        Returns:
            Dict mapping categories to list of (timestamp, count) tuples
        """
        trends = defaultdict(list)

        for entry in self.history:
            timestamp = entry['timestamp']
            for category, count in entry.get('category_breakdown', {}).items():
                trends[category].append((timestamp, count))

        return dict(trends)

    def get_total_findings_trend(self) -> List[Tuple[str, int]]:
        """
        Get trend of total findings over time.

        Returns:
            List of (timestamp, total_count) tuples
        """
        return [(entry['timestamp'], entry['findings_count']) for entry in self.history]

    def detect_patterns(self) -> Dict[str, Any]:
        """
        Detect patterns in the historical data.

        Returns:
            Dict containing detected patterns and insights
        """
        if len(self.history) < 2:
            return {
                'status': 'insufficient_data',
                'message': 'Need at least 2 analyses for pattern detection'
            }

        patterns = {
            'status': 'success',
            'total_analyses': len(self.history),
            'date_range': {
                'first': self.history[0]['timestamp'],
                'last': self.history[-1]['timestamp']
            }
        }

        # Analyze severity trends
        severity_trends = defaultdict(list)
        for entry in self.history:
            for severity, count in entry.get('severity_breakdown', {}).items():
                severity_trends[severity].append(count)

        patterns['severity_patterns'] = {}
        for severity, counts in severity_trends.items():
            if len(counts) >= 2:
                avg = statistics.mean(counts)
                trend = 'stable'

                if len(counts) >= 3:
                    # Simple trend detection: compare first half vs second half
                    mid = len(counts) // 2
                    first_half_avg = statistics.mean(counts[:mid])
                    second_half_avg = statistics.mean(counts[mid:])

                    if second_half_avg > first_half_avg * 1.2:
                        trend = 'increasing'
                    elif second_half_avg < first_half_avg * 0.8:
                        trend = 'decreasing'

                patterns['severity_patterns'][severity] = {
                    'average': round(avg, 2),
                    'min': min(counts),
                    'max': max(counts),
                    'latest': counts[-1],
                    'trend': trend
                }

        # Analyze category trends
        category_trends = defaultdict(list)
        for entry in self.history:
            for category, count in entry.get('category_breakdown', {}).items():
                category_trends[category].append(count)

        patterns['category_patterns'] = {}
        for category, counts in category_trends.items():
            if len(counts) >= 2:
                avg = statistics.mean(counts)
                patterns['category_patterns'][category] = {
                    'average': round(avg, 2),
                    'latest': counts[-1],
                    'occurrences': len(counts)
                }

        # Overall trend
        total_counts = [entry['findings_count'] for entry in self.history]
        patterns['overall'] = {
            'average_findings': round(statistics.mean(total_counts), 2),
            'min_findings': min(total_counts),
            'max_findings': max(total_counts),
            'latest_findings': total_counts[-1]
        }

        return patterns

    def get_recurring_issues(self, min_occurrences: int = 2) -> List[Dict[str, Any]]:
        """
        Find issues that appear repeatedly across analyses.

        Args:
            min_occurrences: Minimum number of times an issue must appear

        Returns:
            List of recurring issues with their frequency
        """
        issue_tracker = defaultdict(int)
        issue_details = {}

        for entry in self.history:
            for finding in entry.get('findings', []):
                # Use message as identifier (could be improved with better hashing)
                issue_key = f"{finding.get('category', 'UNKNOWN')}:{finding.get('message', '')[:50]}"
                issue_tracker[issue_key] += 1

                if issue_key not in issue_details:
                    issue_details[issue_key] = finding

        recurring = []
        for issue_key, count in issue_tracker.items():
            if count >= min_occurrences:
                recurring.append({
                    'issue': issue_details[issue_key],
                    'occurrences': count,
                    'frequency': round(count / len(self.history) * 100, 1)
                })

        # Sort by occurrence count
        recurring.sort(key=lambda x: x['occurrences'], reverse=True)

        return recurring

    def get_summary(self) -> Dict[str, Any]:
        """
        Get a comprehensive summary of trends and patterns.

        Returns:
            Dict containing summary information
        """
        summary = {
            'total_analyses': len(self.history),
            'patterns': self.detect_patterns(),
            'recurring_issues': self.get_recurring_issues()
        }

        if self.history:
            summary['latest_analysis'] = {
                'timestamp': self.history[-1]['timestamp'],
                'findings_count': self.history[-1]['findings_count'],
                'severity_breakdown': self.history[-1].get('severity_breakdown', {})
            }

        return summary
