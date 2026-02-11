#!/bin/bash
# HCCVN-AI DOMAIN-SCOPED GOVERNANCE RUNNER
# Bash version with domain isolation

set -e
set -o pipefail

export PYTHONIOENCODING=utf-8

DOMAIN="${1:-all}"
STEPS_PASSED=0
STEPS_TOTAL=0

timestamp=$(date '+%Y-%m-%d %H:%M:%S')
echo "========================================================================"
echo "HCCVN-AI DOMAIN-SCOPED GOVERNANCE RUNNER"
echo "Domain: $DOMAIN"
echo "Execution Date: $timestamp"
echo "========================================================================"
echo ""

run_step() {
    local step_num="$1"
    local name="$2"
    local script_path="$3"
    
    STEPS_TOTAL=$((STEPS_TOTAL + 1))
    echo "[$STEPS_PASSED/$STEPS_TOTAL] EXECUTING: $name"
    echo "------------------------------------------------------------------------"
    
    if python3 "$script_path"; then
        echo ""
        echo "✅ PASSED: $name"
        echo ""
        STEPS_PASSED=$((STEPS_PASSED + 1))
        return 0
    else
        echo ""
        echo "❌ FAILED: $name"
        echo ""
        return 1
    fi
}

run_domain_user() {
    echo "Running USER domain governance..."
    echo ""
    
    run_step 0 "COMMON: DISCOVERY" "governance/common/step0_discovery.py" || return 1
    run_step 1 "USER: DB GOVERNANCE" "governance/user/step1_db.py" || return 1
    run_step 2 "USER: SECURITY AUDIT" "governance/user/step2_security.py" || return 1
    run_step 3 "USER: CONTRACT" "governance/user/step3_contract.py" || return 1
    run_step 4 "USER: E2E FLOW" "governance/user/step4_e2e.py" || return 1
    run_step 6 "COMMON: HEALTH CHECK" "governance/common/step6_health.py" || return 1
    
    return 0
}

run_domain_bls() {
    echo "Running BLS domain governance..."
    echo ""
    
    run_step 0 "COMMON: DISCOVERY" "governance/common/step0_discovery.py" || return 1
    run_step 1 "BLS: DB GOVERNANCE (N/A)" "governance/bls/step1_db.py" || return 1
    run_step 2 "BLS: CONTRACT" "governance/bls/step2_contract.py" || return 1
    run_step 4 "BLS: E2E FLOW (NO ML)" "governance/bls/step4_e2e.py" || return 1
    run_step 6 "COMMON: HEALTH CHECK" "governance/common/step6_health.py" || return 1
    
    return 0
}

run_domain_ai_procedure() {
    echo "Running AI_PROCEDURE domain governance..."
    echo ""
    
    run_step 0 "COMMON: DISCOVERY" "governance/common/step0_discovery.py" || return 1
    run_step 2 "AI_PROCEDURE: RULE-ONLY" "governance/ai_procedure/step2_rule_only.py" || return 1
    run_step 3 "AI_PROCEDURE: NO INFERENCE" "governance/ai_procedure/step3_no_inference.py" || return 1
    run_step 4 "AI_PROCEDURE: E2E FLOW" "governance/ai_procedure/step4_e2e.py" || return 1
    run_step 6 "COMMON: HEALTH CHECK" "governance/common/step6_health.py" || return 1
    
    return 0
}

run_all_domains() {
    echo "Running ALL domains governance..."
    echo ""
    
    local domains=("user" "bls" "ai_procedure")
    local all_passed=0
    
    for d in "${domains[@]}"; do
        echo ""
        echo "========================================================================"
        echo "DOMAIN: ${d^^}"
        echo "========================================================================"
        echo ""
        
        case "$d" in
            user)
                if run_domain_user; then
                    echo "✅ DOMAIN ${d^^} PASSED"
                else
                    echo "❌ DOMAIN ${d^^} FAILED"
                    all_passed=1
                fi
                ;;
            bls)
                if run_domain_bls; then
                    echo "✅ DOMAIN ${d^^} PASSED"
                else
                    echo "❌ DOMAIN ${d^^} FAILED"
                    all_passed=1
                fi
                ;;
            ai_procedure)
                if run_domain_ai_procedure; then
                    echo "✅ DOMAIN ${d^^} PASSED"
                else
                    echo "❌ DOMAIN ${d^^} FAILED"
                    all_passed=1
                fi
                ;;
        esac
    done
    
    return $all_passed
}

# Execute based on domain
case "$DOMAIN" in
    user)
        run_domain_user
        result=$?
        ;;
    bls)
        run_domain_bls
        result=$?
        ;;
    ai_procedure)
        run_domain_ai_procedure
        result=$?
        ;;
    all)
        run_all_domains
        result=$?
        ;;
    *)
        echo "❌ Invalid domain: $DOMAIN"
        echo "Usage: $0 [user|bls|ai_procedure|all]"
        exit 1
        ;;
esac

# Final report
echo ""
echo "========================================================================"

if [ $result -eq 0 ]; then
    echo "DOMAIN ${DOMAIN^^} GOVERNANCE: PRODUCTION READY ✅"
    echo "========================================================================"
    exit 0
else
    echo "DOMAIN ${DOMAIN^^} GOVERNANCE: FAILED ❌"
    echo "========================================================================"
    exit 1
fi
