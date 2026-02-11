#!/bin/bash

# =============================================================================
# HCCVN AI Platform - Production Verification Script
# Script kiểm tra Production cho HCCVN AI Platform
# =============================================================================
# Usage: ./verify-production.sh
# Domain: homefix.id.vn
# =============================================================================

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

PASSED=0
FAILED=0

print_test() {
    echo -e "${YELLOW}Testing: $1${NC}"
}

print_pass() {
    echo -e "${GREEN}✓ PASS: $1${NC}"
    ((PASSED++))
}

print_fail() {
    echo -e "${RED}✗ FAIL: $1${NC}"
    ((FAILED++))
}

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}HCCVN AI Production Verification${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# =============================================================================
# Test 1: Docker Services Running
# =============================================================================
print_test "Docker services are running"
if docker compose -f docker-compose.production.yml ps | grep -q "Up"; then
    print_pass "Docker services are running"
else
    print_fail "Docker services not running"
fi

# =============================================================================
# Test 2: Gateway Health
# =============================================================================
print_test "Gateway health endpoint"
if curl -sf http://localhost:8000/health | grep -q "healthy"; then
    print_pass "Gateway is healthy"
else
    print_fail "Gateway health check failed"
fi

# =============================================================================
# Test 3: Frontend Accessible
# =============================================================================
print_test "Frontend accessibility"
if curl -sf http://localhost:3000/ > /dev/null; then
    print_pass "Frontend is accessible"
else
    print_fail "Frontend not accessible"
fi

# =============================================================================
# Test 4: PostgreSQL Connection
# =============================================================================
print_test "PostgreSQL connection"
if docker compose -f docker-compose.production.yml exec -T postgres pg_isready -U hccvn_user > /dev/null 2>&1; then
    print_pass "PostgreSQL is accepting connections"
else
    print_fail "PostgreSQL connection failed"
fi

# =============================================================================
# Test 5: AI Service Health (Internal)
# =============================================================================
print_test "AI service health (internal)"
if docker compose -f docker-compose.production.yml exec -T ai-procedure-service curl -sf http://localhost:8003/health > /dev/null 2>&1; then
    print_pass "AI service is healthy"
else
    print_fail "AI service health check failed"
fi

# =============================================================================
# Test 6: BLS Service Health (Internal)
# =============================================================================
print_test "BLS service health (internal)"
if docker compose -f docker-compose.production.yml exec -T business-licensing-service curl -sf http://localhost:8090/health > /dev/null 2>&1; then
    print_pass "BLS service is healthy"
else
    print_fail "BLS service health check failed"
fi

# =============================================================================
# Test 7: Database Tables Exist
# =============================================================================
print_test "Database tables exist"
if docker compose -f docker-compose.production.yml exec -T postgres psql -U hccvn_user -d ai_procedure_db -c "\dt" | grep -q "documents"; then
    print_pass "AI database tables exist"
else
    print_fail "AI database tables not found"
fi

# =============================================================================
# Test 8: Production Environment Variables
# =============================================================================
print_test "Production environment configuration"
if docker compose -f docker-compose.production.yml exec -T gateway-service env | grep -q "ENVIRONMENT=production"; then
    print_pass "Production environment configured"
else
    print_fail "Environment not set to production"
fi

# =============================================================================
# Test 9: Debug Mode Disabled
# =============================================================================
print_test "Debug mode disabled"
if docker compose -f docker-compose.production.yml exec -T gateway-service env | grep -q "DEBUG=false"; then
    print_pass "Debug mode is disabled"
else
    print_fail "Debug mode is enabled (should be false)"
fi

# =============================================================================
# Test 10: CORS Configuration
# =============================================================================
print_test "CORS configuration"
if docker compose -f docker-compose.production.yml exec -T gateway-service env | grep "ALLOWED_ORIGINS" | grep -q "homefix.id.vn"; then
    print_pass "CORS configured for homefix.id.vn"
else
    print_fail "CORS not properly configured"
fi

# =============================================================================
# Test 11: Log Files Exist
# =============================================================================
print_test "Log directories exist"
if [ -d "./logs/gateway" ] && [ -d "./logs/ai-service" ] && [ -d "./logs/bls-service" ]; then
    print_pass "Log directories exist"
else
    print_fail "Log directories not found"
fi

# =============================================================================
# Test 12: Data Directories Exist
# =============================================================================
print_test "Data directories exist"
if [ -d "./data/uploads" ] && [ -d "./data/storage" ]; then
    print_pass "Data directories exist"
else
    print_fail "Data directories not found"
fi

# =============================================================================
# Test 13: External Access (if available)
# =============================================================================
print_test "External API access (https://api.homefix.id.vn/health)"
if curl -sf --max-time 5 https://api.homefix.id.vn/health > /dev/null 2>&1; then
    print_pass "External API is accessible"
else
    print_fail "External API not accessible (may need Cloudflare setup)"
fi

# =============================================================================
# Test 14: External Frontend Access (if available)
# =============================================================================
print_test "External frontend access (https://homefix.id.vn)"
if curl -sf --max-time 5 https://homefix.id.vn/ > /dev/null 2>&1; then
    print_pass "External frontend is accessible"
else
    print_fail "External frontend not accessible (may need Cloudflare setup)"
fi

# =============================================================================
# Summary
# =============================================================================
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Verification Summary${NC}"
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Passed: $PASSED${NC}"
echo -e "${RED}Failed: $FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All tests passed! Production is ready.${NC}"
    exit 0
else
    echo -e "${RED}✗ Some tests failed. Check logs for details.${NC}"
    echo "Run: docker compose -f docker-compose.production.yml logs"
    exit 1
fi
