"""
Main SOS Report Analyzer with Advanced Features
"""
from pathlib import Path
from typing import List, Dict
import json
from utils.sos_parser import SOSParser
from analyzers.disk_analyzer import DiskAnalyzer
from analyzers.filesystem_analyzer import FilesystemAnalyzer
from analyzers.lvm_analyzer import LVMAnalyzer
from analyzers.multipath_analyzer import MultipathAnalyzer
from analyzers.raid_analyzer import RAIDAnalyzer
from analyzers.ceph_analyzer import CephAnalyzer
from analyzers.base_analyzer import Finding

# Import new advanced features
from trend_analyzer import TrendAnalyzer
from reports_generator import ReportGenerator
from performance_metrics import PerformanceMetrics
from ml_analyzer import MLAnalyzer


class SOSAnalyzer:
    """Main analyzer orchestrator with advanced features"""

    def __init__(self, sos_path: str, enable_advanced_features: bool = True):
        self.sos_path = sos_path
        self.parser = None
        self.findings: List[Finding] = []
        self.summary: Dict = {}
        self.enable_advanced_features = enable_advanced_features

        # Initialize advanced features
        if self.enable_advanced_features:
            self.trend_analyzer = TrendAnalyzer()
            self.report_generator = ReportGenerator()
            self.performance_metrics = PerformanceMetrics()
            self.ml_analyzer = MLAnalyzer()

    def analyze(self) -> Dict:
        """Run all analyzers and return results"""
        print(f"Analyzing SOS report: {self.sos_path}")

        # Initialize parser
        self.parser = SOSParser(self.sos_path)
        self.parser.extract()

        print(f"Extracted to: {self.parser.extracted_path}")
        print(f"Hostname: {self.parser.hostname}")

        # Run all analyzers
        analyzers = [
            DiskAnalyzer(self.parser),
            FilesystemAnalyzer(self.parser),
            LVMAnalyzer(self.parser),
            MultipathAnalyzer(self.parser),
            RAIDAnalyzer(self.parser),
            CephAnalyzer(self.parser),
        ]

        all_findings = []
        for analyzer in analyzers:
            print(f"Running {analyzer.__class__.__name__}...")
            findings = analyzer.analyze()
            all_findings.extend(findings)
            print(f"  Found {len(findings)} issues")

        self.findings = all_findings

        # Generate summary
        self._generate_summary()

        # Run advanced features if enabled
        if self.enable_advanced_features:
            self._run_advanced_analysis()

        return self.get_results()

    def _generate_summary(self):
        """Generate analysis summary"""
        severity_counts = {
            'CRITICAL': 0,
            'HIGH': 0,
            'MEDIUM': 0,
            'LOW': 0,
            'INFO': 0
        }

        category_counts = {}

        for finding in self.findings:
            severity_counts[finding.severity] += 1

            if finding.category not in category_counts:
                category_counts[finding.category] = 0
            category_counts[finding.category] += 1

        self.summary = {
            'hostname': self.parser.hostname,
            'sos_path': str(self.sos_path),
            'total_findings': len(self.findings),
            'severity_counts': severity_counts,
            'category_counts': category_counts,
            'critical_issues': severity_counts['CRITICAL'],
            'high_issues': severity_counts['HIGH']
        }

    def _run_advanced_analysis(self):
        """Run advanced analysis features"""
        findings_dict = [f.to_dict() for f in self.findings]

        print("\nRunning advanced analysis...")

        # Add to trend analysis
        self.trend_analyzer.add_analysis(
            findings_dict,
            metadata={'hostname': self.parser.hostname, 'sos_path': str(self.sos_path)}
        )

        # Calculate performance metrics
        self.performance_metrics.add_metrics(
            findings_dict,
            metadata={'hostname': self.parser.hostname}
        )

        # Add to ML training data
        self.ml_analyzer.add_training_sample(
            findings_dict,
            metadata={'hostname': self.parser.hostname}
        )

        # Get ML insights
        ml_insights = self.ml_analyzer.get_ml_insights(findings_dict)

        # Get performance summary
        perf_summary = self.performance_metrics.get_performance_summary()

        # Get trend patterns
        trend_patterns = self.trend_analyzer.detect_patterns()

        # Add to summary
        self.summary['advanced_features'] = {
            'health_score': self.performance_metrics.calculate_health_score(findings_dict),
            'risk_level': perf_summary.get('latest_risk_level', 'UNKNOWN'),
            'ml_insights': ml_insights,
            'performance_summary': perf_summary,
            'trend_patterns': trend_patterns
        }

        print("  Advanced analysis complete")

    def get_results(self) -> Dict:
        """Get analysis results"""
        return {
            'summary': self.summary,
            'findings': [f.to_dict() for f in self.findings]
        }

    def save_results(self, output_path: str):
        """Save results to JSON file"""
        results = self.get_results()
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)

        print(f"Results saved to: {output_file}")

    def generate_report(
        self,
        format: str = 'html',
        output_path: str = None,
        title: str = None
    ):
        """
        Generate formatted report.

        Args:
            format: Report format ('html', 'pdf', 'text')
            output_path: Path to save the report
            title: Custom report title
        """
        if not self.enable_advanced_features:
            print("Advanced features not enabled. Cannot generate report.")
            return

        findings_dict = [f.to_dict() for f in self.findings]

        if not title:
            title = f"SOS Report Analysis - {self.parser.hostname}"

        if not output_path:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            output_path = f"report_{timestamp}.{format}"

        print(f"\nGenerating {format.upper()} report...")

        if format == 'html':
            self.report_generator.generate_html_report(findings_dict, output_path, title)
        elif format == 'pdf':
            success = self.report_generator.generate_pdf_report(findings_dict, output_path, title)
            if not success:
                print("PDF generation failed, HTML report generated instead")
        elif format == 'text':
            self.report_generator.generate_text_report(findings_dict, output_path, title)
        else:
            print(f"Unknown format: {format}")

    def print_summary(self):
        """Print summary to console"""
        print("\n" + "="*60)
        print("ANALYSIS SUMMARY")
        print("="*60)
        print(f"Hostname: {self.summary['hostname']}")
        print(f"Total Findings: {self.summary['total_findings']}")
        print("\nSeverity Breakdown:")
        for severity, count in self.summary['severity_counts'].items():
            if count > 0:
                print(f"  {severity}: {count}")

        print("\nCategory Breakdown:")
        for category, count in self.summary['category_counts'].items():
            print(f"  {category}: {count}")

        # Print advanced features summary if enabled
        if self.enable_advanced_features and 'advanced_features' in self.summary:
            adv = self.summary['advanced_features']
            print("\n" + "="*60)
            print("ADVANCED ANALYSIS")
            print("="*60)
            print(f"Health Score: {adv['health_score']}/100")
            print(f"Risk Level: {adv['risk_level']}")

            # ML Insights
            ml_insights = adv.get('ml_insights', {})
            anomalies = ml_insights.get('anomaly_detection', {})

            if anomalies.get('status') == 'anomalies_detected':
                print(f"\n⚠️  Anomalies Detected: {len(anomalies.get('detected_anomalies', []))}")
                print(f"   Anomaly Score: {anomalies.get('anomaly_score', 0)}")

            predictions = ml_insights.get('failure_predictions', {})
            if predictions.get('failure_predictions'):
                print(f"\n⚠️  Failure Predictions: {len(predictions['failure_predictions'])}")
                for pred in predictions['failure_predictions'][:3]:
                    print(f"   - {pred['type']}: {pred['probability']} probability")

        print("\n" + "="*60)

        # Print critical and high findings
        critical_findings = [f for f in self.findings if f.severity == 'CRITICAL']
        high_findings = [f for f in self.findings if f.severity == 'HIGH']

        if critical_findings:
            print("\nCRITICAL ISSUES:")
            for i, finding in enumerate(critical_findings, 1):
                print(f"\n{i}. {finding.title}")
                print(f"   Category: {finding.category}")
                print(f"   {finding.description}")
                if finding.affected_resources:
                    print(f"   Affected: {', '.join(finding.affected_resources)}")
                print(f"   Recommendation: {finding.recommendation}")

        if high_findings:
            print("\nHIGH PRIORITY ISSUES:")
            for i, finding in enumerate(high_findings, 1):
                print(f"\n{i}. {finding.title}")
                print(f"   Category: {finding.category}")
                print(f"   {finding.description}")
                if finding.affected_resources:
                    print(f"   Affected: {', '.join(finding.affected_resources)}")
                print(f"   Recommendation: {finding.recommendation}")


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print("Usage: python analyzer.py <sos_report_path> [output_json] [--report-format html|pdf|text]")
        sys.exit(1)

    sos_path = sys.argv[1]
    output_json = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else 'analysis_results.json'

    # Check for report format argument
    report_format = None
    if '--report-format' in sys.argv:
        idx = sys.argv.index('--report-format')
        if idx + 1 < len(sys.argv):
            report_format = sys.argv[idx + 1]

    analyzer = SOSAnalyzer(sos_path, enable_advanced_features=True)
    analyzer.analyze()
    analyzer.print_summary()
    analyzer.save_results(output_json)

    # Generate report if requested
    if report_format:
        analyzer.generate_report(format=report_format)