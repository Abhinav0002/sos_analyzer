"""
SOS Report Analyzer Dashboard with Advanced Features
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from analyzer import SOSAnalyzer
from trend_analyzer import TrendAnalyzer
from reports_generator import ReportGenerator
from performance_metrics import PerformanceMetrics
from ml_analyzer import MLAnalyzer


# Page configuration
st.set_page_config(
    page_title="SOS Report Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .severity-critical {
        background-color: #ff4444;
        color: white;
        padding: 5px 10px;
        border-radius: 5px;
        font-weight: bold;
    }
    .severity-high {
        background-color: #ff8800;
        color: white;
        padding: 5px 10px;
        border-radius: 5px;
        font-weight: bold;
    }
    .severity-medium {
        background-color: #ffbb33;
        color: white;
        padding: 5px 10px;
        border-radius: 5px;
        font-weight: bold;
    }
    .severity-low {
        background-color: #00C851;
        color: white;
        padding: 5px 10px;
        border-radius: 5px;
        font-weight: bold;
    }
    .severity-info {
        background-color: #33b5e5;
        color: white;
        padding: 5px 10px;
        border-radius: 5px;
        font-weight: bold;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .health-score {
        font-size: 3em;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


def analyze_sos_report(sos_path, enable_advanced=True):
    """Analyze SOS report and return results"""
    with st.spinner('Analyzing SOS report... This may take a few minutes.'):
        analyzer = SOSAnalyzer(sos_path, enable_advanced_features=enable_advanced)
        results = analyzer.analyze()
        return results, analyzer


def load_results(json_path):
    """Load results from JSON file"""
    with open(json_path, 'r') as f:
        return json.load(f)


def severity_badge(severity):
    """Create HTML badge for severity"""
    return f'<span class="severity-{severity.lower()}">{severity}</span>'


def render_summary(summary):
    """Render summary section"""
    st.header("📊 Analysis Summary")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Findings", summary['total_findings'])

    with col2:
        st.metric("Critical Issues", summary['critical_issues'],
                 delta=None if summary['critical_issues'] == 0 else "Action Required",
                 delta_color="inverse")

    with col3:
        st.metric("High Priority", summary['high_issues'])

    with col4:
        st.metric("Hostname", summary.get('hostname', 'Unknown'))

    # Advanced features summary
    if 'advanced_features' in summary:
        st.divider()
        st.subheader("🎯 Advanced Analysis")

        adv = summary['advanced_features']

        col1, col2, col3 = st.columns(3)

        with col1:
            health_score = adv.get('health_score', 0)
            st.markdown(f"""
            <div class="metric-card">
                <div>Health Score</div>
                <div class="health-score">{health_score}</div>
                <div>out of 100</div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            risk_level = adv.get('risk_level', 'UNKNOWN')
            risk_color = {
                'LOW': '🟢',
                'MEDIUM': '🟡',
                'HIGH': '🟠',
                'CRITICAL': '🔴'
            }.get(risk_level, '⚪')
            st.metric("Risk Level", f"{risk_color} {risk_level}")

        with col3:
            ml_insights = adv.get('ml_insights', {})
            anomaly_status = ml_insights.get('anomaly_detection', {}).get('status', 'unknown')
            anomaly_icon = '⚠️' if anomaly_status == 'anomalies_detected' else '✅'
            st.metric("Anomaly Status", f"{anomaly_icon} {anomaly_status.replace('_', ' ').title()}")

    # Severity distribution chart
    st.divider()
    st.subheader("Severity Distribution")

    severity_data = summary['severity_counts']
    df_severity = pd.DataFrame({
        'Severity': list(severity_data.keys()),
        'Count': list(severity_data.values())
    })

    fig = px.pie(df_severity, names='Severity', values='Count',
                 color='Severity',
                 color_discrete_map={
                     'CRITICAL': '#ff4444',
                     'HIGH': '#ff8800',
                     'MEDIUM': '#ffbb33',
                     'LOW': '#00C851',
                     'INFO': '#33b5e5'
                 })
    st.plotly_chart(fig, use_container_width=True)

    # Category breakdown
    st.subheader("Category Breakdown")

    category_data = summary['category_counts']
    df_category = pd.DataFrame({
        'Category': list(category_data.keys()),
        'Count': list(category_data.values())
    }).sort_values('Count', ascending=True)

    fig = px.bar(df_category, x='Count', y='Category', orientation='h',
                 color='Count', color_continuous_scale='Viridis')
    st.plotly_chart(fig, use_container_width=True)


