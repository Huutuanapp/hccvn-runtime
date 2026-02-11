#!/usr/bin/env bash
# Simplified governance runner for quick checks

set -e

echo "HCCVN-AI GOVERNANCE RUNNER"

python tools/step0_discovery.py
python tools/step1_db_governance.py
python tools/step2_security_audit.py
python tools/step3_contract_check.py
python tools/step4_e2e_simulation.py
python tools/step5_docker_verify.py
python tools/step6_health.py

echo "ALL STEPS PASSED — PRODUCTION READY"
