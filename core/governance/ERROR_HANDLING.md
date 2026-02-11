# Governance Error Handling & Response Matrix

Comprehensive error handling for AI governance gates. All errors result in **FAIL** with detailed reporting.

## Error Categories & Responses

| Lỗi (Error) | Điều kiện | Hành động (Action) | Ví dụ |
|---|---|---|---|
| **Thiếu file** (Missing file) | Required path doesn't exist | ❌ FAIL, ghi rõ file | `MISSING: docs/GOVERNANCE.md` |
| **Sai path** (Wrong path) | Path points to wrong location | ❌ FAIL, log path | `WRONG_PATH: expected services/, found app/` |
| **Docs bị sửa** (Docs modified) | Frozen doc was changed | ❌ FAIL, chỉ ra file | `FROZEN_MODIFIED: docs/GOVERNANCE_FROZEN.md` |
| **Code lệch rule** (Code violates rule) | Code doesn't match ruleset | ❌ FAIL, line + rule | `RULE_VIOLATION at line 45: print() not allowed` |
| **Copilot phá luật** (Copilot breaks rule) | AI violates enforcement rule | ❌ FAIL, stop job | `COPILOT_VIOLATION: attempted to modify .md file` |

## Phase-Specific Errors

### STRUCTURE AUDIT (Phase 1)
```json
{
  "status": "FAIL",
  "missing": [
    "docs/",
    "services/",
    "core/governance/"
  ],
  "error_detail": "Missing 3 required directories"
}
```
**Response**: Stop execution, list missing paths, exit 1

### DOCS VERIFY (Phase 2)
```json
{
  "status": "FAIL",
  "modified_files": [
    "docs/GOVERNANCE_FROZEN.md",
    "docs/SECURITY_MODEL.md"
  ],
  "pointer_files": [
    "docs/DEPRECATED.md"
  ],
  "error_detail": "2 frozen docs modified, 1 pointer doc detected"
}
```
**Response**: Identify files, show diff, block merge

### CODE CONSISTENCY (Phase 3)
```json
{
  "status": "FAIL",
  "errors": [
    "Invalid import (custom_rule): services/auth-service/main.py:23",
    "Debug print found: services/user-service/models.py:456"
  ],
  "error_detail": "2 code violations detected"
}
```
**Response**: Show file + line + rule, require manual fix

## Copilot Rule Violations

Absolute blocking conditions:

| Violation | Detection | Action |
|---|---|---|
| `.md` file modified | File in `docs/` changed | ❌ IMMEDIATE FAIL, audit log |
| Direct script call | Script executed without orchestrator | ❌ IMMEDIATE FAIL, audit log |
| Auto-fix attempted | Code auto-modified | ❌ IMMEDIATE FAIL, audit log |
| No audit output | Audit JSON not generated | ❌ IMMEDIATE FAIL, exit 1 |

## Remediation Workflow

1. **Detect**: Governance gate runs, detects error
2. **Report**: Specific error type logged to JSON
3. **Block**: Exit code 1, merge blocked
4. **Notify**: PR comment with error + fix steps
5. **Fix**: Developer fixes violation locally
6. **Retry**: Re-run `pwsh tools/governance_run.ps1`
7. **Pass**: All gates pass, merge allowed

## Audit Output Format (All Phases)

```json
{
  "timestamp": "2026-01-25T20:00:00Z",
  "phase": "code|docs|structure",
  "status": "PASS|FAIL",
  "checked": 381,
  "errors": [
    "ERROR_TYPE: file/line/rule"
  ],
  "duration_ms": 1234
}
```

## CI/CD Integration

GitHub Actions automatically:
1. Runs governance on PR/push
2. Uploads `audit/` artifacts
3. Comments on PR with error details
4. Blocks merge if any phase fails
5. Logs all violations for audit trail

## No Exceptions

- ❌ No auto-fix without human review
- ❌ No markdown edits from copilot
- ❌ No skipping governance phases
- ❌ No direct script execution
- ✅ All errors must be manually resolved