def render_findings(findings):
    """Render findings section"""
    st.header("🔍 Detailed Findings")

    # Filters
    col1, col2 = st.columns(2)

    with col1:
        severity_filter = st.multiselect(
            "Filter by Severity",
            options=['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFO'],
            default=['CRITICAL', 'HIGH']
        )

    with col2:
        categories = list(set([f.get('category', 'Unknown') for f in findings]))
        category_filter = st.multiselect(
            "Filter by Category",
            options=categories,
            default=categories
        )

    # Filter findings
    filtered_findings = [
        f for f in findings
        if f.get('severity') in severity_filter
        and f.get('category') in category_filter
    ]

    st.write(f"Showing {len(filtered_findings)} of {len(findings)} findings")

    # Display findings
    for i, finding in enumerate(filtered_findings):
        with st.expander(
            f"{severity_badge(finding.get('severity', 'INFO'))} "
            f"[{finding.get('category', 'Unknown')}] {finding.get('message', 'No message')}",
            expanded=(i < 5)  # Expand first 5
        ):
            st.markdown(f"**Details:** {finding.get('details', 'No details available')}")

            if finding.get('affected_resources'):
                st.markdown(f"**Affected Resources:**")
                for resource in finding['affected_resources']:
                    st.markdown(f"- {resource}")

            if finding.get('recommendation'):
                st.info(f"💡 **Recommendation:** {finding['recommendation']}")

            if 'priority_score' in finding:
                st.caption(f"Priority Score: {finding['priority_score']}")


def render_trend_analysis():
    """Render trend analysis tab"""
    st.header("📈 Trend Analysis")

    try:
        trend_analyzer = TrendAnalyzer()

        if not trend_analyzer.history:
            st.warning("No historical data available. Analyze more SOS reports to see trends.")
            return

        # Summary
        summary = trend_analyzer.get_summary()

        st.metric("Total Analyses", summary['total_analyses'])

        # Severity trend
        st.subheader("Severity Trend Over Time")
        severity_trends = trend_analyzer.get_severity_trend()

        if severity_trends:
            df_trends = []
            for severity, data_points in severity_trends.items():
                for timestamp, count in data_points:
                    df_trends.append({
                        'Timestamp': timestamp,
                        'Severity': severity,
                        'Count': count
                    })

            df_trends = pd.DataFrame(df_trends)
            fig = px.line(df_trends, x='Timestamp', y='Count', color='Severity',
                         markers=True)
            st.plotly_chart(fig, use_container_width=True)

        # Patterns
        st.subheader("Detected Patterns")
        patterns = summary.get('patterns', {})

        if patterns.get('status') == 'success':
            severity_patterns = patterns.get('severity_patterns', {})

            for severity, pattern in severity_patterns.items():
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric(f"{severity} Average", pattern['average'])
                with col2:
                    st.metric(f"{severity} Latest", pattern['latest'])
                with col3:
                    st.metric(f"{severity} Trend", pattern['trend'])
                with col4:
                    st.metric(f"{severity} Range", f"{pattern['min']}-{pattern['max']}")

        # Recurring issues
        st.subheader("Recurring Issues")
        recurring = summary.get('recurring_issues', [])

        if recurring:
            for issue in recurring[:10]:  # Top 10
                st.warning(f"**{issue['issue'].get('category', 'Unknown')}:** "
                          f"{issue['issue'].get('message', 'No message')} "
                          f"(Occurred {issue['occurrences']} times - {issue['frequency']}%)")
        else:
            st.info("No recurring issues detected")

    except Exception as e:
        st.error(f"Error loading trend analysis: {str(e)}")


def render_performance_metrics():
    """Render performance metrics tab"""
    st.header("⚡ Performance Metrics")

    try:
        perf_metrics = PerformanceMetrics()

        if not perf_metrics.metrics_history:
            st.warning("No performance data available. Analyze SOS reports to track performance.")
            return

        # Summary
        summary = perf_metrics.get_performance_summary()

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Latest Health Score", summary.get('latest_health_score', 0))

        with col2:
            st.metric("Average Health Score", summary.get('average_health_score', 0))

        with col3:
            trend = summary.get('health_trend', 'stable')
            trend_icon = '📈' if trend == 'improving' else ('📉' if trend == 'degrading' else '➡️')
            st.metric("Health Trend", f"{trend_icon} {trend.title()}")

        # Health score trend
        st.subheader("Health Score Over Time")
        health_trend = perf_metrics.get_health_score_trend()

        if health_trend:
            df = pd.DataFrame(health_trend, columns=['Timestamp', 'Health Score'])
            fig = px.line(df, x='Timestamp', y='Health Score', markers=True)
            fig.add_hline(y=70, line_dash="dash", line_color="orange",
                         annotation_text="Warning Threshold")
            fig.add_hline(y=50, line_dash="dash", line_color="red",
                         annotation_text="Critical Threshold")
            st.plotly_chart(fig, use_container_width=True)

        # Benchmark report
        st.subheader("Performance Benchmark")
        benchmark = perf_metrics.generate_benchmark_report()

        if benchmark.get('status') != 'no_data':
            col1, col2 = st.columns(2)

            with col1:
                st.metric("Current Health Score", benchmark['current_health_score'])
                st.metric("Historical Average", benchmark['historical_average'])

            with col2:
                deviation = benchmark['deviation']
                st.metric("Deviation from Average", f"{deviation:+.2f}")
                st.metric("Performance Rating", benchmark['performance_rating'])

            # Category benchmarks
            if 'category_benchmarks' in benchmark:
                st.subheader("Category Performance")

                df_cat = []
                for category, data in benchmark['category_benchmarks'].items():
                    df_cat.append({
                        'Category': category,
                        'Current': data['current'],
                        'Average': data['average'],
                        'Deviation': data['deviation'],
                        'Status': data['status']
                    })

                df_cat = pd.DataFrame(df_cat)
                st.dataframe(df_cat, use_container_width=True)

    except Exception as e:
        st.error(f"Error loading performance metrics: {str(e)}")


