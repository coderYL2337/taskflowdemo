#!/bin/bash
# Fix SSL certificate error on macOS for Python 3
# Run this once before using demo.py

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}' | cut -d. -f1,2)
CERT_SCRIPT="/Applications/Python ${PYTHON_VERSION}/Install Certificates.command"

if [ -f "$CERT_SCRIPT" ]; then
    echo "Installing certificates for Python ${PYTHON_VERSION}..."
    bash "$CERT_SCRIPT"
    echo "Done! Try running python demo.py again."
else
    echo "Script not found at: $CERT_SCRIPT"
    echo "Trying pip install certifi instead..."
    pip install certifi
fi
