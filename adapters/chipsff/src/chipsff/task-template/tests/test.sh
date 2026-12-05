#!/bin/sh
set -eu
mkdir -p /logs/verifier
python /tests/verify_submission.py
