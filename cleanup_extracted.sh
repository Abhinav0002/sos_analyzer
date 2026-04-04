#!/bin/bash
# Clean up extracted SOS reports

echo "Cleaning up extracted SOS reports..."

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
EXTRACT_DIR="$SCRIPT_DIR/sos_extracted"

if [ -d "$EXTRACT_DIR" ]; then
    # Fix permissions first to ensure cleanup works
    chmod -R u+rwX "$EXTRACT_DIR" 2>/dev/null

    # Remove directory
    rm -rf "$EXTRACT_DIR"

    echo "✅ Cleaned up: $EXTRACT_DIR"
else
    echo "ℹ️  Nothing to clean (directory doesn't exist)"
fi
