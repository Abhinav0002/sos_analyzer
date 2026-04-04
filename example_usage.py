#!/usr/bin/env python3
"""
Example usage of the SOS Report Analyzer
"""
from analyzer import SOSAnalyzer
from pathlib import Path


def main():
    """Example analysis workflow"""

    # Example 1: Analyze a SOS report and print summary
    print("Example 1: Basic Analysis")
    print("-" * 60)

    # Replace with your actual SOS report path
    sos_report_path = "/path/to/sosreport-hostname-2024-01-01.tar.xz"

    # Check if file exists
    if not Path(sos_report_path).exists():
        print(f"⚠️  Please update the path in this script to point to an actual SOS report")
        print(f"   Current path: {sos_report_path}")
        print()
        print("Example paths:")
        print("  - /tmp/sosreport-server01-20240101.tar.xz")
        print("  - /var/tmp/sosreport-server01-20240101.tar.gz")
        print("  - /home/user/sosreports/extracted/sosreport-server01-20240101/")
        return

    # Create analyzer
    analyzer = SOSAnalyzer(sos_report_path)

    # Run analysis
    print("Starting analysis...")
    results = analyzer.analyze()

    # Print summary
    analyzer.print_summary()

    # Save results to JSON
    output_file = "analysis_results.json"
    analyzer.save_results(output_file)
    print(f"\nResults saved to: {output_file}")

    print("\n" + "=" * 60)
    print("Example 2: Accessing Results Programmatically")
    print("=" * 60)

    # Access critical findings
    critical_findings = [f for f in analyzer.findings if f.severity == 'CRITICAL']

    if critical_findings:
        print(f"\nFound {len(critical_findings)} critical issues:")
        for finding in critical_findings:
            print(f"\n  • {finding.title}")
            print(f"    Category: {finding.category}")
            print(f"    Description: {finding.description}")
            if finding.affected_resources:
                print(f"    Affected: {', '.join(finding.affected_resources)}")
    else:
        print("\n✅ No critical issues found!")

    # Category breakdown
    print("\n" + "=" * 60)
    print("Example 3: Category Analysis")
    print("=" * 60)

    categories = {}
    for finding in analyzer.findings:
        if finding.category not in categories:
            categories[finding.category] = []
        categories[finding.category].append(finding)

    for category, findings in categories.items():
        print(f"\n{category}: {len(findings)} findings")
        for severity in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFO']:
            count = len([f for f in findings if f.severity == severity])
            if count > 0:
                print(f"  - {severity}: {count}")

    # Example of filtering findings
    print("\n" + "=" * 60)
    print("Example 4: Custom Filtering")
    print("=" * 60)

    # Find all disk-related high severity issues
    disk_high_issues = [
        f for f in analyzer.findings
        if f.category == 'Disk' and f.severity in ['CRITICAL', 'HIGH']
    ]

    if disk_high_issues:
        print(f"\nFound {len(disk_high_issues)} critical/high disk issues:")
        for finding in disk_high_issues:
            print(f"  • {finding.title}: {finding.description}")
    else:
        print("\n✅ No critical/high disk issues found!")

    print("\n" + "=" * 60)
    print("Next Steps:")
    print("=" * 60)
    print(f"1. Review the analysis results in: {output_file}")
    print(f"2. Launch the dashboard: ./run_dashboard.sh")
    print(f"3. Load the results in the dashboard for interactive exploration")
    print()


if __name__ == '__main__':
    main()
