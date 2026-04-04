#!/bin/bash
# Quick launcher for the SOS Analyzer Dashboard

echo "Starting RHEL Storage SOS Analyzer Dashboard..."
echo "================================================"
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check if streamlit is installed
if ! command -v streamlit &> /dev/null; then
    echo "❌ Streamlit is not installed."
    echo "   Run: pip install -r requirements.txt"
    exit 1
fi

# Check if dashboard/app.py exists
if [ ! -f "$SCRIPT_DIR/dashboard/app.py" ]; then
    echo "❌ Dashboard app not found at: $SCRIPT_DIR/dashboard/app.py"
    exit 1
fi

echo "✅ Launching dashboard from: $SCRIPT_DIR"
echo "   The dashboard will open in your browser automatically"
echo "   Press Ctrl+C to stop the server"
echo ""

# Run streamlit from project root, pointing to dashboard/app.py
cd "$SCRIPT_DIR"
streamlit run dashboard/app.py
