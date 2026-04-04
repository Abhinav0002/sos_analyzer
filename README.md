<div align="center">

# 🔍 SOS Report Analyzer

### Automated Analysis & Interactive Dashboard for Storage and Ceph Issues

[![Python Version](https://img.shields.io/badge/python-3.7%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32.0-FF4B4B.svg)](https://streamlit.io)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

[Features](#-key-features) • [Installation](#-installation) • [Quick Start](#-quick-start) • [Documentation](#-documentation) • [Contributing](#-contributing)

</div>

---

## 📋 Overview

**SOS Report Analyzer** is a comprehensive Python-based tool designed to automatically analyze Linux SOS reports, with a focus on identifying storage-related issues. It provides both command-line analysis and an interactive web dashboard for visualizing findings.

Perfect for:
- 🔧 **System Administrators** - Quickly identify storage issues in production systems
- 🏢 **Enterprise Support Teams** - Streamline SOS report analysis workflow
- 📊 **DevOps Engineers** - Automate storage health monitoring
- 🎓 **RHEL Learning** - Understand common storage issues and best practices

---

## ✨ Key Features

### 🔍 Comprehensive Storage Analysis

| Component | What It Analyzes |
|-----------|-----------------|
| **💾 Disk & Block Devices** | I/O errors, SMART failures, reallocated sectors, capacity, timeouts |
| **📁 Filesystems** | Mount issues, XFS/EXT errors, NFS problems, inode usage, corruption |
| **🗂️ LVM** | PV/VG/LV status, thin pool capacity, missing volumes, inactive LVs |
| **🔄 Multipath** | Failed paths, redundancy loss, configuration issues |
| **💿 RAID (MD)** | Degraded arrays, failed devices, rebuild status |

### 📊 Interactive Dashboard

- **Real-time Analysis** - Analyze SOS reports through web interface
- **Visual Charts** - Severity distribution and category breakdowns with Plotly
- **Smart Filtering** - Filter by severity level and component category
- **Export Options** - Download results as JSON or CSV
- **Historical Analysis** - Load and compare previous analysis results

### 🚀 Advanced Capabilities

- ✅ **Python 3.14 Compatible** - Custom tar extraction filter for latest Python
- ✅ **Automatic Permission Fixing** - Handles SOS reports with restrictive permissions
- ✅ **Severity-Based Prioritization** - CRITICAL, HIGH, MEDIUM, LOW, INFO levels
- ✅ **Actionable Recommendations** - Specific fix suggestions for each finding
- ✅ **Extensible Architecture** - Easy to add new analyzers and checks

---

## 🎯 Quick Start

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd sos_analyzer

# Install dependencies
pip install -r requirements.txt

# Verify installation
python verify_install.py
```

### Basic Usage

**Option 1: Command Line Analysis**

```bash
python analyzer.py /path/to/sosreport.tar.xz results.json
```

**Option 2: Interactive Dashboard**

```bash
./run_dashboard.sh
```

Then open your browser to http://localhost:8501

---

## 📖 Documentation

| Document | Description |
|----------|-------------|
| **[QUICKSTART.md](QUICKSTART.md)** | Get started in 5 minutes |
| **[INSTALL.md](INSTALL.md)** | Detailed installation guide for all platforms |
| **[ARCHITECTURE.md](ARCHITECTURE.md)** | System design and extension guide |
| **[example_usage.py](example_usage.py)** | Code examples and API usage |

---

## 💻 Usage Examples

### Command Line Analysis

```bash
# Analyze a SOS report
python analyzer.py /var/tmp/sosreport-server01.tar.xz analysis.json

# View results
cat analysis.json | jq '.summary'
```

### Python API

```python
from analyzer import SOSAnalyzer

# Initialize analyzer
analyzer = SOSAnalyzer('/path/to/sosreport.tar.xz')

# Run analysis
results = analyzer.analyze()

# Access findings
for finding in analyzer.findings:
    if finding.severity == 'CRITICAL':
        print(f"{finding.title}: {finding.description}")
```

### Dashboard Workflow

1. Launch dashboard: `./run_dashboard.sh`
2. Select "Analyze New SOS Report"
3. Enter path to SOS report
4. View interactive results with charts
5. Export findings to JSON/CSV

---

## 📊 Sample Output

```
============================================================
ANALYSIS SUMMARY
============================================================
Hostname: rhel9-server
Total Findings: 13

Severity Breakdown:
  CRITICAL: 2
  HIGH: 11

Category Breakdown:
  Filesystem: 1
  LVM: 12
============================================================

CRITICAL ISSUES:

1. Missing Physical Volume
   Category: LVM
   Description: Physical Volume /dev/sdb is missing or unavailable
   Recommendation: Restore PV or remove from VG if permanently lost

2. Degraded RAID array md0
   Category: RAID
   Description: Array md0 has 1 missing device (3/4 active)
   Recommendation: Add replacement disk and rebuild array immediately
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    User Interface                        │
│  CLI (analyzer.py) │ Dashboard (Streamlit) │ Python API  │
└────────────────────┬────────────────────────────────────┘
                     │
              ┌──────▼──────┐
              │ SOSAnalyzer │
              │ Orchestrator│
              └──────┬──────┘
                     │
     ┌───────────────┼───────────────┐
     │               │               │
┌────▼────┐    ┌────▼────┐    ┌────▼─────┐
│  Parser │    │Analyzers│    │ Findings │
│         │───▶│ • Disk  │───▶│ • JSON   │
│ Extract │    │ • FS    │    │ • CSV    │
│ Parse   │    │ • LVM   │    │ • Report │
└─────────┘    │ • MPATH │    └──────────┘
               │ • RAID  │
               └─────────┘
```

### Component Overview

- **SOSParser** - Extracts and parses SOS report archives
- **BaseAnalyzer** - Abstract framework for all analyzers
- **Specialized Analyzers** - Domain-specific storage checks
- **SOSAnalyzer** - Main orchestrator coordinating analysis
- **Dashboard** - Streamlit web interface for visualization

---

## 🔧 Extending the Analyzer

Adding a new analyzer is straightforward:

```python
# analyzers/iscsi_analyzer.py
from .base_analyzer import BaseAnalyzer

class ISCSIAnalyzer(BaseAnalyzer):
    def analyze(self):
        self.findings = []
        
        # Your analysis logic
        self.add_finding(
            severity='HIGH',
            category='iSCSI',
            title='iSCSI connection timeout',
            description='Found timeout errors in iSCSI logs',
            affected_resources=['iqn.2020-01.com.example:target1'],
            recommendation='Check network connectivity to iSCSI target'
        )
        
        return self.findings
```

Then register in `analyzer.py`:

```python
from analyzers.iscsi_analyzer import ISCSIAnalyzer

analyzers = [
    # ... existing analyzers
    ISCSIAnalyzer(self.parser),
]
```

---

## 🎨 Dashboard Screenshots

### Main Dashboard
*Analysis summary with visual charts showing severity distribution*

### Findings View
*Detailed findings with filtering and search capabilities*

### Export Options
*Download results in JSON or CSV format for reporting*

> 📸 Screenshots coming soon!

---

## 🛠️ Development

### Project Structure

```
sos_analyzer/
├── analyzer.py                 # Main orchestrator
├── requirements.txt            # Python dependencies
├── run_dashboard.sh           # Dashboard launcher
├── cleanup_extracted.sh       # Cleanup utility
├── verify_install.py          # Installation checker
│
├── utils/
│   └── sos_parser.py          # SOS report extraction & parsing
│
├── analyzers/
│   ├── base_analyzer.py       # Abstract base class
│   ├── disk_analyzer.py       # Disk & block device checks
│   ├── filesystem_analyzer.py # Filesystem health checks
│   ├── lvm_analyzer.py        # LVM status monitoring
│   ├── multipath_analyzer.py  # Multipath configuration
│   └── raid_analyzer.py       # RAID array status
│
└── dashboard/
    └── app.py                 # Streamlit web interface
```

### Running Tests

```bash
# Verify installation
python verify_install.py

# Test with sample SOS report
python analyzer.py /path/to/sample-sosreport.tar.xz test.json

# Launch dashboard in dev mode
streamlit run dashboard/app.py --server.runOnSave true
```

### Code Style

This project uses:
- **Black** for code formatting
- **Conventional Commits** for commit messages
- **Type hints** for better code clarity

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

### Ideas for Contributions

- 🔍 **New Analyzers** - iSCSI, Ceph, GlusterFS, performance metrics
- 📊 **Enhanced Visualizations** - More chart types, trend analysis
- 🐛 **Bug Fixes** - Report issues and submit fixes
- 📝 **Documentation** - Improve guides, add examples
- 🧪 **Test Coverage** - Add unit and integration tests

### Contribution Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-analyzer`)
3. Make your changes
4. Test thoroughly
5. Commit using conventional commits (`feat:`, `fix:`, `docs:`)
6. Push to your fork
7. Open a Pull Request

---

## 📋 Severity Levels Guide

| Level | Icon | Meaning | Action Required |
|-------|------|---------|-----------------|
| **CRITICAL** | 🔴 | Data loss risk, system down | **Immediate action required** |
| **HIGH** | 🟠 | Serious issue, no redundancy | **Address ASAP** |
| **MEDIUM** | 🟡 | Issue present, plan needed | **Schedule fix** |
| **LOW** | 🟢 | Minor issue, optimization | **Address when convenient** |
| **INFO** | 🔵 | Informational, FYI | **No action needed** |

---

## 🔒 Requirements

### System Requirements

- **OS**: Linux, macOS, or Windows
- **Python**: 3.7 or higher
- **Memory**: 2GB minimum (4GB recommended for large SOS reports)
- **Disk**: 500MB for dependencies + space for SOS reports

### Python Dependencies

```
streamlit
pandas
plotly
python-dateutil
tabulate
```

---

## ⚙️ Configuration

### Extraction Directory

By default, SOS reports are extracted to `sos_analyzer/sos_extracted/`

To change:
```python
parser = SOSParser(sos_path)
parser.extract(extract_dir="/custom/path")
```

### Cleanup

Remove extracted files:
```bash
./cleanup_extracted.sh
```

---

## 🐛 Troubleshooting

### Common Issues

**Issue**: Permission denied errors during extraction
```bash
# Solution: The analyzer automatically fixes permissions
# If issues persist, manually fix:
chmod -R u+rwX sos_extracted/
```

**Issue**: Dashboard won't start
```bash
# Check if streamlit is installed
pip install -r requirements.txt

# Try different port
streamlit run dashboard/app.py --server.port 8502
```

**Issue**: Python version too old
```bash
# Check version
python3 --version

# Install Python 3.7+ from python.org or use:
brew install python@3.9  # macOS
sudo apt install python3.9  # Ubuntu/Debian
```

---

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Built with [Streamlit](https://streamlit.io) for the dashboard
- Uses [Plotly](https://plotly.com) for interactive visualizations
- Inspired by the need for faster RHEL storage issue diagnosis
- Thanks to all contributors and the open-source community

---

## 📞 Support & Contact

- 🐛 **Bug Reports**: [Open an issue](../../issues)
- 💡 **Feature Requests**: [Open an issue](../../issues)
- 📧 **Questions**: Check [QUICKSTART.md](QUICKSTART.md) or open a discussion

---

## 🗺️ Roadmap

### Planned Features

- [ ] **Trend Analysis** - Compare multiple SOS reports over time
- [ ] **Auto-generated Reports** - PDF/HTML report generation
- [ ] **iSCSI Analyzer** - Detect iSCSI configuration issues
- [ ] **Performance Metrics** - Analyze iostat, sar data
- [ ] **Email Alerts** - Send notifications for critical findings
- [ ] **REST API** - HTTP API for integration
- [ ] **Distributed Storage** - Ceph, GlusterFS analyzers
- [ ] **Machine Learning** - Anomaly detection

---

<div align="center">

**Made with ❤️ for RHEL System Administrators**

⭐ Star this repo if you find it useful!

[Report Bug](../../issues) • [Request Feature](../../issues) • [Documentation](QUICKSTART.md)

</div>
