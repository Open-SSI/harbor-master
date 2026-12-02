#!/bin/bash
set -euo pipefail
mkdir -p /app/output
python /solution/solve.py --spec /app/agent_view/curve-spec.json --output /app/output
