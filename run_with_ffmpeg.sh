#!/bin/bash
# Script to run with FFmpeg in PATH

export PATH="/projects/sandbox/AI_Agent:$PATH"

# Activate venv
source /projects/sandbox/AI_Agent/venv/bin/activate

# Run the command
"$@"
