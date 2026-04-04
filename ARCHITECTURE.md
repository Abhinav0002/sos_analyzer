# Architecture Documentation

## Overview

The SOS Report Analyzer is designed with a modular architecture that separates concerns and allows easy extension.

## Component Diagram

```
┌─────────────────────────────────────────────────────────┐
│                     User Interface                       │
├──────────────────┬──────────────────┬───────────────────┤
│  CLI Interface   │  Dashboard (Web) │  Example Scripts  │
│  analyzer.py     │  app.py          │  example_usage.py │
└────────┬─────────┴─────────┬────────┴─────────┬─────────┘
         │                   │                  │
         └───────────────────┼──────────────────┘
                             │
                   ┌─────────▼─────────┐
                   │   SOSAnalyzer     │
                   │  (Orchestrator)   │
                   └─────────┬─────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
    ┌────▼────┐         ┌────▼────┐       ┌─────▼─────┐
    │ Parser  │         │Analyzers│       │  Results  │
    │         │         │         │       │           │
    │SOSParser│─────────▶│Base     │       │  Finding  │
    │         │         │Disk     │       │  Summary  │
    └─────────┘         │FileSys  │       └───────────┘
                        │LVM      │
                        │Multipath│
                        │RAID     │
                        └─────────┘
```

## Core Components

### 1. SOSParser (utils/sos_parser.py)

**Purpose**: Extract and parse SOS report archives

**Key Methods**:
- `extract()`: Extract tar.gz/xz/bz2 archives
- `find_file()`: Locate files within SOS report
- `get_command_output()`: Retrieve command outputs
- `get_log_file()`: Read log files

**Design Decisions**:
- Supports both archives and extracted directories
- Lazy extraction (only when needed)
- Error-tolerant file reading

### 2. BaseAnalyzer (analyzers/base_analyzer.py)

**Purpose**: Abstract base class for all analyzers

**Key Features**:
- Defines Finding data structure
- Provides helper methods for adding findings
- Enforces consistent analyzer interface

**Finding Structure**:
```python
@dataclass
class Finding:
    severity: str          # CRITICAL, HIGH, MEDIUM, LOW, INFO
    category: str          # Disk, LVM, Filesystem, etc.
    title: str            # Short description
    description: str      # Detailed description
    affected_resources: List[str]
    recommendation: str   # Remediation steps
    raw_data: Dict       # Additional context
```

### 3. Specialized Analyzers

Each analyzer focuses on a specific storage component:

#### DiskAnalyzer
- Checks: I/O errors, SMART status, capacity, timeouts
- Sources: dmesg, smartctl output, df output, logs

#### FilesystemAnalyzer
- Checks: Mount issues, FS errors, NFS, inode usage
- Sources: mount output, fstab, logs, df

#### LVMAnalyzer
- Checks: PV/VG/LV status, thin pools
- Sources: pvs, vgs, lvs outputs, logs

#### MultipathAnalyzer
- Checks: Path failures, config issues
- Sources: multipath -ll, multipath.conf, logs

#### RAIDAnalyzer
- Checks: Array status, degradation, rebuilds
- Sources: /proc/mdstat, logs

### 4. SOSAnalyzer (analyzer.py)

**Purpose**: Main orchestrator that coordinates analysis

**Workflow**:
```
1. Initialize SOSParser
2. Extract SOS report
3. Run all analyzers sequentially
4. Aggregate findings
5. Generate summary statistics
6. Return/export results
```

**Design Decisions**:
- Sequential execution (easy to debug)
- Could be parallelized for large reports
- Memory-efficient (streaming where possible)

### 5. Dashboard (dashboard/app.py)

**Purpose**: Interactive web interface using Streamlit

**Features**:
- Real-time analysis
- Load pre-analyzed results
- Interactive filtering
- Visual charts (Plotly)
- Export capabilities

**User Flows**:
```
Flow 1: New Analysis
  Enter SOS path → Analyze → View Results → Export

Flow 2: Load Results
  Enter JSON path → Load → View Results → Export
```

## Data Flow