def render_ml_insights(results):
    """Render ML insights tab"""
    st.header("🤖 Machine Learning Insights")

    if 'advanced_features' not in results['summary']:
        st.warning("Advanced features not enabled for this analysis.")
        return

    ml_insights = results['summary']['advanced_features'].get('ml_insights', {})

    # Anomaly Detection
    st.subheader("🔍 Anomaly Detection")
    anomalies = ml_insights.get('anomaly_detection', {})

    if anomalies.get('status') == 'anomalies_detected':
        st.warning(f"**Anomalies Detected!** Anomaly Score: {anomalies.get('anomaly_score', 0)}")

        for anomaly in anomalies.get('detected_anomalies', []):
            with st.expander(f"{anomaly['type']} - {anomaly['severity']}"):
                st.write(anomaly['description'])
                for key, value in anomaly.items():
                    if key not in ['type', 'severity', 'description']:
                        st.caption(f"{key}: {value}")
    else:
        st.success("✅ No anomalies detected. System behavior is within normal parameters.")

    # Failure Predictions
    st.subheader("🔮 Failure Predictions")
    predictions = ml_insights.get('failure_predictions', {})

    if predictions.get('failure_predictions'):
        st.error(f"**Risk Level: {predictions.get('risk_level', 'UNKNOWN')}**")

        for pred in predictions['failure_predictions']:
            with st.expander(f"{pred['type']} - {pred['probability']} Probability"):
                st.write(f"**Description:** {pred['description']}")
                st.info(f"**Recommendation:** {pred['recommendation']}")
                st.caption(f"**Time Frame:** {pred['time_frame']}")
    else:
        st.success("✅ No immediate failure risks detected.")

    # Prioritized Issues
    st.subheader("🎯 ML-Prioritized Issues")
    prioritized = ml_insights.get('prioritized_issues', [])

    if prioritized:
        st.write("Top 10 issues by ML priority score:")

        df = pd.DataFrame([{
            'Priority': i + 1,
            'Score': issue.get('priority_score', 0),
            'Severity': issue.get('severity', 'UNKNOWN'),
            'Category': issue.get('category', 'Unknown'),
            'Message': issue.get('message', '')[:60] + '...' if len(issue.get('message', '')) > 60 else issue.get('message', '')
        } for i, issue in enumerate(prioritized)])

        st.dataframe(df, use_container_width=True)

    # Model Stats
    st.subheader("📊 ML Model Statistics")
    model_stats = ml_insights.get('model_stats', {})

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Training Samples", model_stats.get('training_samples', 0))

    with col2:
        st.metric("Categories Known", model_stats.get('categories_known', 0))

    with col3:
        st.metric("Patterns Learned", model_stats.get('patterns_learned', 0))


def render_report_generation(analyzer):
    """Render report generation tab"""
    st.header("📄 Report Generation")

    st.write("Generate professional reports from your analysis.")

    col1, col2 = st.columns(2)

    with col1:
        report_format = st.selectbox(
            "Report Format",
            ["HTML", "PDF", "Text"]
        )

    with col2:
        report_title = st.text_input(
            "Report Title",
            value=f"SOS Report Analysis - {datetime.now().strftime('%Y-%m-%d')}"
        )

    if st.button("Generate Report", type="primary"):
        try:
            with st.spinner(f"Generating {report_format} report..."):
                output_file = f"report_{datetime.now().strftime('%Y%m%d-%H%M%S')}.{report_format.lower()}"
                analyzer.generate_report(
                    format=report_format.lower(),
                    output_path=output_file,
                    title=report_title
                )

            st.success(f"✅ Report generated successfully: {output_file}")

            # Offer download
            if Path(output_file).exists():
                with open(output_file, 'rb') as f:
                    st.download_button(
                        label=f"📥 Download {report_format} Report",
                        data=f.read(),
                        file_name=output_file,
                        mime="text/html" if report_format == "HTML" else ("application/pdf" if report_format == "PDF" else "text/plain")
                    )
        except Exception as e:
            st.error(f"Error generating report: {str(e)}")


