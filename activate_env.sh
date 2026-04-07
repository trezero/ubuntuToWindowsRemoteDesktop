#!/bin/bash
# Activate the remotedesk conda environment for development
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
eval "$(~/miniconda3/bin/conda shell.bash hook)"
conda activate remotedesk
echo "Environment 'remotedesk' activated (Python $(python --version 2>&1 | cut -d' ' -f2))"
cd "$SCRIPT_DIR"