```
SOS Report Archive
      │
      ▼
  SOSParser.extract()
      │
      ▼
  Extracted Files
      │
      ▼
  Individual Analyzers ──┐
  (read files, parse)    │
      │                  │
      ▼                  │
  Generate Findings      │ (parallel possible)
      │                  │
      └──────────────────┘
      │
      ▼
  Aggregate Results
      │
      ├──▶ JSON Export
      ├──▶ CSV Export
      └──▶ Dashboard Display
```

## Extension Points

### Adding a New Analyzer

1. Create new file in `analyzers/`
2. Inherit from `BaseAnalyzer`
3. Implement `analyze()` method
4. Register in `analyzer.py`

Example:
```python
# analyzers/iscsi_analyzer.py
from .base_analyzer import BaseAnalyzer

class ISCSIAnalyzer(BaseAnalyzer):
    def analyze(self):
        self.findings = []
        # Analysis logic
        return self.findings
```

Then in `analyzer.py`:
```python
from analyzers.iscsi_analyzer import ISCSIAnalyzer

analyzers = [
    # ... existing analyzers
    ISCSIAnalyzer(self.parser),
]
```

### Adding New Finding Types

Modify `Finding` dataclass in `base_analyzer.py`:
```python
@dataclass
class Finding:
    # ... existing fields
    impact: str = ""  # New field
    cvss_score: float = 0.0  # New field
```

### Custom Export Formats

Add to `SOSAnalyzer`:
```python
def save_to_xml(self, output_path):
    # XML export logic
    pass
```

## Design Patterns Used

1. **Strategy Pattern**: Different analyzers implement same interface
2. **Template Method**: BaseAnalyzer provides structure
3. **Factory Pattern**: SOSAnalyzer creates analyzer instances
4. **Facade Pattern**: SOSParser hides complexity of file access

## Performance Considerations

### Current Performance
- Small SOS reports (~100MB): 30-60 seconds
- Medium SOS reports (~500MB): 2-4 minutes
- Large SOS reports (~2GB): 5-10 minutes

### Bottlenecks
1. Archive extraction (I/O bound)
2. Log file parsing (CPU bound for large logs)
3. Regex matching on large files

### Optimization Opportunities
1. **Parallel Analysis**: Run analyzers concurrently
2. **Streaming Parsing**: Process large files in chunks
3. **Caching**: Cache extracted reports
4. **Indexing**: Pre-index log files for faster searches
5. **Compiled Regex**: Use re.compile() for repeated patterns

## Security Considerations

1. **File Access**: Only reads files, never writes to SOS report
2. **Extraction**: Validates paths to prevent directory traversal
3. **Command Injection**: No shell commands executed
4. **Data Privacy**: Results may contain sensitive info (handle appropriately)

## Testing Strategy

### Unit Tests (Recommended)
```python
# tests/test_disk_analyzer.py
def test_disk_errors_detection():
    # Mock SOS parser
    # Run analyzer
    # Assert findings
```

### Integration Tests
```python
# tests/test_full_analysis.py
def test_analyze_sample_sos():
    # Use sample SOS report
    # Run full analysis
    # Verify results
```

### Test Data
- Create minimal SOS report samples
- Include various error scenarios
- Version control test data

## Future Enhancements

1. **Machine Learning**: Anomaly detection, pattern recognition
2. **Trend Analysis**: Compare multiple reports over time
3. **Alert System**: Email/Slack notifications for critical issues
4. **API Server**: REST API for integration
5. **Distributed Analysis**: Analyze multiple reports in parallel
6. **Report Generation**: PDF/HTML reports
7. **Integration**: JIRA, ServiceNow ticket creation
8. **Metrics**: Prometheus exporters for monitoring

## Dependencies

### Runtime Dependencies
- Python 3.7+ (dataclasses, pathlib)
- streamlit (dashboard)
- pandas (data manipulation)
- plotly (visualization)

### Optional Dependencies
- tabulate (better console output)
- python-dateutil (date parsing)

### No External Dependencies For
- Core analysis logic
- File parsing
- Finding generation

This keeps the analyzer lightweight and portable.
