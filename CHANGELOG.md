# Changelog

All notable changes to the SOS Report Analyzer will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-04-03

### Added

#### Core Features
- **SOS Report Parser** with Python 3.14 compatibility
  - Custom extraction filter to skip special files
  - Automatic permission fixing for readable access
  - Support for tar.gz, tar.xz, tar.bz2 archives
  - Hostname detection and file search capabilities

#### Analyzers
- **Disk Analyzer** - Detects I/O errors, SMART failures, capacity issues, timeouts
- **Filesystem Analyzer** - Checks mount issues, XFS/EXT errors, NFS problems, inode usage
- **LVM Analyzer** - Monitors PV/VG/LV status, thin pools, missing volumes
- **Multipath Analyzer** - Identifies failed paths, single-path devices, configuration issues
- **RAID Analyzer** - Detects degraded MD arrays, failed devices, rebuild status

#### Dashboard
- **Interactive Streamlit Dashboard** with:
  - Real-time SOS report analysis
  - Severity-based filtering (CRITICAL, HIGH, MEDIUM, LOW, INFO)
  - Category filtering by component type
  - Visual charts with Plotly (pie charts, bar charts)
  - Export to JSON and CSV formats
  - Load previous analysis results

#### Utilities
- **run_dashboard.sh** - Launch dashboard from project root
- **cleanup_extracted.sh** - Clean up extracted SOS reports
- **verify_install.py** - Verify installation and dependencies
- **example_usage.py** - Usage examples and patterns

#### Documentation
- Comprehensive README with badges and professional formatting
- QUICKSTART.md for fast onboarding
- INSTALL.md with platform-specific instructions
- ARCHITECTURE.md detailing system design
- CONTRIBUTING.md with contribution guidelines
- GIT_COMMANDS.txt for manual git workflow
- git_commit_and_push.sh for automated commits

### Features

#### Analysis Capabilities
- Severity-based prioritization system
- Actionable recommendations for each finding
- Resource tracking (affected devices, volumes, etc.)
- Summary statistics and reporting
- JSON export for programmatic access

#### Technical Features
- Modular analyzer architecture
- Easy extensibility for new analyzers
- Error-tolerant file parsing
- Graceful handling of missing data
- Cross-platform support (Linux, macOS, Windows)

### Technical Details

#### Supported Components
- Block devices and disk health monitoring
- XFS and EXT filesystem analysis
- LVM physical volumes, volume groups, logical volumes
- Device mapper multipath configurations
- MD software RAID arrays
- Capacity monitoring (disk space, inodes, VG free space)

#### Python Version Support
- Python 3.7+
- Tested with Python 3.14 (latest)
- Compatible with Python 3.8, 3.9, 3.10, 3.11, 3.12, 3.13

### Dependencies

```
streamlit
pandas
plotly
python-dateutil
tabulate
```

---

## [Unreleased]

### Planned
- iSCSI analyzer for iSCSI configuration and connectivity
- Performance metrics analyzer (iostat, sar data)
- Trend analysis across multiple SOS reports
- Auto-generated PDF/HTML reports
- Email/Slack notifications for critical findings
- REST API for integration
- Ceph and GlusterFS analyzers
- Machine learning-based anomaly detection

---

## Version History

### [1.0.0] - 2026-04-03
- Initial release with core functionality
- 6 specialized analyzers
- Interactive dashboard
- Comprehensive documentation

---

## Upgrade Notes

### From 0.x to 1.0.0
This is the initial release. No upgrade path needed.

---

## Breaking Changes

None in this release.

---

## Deprecations

None in this release.

---

## Security

No security issues to report.

If you discover a security vulnerability, please email [security contact] instead of opening a public issue.

---

## Contributors

Special thanks to all contributors who helped make this release possible!

---

[1.0.0]: https://github.com/username/sos-analyzer/releases/tag/v1.0.0
[Unreleased]: https://github.com/username/sos-analyzer/compare/v1.0.0...HEAD
