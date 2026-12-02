#!/bin/bash
set -euo pipefail
mkdir -p /logs/verifier
printf '0\n' > /logs/verifier/reward.txt
python /tests/verify.py \
  --spec /app/agent_view/curve-spec.json \
  --model /opt/mlip-arena/model.model \
  --submission /app/output \
  --report /logs/verifier/verification.json
printf '1\n' > /logs/verifier/reward.txt