def render_export(results):
    """Render export options"""
    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            label="📥 Download JSON",
            data=json.dumps(results, indent=2),
            file_name="sos_analysis.json",
            mime="application/json"
        )

    with col2:
        # Convert to CSV
        df = pd.DataFrame(results['findings'])
        st.download_button(
            label="📥 Download CSV",
            data=df.to_csv(index=False),
            file_name="sos_analysis.csv",
            mime="text/csv"
        )


def main():
    st.title("🔍 SOS Report Analyzer")
    st.markdown("Advanced automated analysis of SOS reports with ML-powered insights")

    st.sidebar.title("Configuration")

    # Input method selection
    input_method = st.sidebar.radio(
        "Select Input Method",
        ["Analyze New SOS Report", "Load Existing Results"]
    )

    # Advanced features toggle
    enable_advanced = st.sidebar.checkbox("Enable Advanced Features", value=True,
                                         help="Enable Trend Analysis, ML Insights, and Performance Metrics")

    results = None
    analyzer = None

    if input_method == "Analyze New SOS Report":
        sos_path = st.sidebar.text_input(
            "SOS Report Path",
            placeholder="/path/to/sosreport.tar.xz"
        )

        if st.sidebar.button("Analyze", type="primary"):
            if sos_path and Path(sos_path).exists():
                try:
                    results, analyzer = analyze_sos_report(sos_path, enable_advanced)
                    st.session_state['results'] = results
                    st.session_state['analyzer'] = analyzer
                    st.success("Analysis complete!")
                except Exception as e:
                    st.error(f"Error analyzing SOS report: {str(e)}")
            else:
                st.error("Please provide a valid SOS report path")

    else:  # Load Existing Results
        json_path = st.sidebar.text_input(
            "Results JSON Path",
            placeholder="/path/to/analysis_results.json"
        )

        if st.sidebar.button("Load", type="primary"):
            if json_path and Path(json_path).exists():
                try:
                    results = load_results(json_path)
                    st.session_state['results'] = results
                    st.success("Results loaded!")
                except Exception as e:
                    st.error(f"Error loading results: {str(e)}")
            else:
                st.error("Please provide a valid JSON file path")

    # Get results from session state if available
    if 'results' in st.session_state:
        results = st.session_state['results']
        analyzer = st.session_state.get('analyzer')

    # Display results
    if results:
        # Create tabs
        tabs = st.tabs([
            "📊 Overview",
            "🔍 Findings",
            "📈 Trends",
            "⚡ Performance",
            "🤖 ML Insights",
            "📄 Reports"
        ])

        with tabs[0]:  # Overview
            render_export(results)
            st.divider()
            render_summary(results['summary'])

        with tabs[1]:  # Findings
            render_findings(results['findings'])

        with tabs[2]:  # Trends
            render_trend_analysis()

        with tabs[3]:  # Performance
            render_performance_metrics()

        with tabs[4]:  # ML Insights
            render_ml_insights(results)

        with tabs[5]:  # Reports
            if analyzer:
                render_report_generation(analyzer)
            else:
                st.warning("Analyzer not available. Please run a new analysis to generate reports.")

    else:
        # Welcome screen
        st.info("👈 Please select an input method from the sidebar to begin analysis")

        st.markdown("""
        ### Features:
        - 🔍 Comprehensive analysis of storage components
        - 💾 Disk health and error detection
        - 📁 Filesystem analysis and mount issues
        - 🗂️ LVM configuration and status checks
        - 🔄 Multipath configuration and path failures
        - 💿 Software RAID (MD) status monitoring
        - 🐙 Ceph cluster health and issue detection
        - 📊 Interactive dashboard with visualizations
        - 📈 **Trend Analysis** - Track issues over time
        - ⚡ **Performance Metrics** - System health scoring
        - 🤖 **ML-Powered Insights** - Anomaly detection and predictions
        - 📄 **Auto-generated Reports** - PDF, HTML, and Text formats
        - 📥 Export results to JSON or CSV

        ### Supported Components:
        - Block devices and disk errors
        - XFS and EXT filesystems
        - LVM (PV, VG, LV, thin pools)
        - Multipath devices
        - Software RAID (mdadm)
        - **Ceph storage clusters** (OSD, MON, PG, Pools)
        - Storage performance issues
        """)


if __name__ == '__main__':
    main()
