# Installation Guide

## System Requirements

- **Python**: 3.7 or higher
- **Operating System**: Linux, macOS, or Windows
- **Memory**: 2GB minimum (4GB recommended for large SOS reports)
- **Disk Space**: 500MB for dependencies + space for SOS reports

## Installation Methods

### Method 1: Standard Installation (Recommended)

```bash
# Clone or download the repository
cd sos_analyzer

# Create a virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
python analyzer.py --help
```

### Method 2: System-wide Installation

```bash
cd sos_analyzer

# Install dependencies system-wide
sudo pip3 install -r requirements.txt

# Make scripts executable
chmod +x analyzer.py example_usage.py run_dashboard.sh
```

### Method 3: Using pipenv

```bash
cd sos_analyzer

# Install pipenv if not already installed
pip install pipenv

# Install dependencies
pipenv install

# Activate environment
pipenv shell
```

## Verifying Installation

### Check Python Version
```bash
python3 --version
# Should be 3.7 or higher
```

### Check Dependencies
```bash
python3 -c "import streamlit; import pandas; import plotly; print('✅ All dependencies installed')"
```

### Test Basic Functionality
```bash
# This should display usage information
python3 analyzer.py
```

### Test Dashboard
```bash
cd dashboard
streamlit run app.py
# Should open browser to http://localhost:8501
```

## Troubleshooting

### "No module named 'streamlit'"
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Or install individually
pip install streamlit pandas plotly python-dateutil tabulate
```

### "Permission denied" Error
```bash
# Make scripts executable
chmod +x *.py *.sh
```

### "Python not found"
```bash
# Try python3 instead of python
python3 analyzer.py

# Or create an alias
alias python=python3
```

### Dashboard Won't Start
```bash
# Check if port 8501 is in use
lsof -i :8501

# Use different port
streamlit run app.py --server.port 8502
```

### ImportError on macOS
```bash
# If you see SSL or certificate errors
pip install --upgrade certifi
```

### Windows-specific Issues
```bash
# Use backslashes for paths
python analyzer.py C:\path\to\sosreport.tar.xz

# Or use forward slashes
python analyzer.py C:/path/to/sosreport.tar.xz
```

## Platform-specific Notes

### Linux
- Usually works out of the box
- May need `python3-venv` package for virtual environments
  ```bash
  sudo apt-get install python3-venv  # Debian/Ubuntu
  sudo yum install python3-virtualenv  # RHEL/CentOS
  ```

### macOS
- Python 3 may need to be installed via Homebrew
  ```bash
  brew install python3
  ```
- Use `python3` and `pip3` explicitly

### Windows
- Install Python from python.org
- Add Python to PATH during installation
- Use PowerShell or Command Prompt
- Paths use backslashes (C:\path\to\file)

## Development Setup

For contributing or modifying the analyzer:

```bash
# Clone repository
git clone <repo-url>
cd sos_analyzer

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install in development mode
pip install -r requirements.txt
pip install pytest black flake8  # Development tools

# Run tests (if available)
pytest tests/

# Format code
black .

# Lint code
flake8 .
```

## Docker Installation (Alternative)

Create a Dockerfile:

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY . /app

RUN pip install -r requirements.txt

EXPOSE 8501

CMD ["streamlit", "run", "dashboard/app.py"]
```

Build and run:
```bash
docker build -t sos-analyzer .
docker run -p 8501:8501 -v /path/to/sos:/data sos-analyzer
```

## Updating

```bash
# Pull latest changes
git pull

# Update dependencies
pip install -r requirements.txt --upgrade

# Restart dashboard if running
```

## Uninstallation

```bash
# If using virtual environment
deactivate
rm -rf venv

# Remove the directory
cd ..
rm -rf sos_analyzer

# If installed system-wide
pip uninstall streamlit pandas plotly python-dateutil tabulate
```

## Next Steps

After installation, see:
- [QUICKSTART.md](QUICKSTART.md) - Quick start guide
- [README.md](README.md) - Full documentation
- [ARCHITECTURE.md](ARCHITECTURE.md) - System architecture

## Getting Help

If you encounter issues:
1. Check the troubleshooting section above
2. Verify all dependencies are installed
3. Check Python version compatibility
4. Review error messages carefully
5. Create an issue with error details
