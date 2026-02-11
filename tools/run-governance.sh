#!/usr/bin/env bash
# ==============================================================================
# HCCVN-AI GOVERNANCE PIPELINE START
# ==============================================================================
# For Linux/macOS environments and CI/CD pipelines
# Executes all 7 governance verification steps
# Exits with code 1 if any step fails
# ==============================================================================

set -e  # Exit on any error
set -o pipefail  # Fail on pipe errors

export PYTHONIOENCODING=utf-8

echo "================================================================================"
echo "HCCVN-AI GOVERNANCE PIPELINE START"
echo "================================================================================"

steps=(
  "step0_discovery.py"
  "step1_db_governance.py"
  "step2_security_audit.py"
  "step3_contract_check.py"
  "step4_e2e_simulation.py"
  "step5_docker_verify.py"
  "step6_health.py"
)

step_num=0
for step in "${steps[@]}"; do
  echo "[$step_num/7] Running $step"
  
  if ! python "tools/$step"; then
    echo ""
    echo "❌ FAILED at $step"
    echo "================================================================================"
    exit 1
  fi
  
  echo ""
  step_num=$((step_num + 1))
done

echo "================================================================================"
echo "ALL GOVERNANCE STEPS PASSED — PRODUCTION READY ✅"
echo "================================================================================"

exit 0
