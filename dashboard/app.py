"""
SOS Report Analyzer Dashboard
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from analyzer import SOSAnalyzer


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
</style>
""", unsafe_allow_html=True)


def analyze_sos_report(sos_path):
    """Analyze SOS report and return results"""
    with st.spinner('Analyzing SOS report... This may take a few minutes.'):
        analyzer = SOSAnalyzer(sos_path)
        results = analyzer.analyze()
        return results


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
        st.metric("Hostname", summary['hostname'])

    # Severity breakdown chart
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Severity Distribution")
        severity_data = pd.DataFrame([
            {'Severity': k, 'Count': v}
            for k, v in summary['severity_counts'].items() if v > 0
        ])

        if not severity_data.empty:
            colors = {
                'CRITICAL': '#ff4444',
                'HIGH': '#ff8800',
                'MEDIUM': '#ffbb33',
                'LOW': '#00C851',
                'INFO': '#33b5e5'
            }

            fig = px.pie(severity_data, values='Count', names='Severity',
                        color='Severity',
                        color_discrete_map=colors)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No issues found!")

    with col2:
        st.subheader("Category Distribution")
        category_data = pd.DataFrame([
            {'Category': k, 'Count': v}
            for k, v in summary['category_counts'].items()
        ])

        if not category_data.empty:
            fig = px.bar(category_data, x='Category', y='Count',
                        color='Count',
                        color_continuous_scale='Reds')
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
        categories = list(set(f['category'] for f in findings))
        category_filter = st.multiselect(
            "Filter by Category",
            options=categories,
            default=categories
        )

    # Filter findings
    filtered_findings = [
        f for f in findings
        if f['severity'] in severity_filter and f['category'] in category_filter
    ]

    # Sort by severity
    severity_order = {'CRITICAL': 0, 'HIGH': 1, 'MEDIUM': 2, 'LOW': 3, 'INFO': 4}
    filtered_findings.sort(key=lambda x: severity_order[x['severity']])

    st.write(f"Showing {len(filtered_findings)} of {len(findings)} findings")

    # Display findings
    for i, finding in enumerate(filtered_findings, 1):
        with st.expander(f"{i}. [{finding['severity']}] {finding['title']}", expanded=(i <= 5)):
            col1, col2 = st.columns([3, 1])

            with col1:
                st.markdown(f"**Category:** {finding['category']}")
                st.markdown(f"**Description:** {finding['description']}")

                if finding['affected_resources']:
                    st.markdown(f"**Affected Resources:**")
                    for resource in finding['affected_resources']:
                        st.markdown(f"- `{resource}`")

                if finding['recommendation']:
                    st.info(f"**💡 Recommendation:** {finding['recommendation']}")

            with col2:
                st.markdown(severity_badge(finding['severity']), unsafe_allow_html=True)

            if finding.get('raw_data'):
                with st.expander("Show Raw Data"):
                    st.json(finding['raw_data'])


def render_export(results):
    """Render export section"""
    st.sidebar.header("📥 Export Results")

    # JSON export
    json_str = json.dumps(results, indent=2)
    st.sidebar.download_button(
        label="Download JSON",
        data=json_str,
        file_name="sos_analysis.json",
        mime="application/json"
    )

    # CSV export
    findings_df = pd.DataFrame(results['findings'])
    csv = findings_df.to_csv(index=False)
    st.sidebar.download_button(
        label="Download CSV",
        data=csv,
        file_name="sos_analysis.csv",
        mime="text/csv"
    )


def main():
    st.title("🔍 SOS Report Analyzer")
    st.markdown("Automated analysis of SOS reports for storage and Ceph cluster issues")

    st.sidebar.title("Configuration")

    # Input method selection
    input_method = st.sidebar.radio(
        "Select Input Method",
        ["Analyze New SOS Report", "Load Existing Results"]
    )

    results = None

    if input_method == "Analyze New SOS Report":
        sos_path = st.sidebar.text_input(
            "SOS Report Path",
            placeholder="/path/to/sosreport.tar.xz"
        )

        if st.sidebar.button("Analyze", type="primary"):
            if sos_path and Path(sos_path).exists():
                try:
                    results = analyze_sos_report(sos_path)
                    st.session_state['results'] = results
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

    # Display results
    if results:
        render_export(results)

        st.divider()

        # Render summary
        render_summary(results['summary'])

        st.divider()

        # Render findings
        render_findings(results['findings'])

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
