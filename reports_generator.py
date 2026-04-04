"""
Auto-generated Reports Module for SOS Report Analyzer

Generates professional PDF and HTML reports from analysis results.
"""

import os
from datetime import datetime
from typing import List, Dict, Any
from collections import defaultdict


class ReportGenerator:
    """Generates formatted reports from SOS analysis results."""

    def __init__(self):
        """Initialize the ReportGenerator."""
        self.report_template_html = self._get_html_template()

    def _get_html_template(self) -> str:
        """Get HTML template for reports."""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SOS Report Analysis - {report_title}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
        }}
        .header h1 {{
            margin: 0 0 10px 0;
            font-size: 2.5em;
        }}
        .header .subtitle {{
            font-size: 1.1em;
            opacity: 0.9;
        }}
        .summary {{
            background: white;
            padding: 25px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .summary h2 {{
            color: #667eea;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
            margin-top: 0;
        }}
        .metrics {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .metric {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            border-left: 4px solid #667eea;
        }}
        .metric .value {{
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
            margin: 10px 0;
        }}
        .metric .label {{
            color: #666;
            font-size: 0.9em;
            text-transform: uppercase;
        }}
        .findings {{
            background: white;
            padding: 25px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .findings h2 {{
            color: #667eea;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
            margin-top: 0;
        }}
        .finding {{
            border-left: 4px solid #ddd;
            padding: 15px;
            margin: 15px 0;
            background: #f8f9fa;
            border-radius: 5px;
        }}
        .finding.CRITICAL {{
            border-left-color: #dc3545;
            background: #fff5f5;
        }}
        .finding.HIGH {{
            border-left-color: #fd7e14;
            background: #fff8f0;
        }}
        .finding.MEDIUM {{
            border-left-color: #ffc107;
            background: #fffdf0;
        }}
        .finding.LOW {{
            border-left-color: #0dcaf0;
            background: #f0fbff;
        }}
        .finding.INFO {{
            border-left-color: #6c757d;
            background: #f8f9fa;
        }}
        .finding-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }}
        .severity-badge {{
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 0.85em;
            color: white;
        }}
        .severity-badge.CRITICAL {{ background: #dc3545; }}
        .severity-badge.HIGH {{ background: #fd7e14; }}
        .severity-badge.MEDIUM {{ background: #ffc107; color: #000; }}
        .severity-badge.LOW {{ background: #0dcaf0; }}
        .severity-badge.INFO {{ background: #6c757d; }}
        .category {{
            display: inline-block;
            background: #e9ecef;
            padding: 3px 10px;
            border-radius: 5px;
            font-size: 0.9em;
            color: #495057;
            margin-right: 10px;
        }}
        .recommendations {{
            background: white;
            padding: 25px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .recommendations h2 {{
            color: #667eea;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
            margin-top: 0;
        }}
        .recommendation {{
            padding: 15px;
            margin: 15px 0;
            background: #f0f7ff;
            border-radius: 5px;
            border-left: 4px solid #667eea;
        }}
        .footer {{
            text-align: center;
            color: #666;
            margin-top: 40px;
            padding: 20px;
            border-top: 1px solid #ddd;
        }}
        @media print {{
            body {{ background: white; }}
            .header {{ background: #667eea; }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>{report_title}</h1>
        <div class="subtitle">Generated on {timestamp}</div>
    </div>

    <div class="summary">
        <h2>Executive Summary</h2>
        <div class="metrics">
            {metrics_html}
        </div>
        <p>{executive_summary}</p>
    </div>

    <div class="findings">
        <h2>Detailed Findings</h2>
        {findings_html}
    </div>

    <div class="recommendations">
        <h2>Recommendations</h2>
        {recommendations_html}
    </div>

    <div class="footer">
        Generated by SOS Report Analyzer<br>
        Report ID: {report_id}
    </div>
</body>
</html>
"""

    def generate_executive_summary(self, findings: List[Dict[str, Any]]) -> str:
        """Generate executive summary text."""
        if not findings:
            return "No issues detected. System appears healthy."

        severity_counts = defaultdict(int)
        for finding in findings:
            severity_counts[finding.get('severity', 'UNKNOWN')] += 1

        summary_parts = []

        # Critical issues
        if severity_counts.get('CRITICAL', 0) > 0:
            summary_parts.append(
                f"<strong>CRITICAL:</strong> {severity_counts['CRITICAL']} critical issue(s) "
                "requiring immediate attention."
            )

        # High severity
        if severity_counts.get('HIGH', 0) > 0:
            summary_parts.append(
                f"<strong>HIGH:</strong> {severity_counts['HIGH']} high-severity issue(s) "
                "that should be addressed soon."
            )

        # Medium and Low
        medium_low = severity_counts.get('MEDIUM', 0) + severity_counts.get('LOW', 0)
        if medium_low > 0:
            summary_parts.append(
                f"Additionally, {medium_low} medium/low severity issue(s) were identified."
            )

        if summary_parts:
            return " ".join(summary_parts)
        else:
            return "Minor informational findings detected. No urgent action required."

    def generate_recommendations(self, findings: List[Dict[str, Any]]) -> List[str]:
        """Generate recommendations based on findings."""
        recommendations = []

        severity_counts = defaultdict(int)
        category_counts = defaultdict(int)

        for finding in findings:
            severity_counts[finding.get('severity', 'UNKNOWN')] += 1
            category_counts[finding.get('category', 'UNKNOWN')] += 1

        # Critical recommendations
        if severity_counts.get('CRITICAL', 0) > 0:
            recommendations.append(
                "Immediately investigate and resolve all CRITICAL issues to prevent "
                "system outages or data loss."
            )

        # Category-specific recommendations
        if category_counts.get('Disk', 0) > 0:
            recommendations.append(
                "Review disk usage and I/O errors. Consider expanding storage capacity "
                "or optimizing disk utilization."
            )

        if category_counts.get('Filesystem', 0) > 0:
            recommendations.append(
                "Check filesystem integrity and mount points. Ensure proper backup "
                "procedures are in place."
            )

        if any(cat.startswith('Ceph') for cat in category_counts):
            recommendations.append(
                "Monitor Ceph cluster health closely. Review OSD status, placement group "
                "distribution, and cluster capacity."
            )

        if category_counts.get('LVM', 0) > 0:
            recommendations.append(
                "Review LVM thin pool usage and volume group capacity. Plan for capacity expansion."
            )

        if category_counts.get('RAID', 0) > 0:
            recommendations.append(
                "Check RAID array status and replace any failed disks immediately to maintain redundancy."
            )

        # General recommendations
        if len(findings) > 10:
            recommendations.append(
                "Multiple issues detected. Prioritize based on severity and business impact. "
                "Consider scheduling a comprehensive system health review."
            )

        if not recommendations:
            recommendations.append(
                "Continue monitoring system health regularly. Maintain current maintenance schedules."
            )

        return recommendations

    def generate_html_report(
        self,
        findings: List[Dict[str, Any]],
        output_file: str = None,
        title: str = "SOS Report Analysis"
    ) -> str:
        """
        Generate HTML report from analysis findings.

        Args:
            findings: List of findings from analysis
            output_file: Optional path to save the report
            title: Report title

        Returns:
            HTML content as string
        """
        # Generate metrics
        severity_counts = defaultdict(int)
        category_counts = defaultdict(int)

        for finding in findings:
            severity_counts[finding.get('severity', 'UNKNOWN')] += 1
            category_counts[finding.get('category', 'UNKNOWN')] += 1

        metrics_html = ""
        for severity in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFO']:
            count = severity_counts.get(severity, 0)
            metrics_html += f"""
            <div class="metric">
                <div class="label">{severity}</div>
                <div class="value">{count}</div>
            </div>
            """

        # Add total findings
        metrics_html += f"""
        <div class="metric">
            <div class="label">Total Findings</div>
            <div class="value">{len(findings)}</div>
        </div>
        """

        # Generate findings HTML
        findings_html = ""
        for finding in sorted(findings, key=lambda x: {
            'CRITICAL': 0, 'HIGH': 1, 'MEDIUM': 2, 'LOW': 3, 'INFO': 4
        }.get(x.get('severity', 'INFO'), 5)):
            severity = finding.get('severity', 'INFO')
            category = finding.get('category', 'Unknown')
            message = finding.get('message', '')
            details = finding.get('details', '')

            findings_html += f"""
            <div class="finding {severity}">
                <div class="finding-header">
                    <div>
                        <span class="category">{category}</span>
                    </div>
                    <span class="severity-badge {severity}">{severity}</span>
                </div>
                <div><strong>{message}</strong></div>
                {f'<div style="margin-top: 10px; color: #666;">{details}</div>' if details else ''}
            </div>
            """

        # Generate recommendations
        recommendations = self.generate_recommendations(findings)
        recommendations_html = ""
        for i, rec in enumerate(recommendations, 1):
            recommendations_html += f"""
            <div class="recommendation">
                <strong>{i}.</strong> {rec}
            </div>
            """

        # Generate executive summary
        executive_summary = self.generate_executive_summary(findings)

        # Create report ID
        report_id = datetime.now().strftime("%Y%m%d-%H%M%S")

        # Fill template
        html_content = self.report_template_html.format(
            report_title=title,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            metrics_html=metrics_html,
            executive_summary=executive_summary,
            findings_html=findings_html if findings_html else "<p>No findings to report.</p>",
            recommendations_html=recommendations_html,
            report_id=report_id
        )

        # Save to file if requested
        if output_file:
            try:
                with open(output_file, 'w') as f:
                    f.write(html_content)
                print(f"HTML report saved to: {output_file}")
            except IOError as e:
                print(f"Warning: Could not save report: {e}")

        return html_content

    def generate_pdf_report(
        self,
        findings: List[Dict[str, Any]],
        output_file: str,
        title: str = "SOS Report Analysis"
    ) -> bool:
        """
        Generate PDF report from analysis findings.

        Args:
            findings: List of findings from analysis
            output_file: Path to save the PDF report
            title: Report title

        Returns:
            True if successful, False otherwise
        """
        try:
            # Try to import weasyprint for PDF generation
            import weasyprint

            # Generate HTML first
            html_content = self.generate_html_report(findings, title=title)

            # Convert to PDF
            pdf = weasyprint.HTML(string=html_content).write_pdf()

            with open(output_file, 'wb') as f:
                f.write(pdf)

            print(f"PDF report saved to: {output_file}")
            return True

        except ImportError:
            print("Warning: weasyprint not installed. Install with: pip install weasyprint")
            print("Falling back to HTML report...")

            # Generate HTML instead
            html_file = output_file.replace('.pdf', '.html')
            self.generate_html_report(findings, html_file, title)
            return False

        except Exception as e:
            print(f"Error generating PDF report: {e}")
            return False

    def generate_text_report(
        self,
        findings: List[Dict[str, Any]],
        output_file: str = None,
        title: str = "SOS Report Analysis"
    ) -> str:
        """
        Generate plain text report from analysis findings.

        Args:
            findings: List of findings from analysis
            output_file: Optional path to save the report
            title: Report title

        Returns:
            Text content as string
        """
        lines = []
        lines.append("=" * 80)
        lines.append(title.center(80))
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}".center(80))
        lines.append("=" * 80)
        lines.append("")

        # Summary
        severity_counts = defaultdict(int)
        for finding in findings:
            severity_counts[finding.get('severity', 'UNKNOWN')] += 1

        lines.append("SUMMARY")
        lines.append("-" * 80)
        lines.append(f"Total Findings: {len(findings)}")
        for severity in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFO']:
            count = severity_counts.get(severity, 0)
            lines.append(f"  {severity:12s}: {count}")
        lines.append("")

        # Findings
        lines.append("DETAILED FINDINGS")
        lines.append("-" * 80)

        for i, finding in enumerate(sorted(findings, key=lambda x: {
            'CRITICAL': 0, 'HIGH': 1, 'MEDIUM': 2, 'LOW': 3, 'INFO': 4
        }.get(x.get('severity', 'INFO'), 5)), 1):
            severity = finding.get('severity', 'INFO')
            category = finding.get('category', 'Unknown')
            message = finding.get('message', '')
            details = finding.get('details', '')

            lines.append(f"{i}. [{severity}] {category}")
            lines.append(f"   {message}")
            if details:
                lines.append(f"   Details: {details}")
            lines.append("")

        # Recommendations
        recommendations = self.generate_recommendations(findings)
        lines.append("RECOMMENDATIONS")
        lines.append("-" * 80)
        for i, rec in enumerate(recommendations, 1):
            lines.append(f"{i}. {rec}")
            lines.append("")

        lines.append("=" * 80)

        text_content = "\n".join(lines)

        # Save to file if requested
        if output_file:
            try:
                with open(output_file, 'w') as f:
                    f.write(text_content)
                print(f"Text report saved to: {output_file}")
            except IOError as e:
                print(f"Warning: Could not save report: {e}")

        return text_content
