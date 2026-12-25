#!/bin/bash
set -euo pipefail

if [ -d "/pocketweave" ]; then
    export PYTHONPATH="/pocketweave:${PYTHONPATH:-}"
    echo "Added /pocketweave to PYTHONPATH for development mode"
fi

# Start the worker
echo "Starting PocketWeave worker..."
python worker.py
