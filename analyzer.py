"""
Main SOS Report Analyzer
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


class SOSAnalyzer:
    """Main analyzer orchestrator"""

    def __init__(self, sos_path: str):
        self.sos_path = sos_path
        self.parser = None
        self.findings: List[Finding] = []
        self.summary: Dict = {}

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
        print("Usage: python analyzer.py <sos_report_path> [output_json]")
        sys.exit(1)

    sos_path = sys.argv[1]
    output_json = sys.argv[2] if len(sys.argv) > 2 else 'analysis_results.json'

    analyzer = SOSAnalyzer(sos_path)
    analyzer.analyze()
    analyzer.print_summary()
    analyzer.save_results(output_json)
