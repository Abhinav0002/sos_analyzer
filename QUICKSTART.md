# Quick Start Guide

## Installation

```bash
cd sos_analyzer
pip install -r requirements.txt
```

## Important Notes

- **Extraction Directory**: SOS reports are extracted to `sos_analyzer/sos_extracted/` 
- **Cleanup**: Use `./cleanup_extracted.sh` to remove extracted files and free up space
- **Permissions**: The analyzer automatically fixes file permissions during extraction

## Quick Analysis (Command Line)

### Option 1: Direct Analysis
```bash
python analyzer.py /path/to/sosreport.tar.xz results.json
```

This will analyze the SOS report and save results to `results.json`.

### Option 2: Use Example Script
```bash
# Edit example_usage.py to set your SOS report path
python example_usage.py
```

## Interactive Dashboard

### Launch Dashboard

From the project root directory:
```bash
./run_dashboard.sh
```

Or manually:
```bash
streamlit run dashboard/app.py
```

### Using the Dashboard

1. **Analyze New Report**:
   - Select "Analyze New SOS Report" in sidebar
   - Enter path to your SOS report (e.g., `/tmp/sosreport-server01.tar.xz`)
   - Click "Analyze"
   - Wait for analysis to complete

2. **Load Previous Results**:
   - Select "Load Existing Results" in sidebar
   - Enter path to JSON file (e.g., `analysis_results.json`)
   - Click "Load"

3. **View Results**:
   - Summary metrics at top
   - Charts showing severity and category distribution
   - Detailed findings with filters
   - Export to JSON or CSV

## Example Workflow

```bash
# 1. Analyze a SOS report
python analyzer.py /var/tmp/sosreport-prod01-20240315.tar.xz prod01_analysis.json

# 2. View results
cat prod01_analysis.json | jq '.summary'

# 3. Launch dashboard for interactive viewing
cd dashboard
streamlit run app.py
# Then load prod01_analysis.json in the dashboard
```

## What Gets Analyzed

✅ **Disk Issues**:
- I/O errors and timeouts
- SMART health status
- Reallocated/pending sectors
- Disk capacity (>90% = warning, >95% = critical)

✅ **Filesystem Issues**:
- Mount failures
- Filesystem corruption
- NFS timeouts
- High inode usage
- XFS/EXT specific errors

✅ **LVM Issues**:
- Missing physical volumes
- Partial volume groups
- Inactive logical volumes
- Low VG free space
- Thin pool capacity

✅ **Multipath Issues**:
- Failed paths
- Single-path devices (no redundancy)
- Configuration problems

✅ **RAID Issues**:
- Degraded arrays
- Failed devices
- Rebuild status

## Understanding Severity Levels

| Severity | Meaning | Action |
|----------|---------|--------|
| 🔴 CRITICAL | Data loss risk, service down | Immediate action required |
| 🟠 HIGH | Serious issue, no redundancy | Address ASAP |
| 🟡 MEDIUM | Issue present, plan needed | Address soon |
| 🟢 LOW | Minor issue, optimization | Schedule fix |
| 🔵 INFO | Informational, FYI | Monitor |

## Tips

1. **Critical Issues First**: Always address CRITICAL and HIGH severity issues first
2. **Multiple Reports**: Analyze multiple reports to track trends over time
3. **Export Results**: Save JSON results for comparison and trending
4. **Filters**: Use dashboard filters to focus on specific categories or severities
5. **Raw Data**: Click "Show Raw Data" in findings for additional details

## Troubleshooting

### "No such file or directory"
- Check the SOS report path is correct
- Ensure the file exists and you have read permissions

### "Module not found"
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### Dashboard won't start
```bash
# Make sure you're in the dashboard directory
cd dashboard
streamlit run app.py

# Or use full path
streamlit run /path/to/sos_analyzer/dashboard/app.py
```

### Slow Analysis
- Large SOS reports may take 2-5 minutes
- Progress messages will be displayed
- Consider analyzing on a system with more CPU/RAM

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [example_usage.py](example_usage.py) for programmatic usage examples
- Extend analyzers by creating custom analyzer modules
