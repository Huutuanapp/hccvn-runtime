# ============================================
# File: hccvn-runtime/tools/scripts/aggregate_openapi.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): json, yaml, subprocess, sys, pathlib, typing
# Imports (VI): json, yaml, subprocess, sys, pathlib, typing
# Functions (EN): extract_service_spec, load_service_spec, normalize_operation_ids, merge_openapi_specs, remove_ml_inference_fields, main
# Functions (VI): extract_service_spec, load_service_spec, normalize_operation_ids, merge_openapi_specs, remove_ml_inference_fields, main
# Classes (EN): none
# Classes (VI): none
# Variables (EN): PROJECT_ROOT, SERVICES
# Variables (VI): PROJECT_ROOT, SERVICES
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: scripts/aggregate_openapi.py
Purpose: Aggregate individual service OpenAPI specs into single canonical spec
EN: Merges pre-extracted service specs into unified OpenAPI 3.1 document
VI: Gộp các spec dịch vụ đã trích xuất thành tài liệu OpenAPI 3.1 thống nhất
"""

import json
import yaml
import subprocess
import sys
from pathlib import Path
from typing import Dict, Any, List

PROJECT_ROOT = Path(__file__).parent.parent

# Services to extract
SERVICES = [
    {
        "name": "auth-service",
        "prefix": "/api/auth",
        "description": "Authentication and authorization service with JWT tokens, role-based access control, and 2FA support",
    },
    {
        "name": "user-service", 
        "prefix": "/api/users",
        "description": "User profile management, department/role tracking, and AI feedback collection",
    },
    {
        "name": "business-licensing-service",
        "prefix": "/api/v1",
        "description": "Business licensing procedures including registration (UC01), amendment (UC02), termination (UC03), and authorization (UC04)",
    },
    {
        "name": "ai-procedure-service",
        "prefix": "/api/v1",
        "description": "AI-guided procedure processing with document analysis, workflow training, and legal guidance",
    },
    {
        "name": "data-ingestion-service",
        "prefix": "/api/v1",
        "description": "High-throughput document ingestion from multiple sources (folder watch, email, REST API)",
    },
]


def extract_service_spec(service_name: str) -> bool:
    """
    Extract OpenAPI spec from a service using subprocess
    
    Args:
        service_name: Name of the service to extract
        
    Returns:
        True if successful, False otherwise
    """
    print(f"Extracting {service_name}...")
    
    try:
        result = subprocess.run(
            [sys.executable, "scripts/extract_service_openapi.py", service_name],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            print(f"  [OK] {service_name} extracted successfully")
            return True
        else:
            print(f"  [FAIL] {service_name} failed:")
            print(f"    {result.stderr[:200]}")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"  [TIMEOUT] {service_name} timed out")
        return False
    except Exception as e:
        print(f"  [ERROR] {service_name} error: {e}")
        return False


def load_service_spec(service_name: str) -> Dict[str, Any]:
    """Load extracted OpenAPI spec from JSON file"""
    spec_file = PROJECT_ROOT / "docs" / "openapi" / f"{service_name}.json"
    
    if not spec_file.exists():
        print(f"Warning: {service_name}.json not found")
        return {}
    
    with open(spec_file, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize_operation_ids(spec: Dict[str, Any], service_name: str) -> Dict[str, Any]:
    """
    Normalize operationIds to format: service__router__action
    
    Args:
        spec: OpenAPI spec dict
        service_name: Name of service
        
    Returns:
        Modified spec with normalized operationIds
    """
    if "paths" not in spec:
        return spec
    
    for path, methods in spec["paths"].items():
        for method, operation in methods.items():
            if method in ["get", "post", "put", "patch", "delete", "options", "head"]:
                # Get original operationId
                original_op_id = operation.get("operationId", "unknown")
                
                # Normalize: service__operationId
                operation["operationId"] = f"{service_name}__{original_op_id}"
                
                # Ensure service tag is present
                tags = operation.get("tags", [])
                if service_name not in tags:
                    tags.insert(0, service_name)
                operation["tags"] = tags
    
    return spec


def merge_openapi_specs(service_specs: List[Dict[str, Any]], services_config: List[Dict]) -> Dict[str, Any]:
    """
    Merge multiple OpenAPI specs into single canonical spec
    
    Args:
        service_specs: List of service OpenAPI specs
        services_config: List of service configurations
        
    Returns:
        Merged OpenAPI 3.1 spec
    """
    merged = {
        "openapi": "3.1.0",
        "info": {
            "title": "HCCVN-AI Platform API",
            "version": "1.0.0",
            "description": """
# HCCVN-AI Government Services Platform

Complete API specification for the HCCVN-AI AI-powered government services platform.

## Overview
This platform digitizes and automates Vietnamese business licensing procedures using AI-guided workflows, natural language processing, and intelligent document analysis.

## Services

### 🔐 Authentication Service
- JWT-based authentication with access and refresh tokens
- Role-based access control (RECEIVER, REVIEWER, APPROVER, ADMIN)
- Two-factor authentication (TOTP)
- Account management and audit logging

### 👤 User Service  
- User profile management (department, role, position)
- User behavior tracking for compliance
- AI learning feedback collection
- Append-only audit logs

### 📋 Business Licensing Service
- **UC-01**: Business registration procedures
- **UC-02**: Business amendment/modification
- **UC-03**: Business termination/dissolution
- **UC-04**: Authorization and delegation
- Document review workflows
- AI teaching for training datasets

### 🤖 AI Procedure Service
- Document upload and analysis
- AI-guided procedure recommendations
- Workflow training and optimization
- Legal guidance and compliance checking

### 📥 Data Ingestion Service
- Multi-source document ingestion (folder watch, email IMAP, REST API)
- Deduplication and chunking
- Metadata extraction and storage
- High-throughput processing

## Authentication

All endpoints (except `/api/auth/register` and `/api/auth/login`) require JWT authentication:

```http
Authorization: Bearer <access_token>
```

Get tokens via:
1. Register: `POST /api/auth/register`
2. Activate email: `POST /api/auth/activate`
3. Login: `POST /api/auth/login`

Tokens expire after configured period. Use refresh token to get new access token.

## Rate Limiting

API endpoints are rate-limited to prevent abuse:
- Authentication endpoints: 10 requests/minute
- Other endpoints: 100 requests/minute per user

## Error Handling

Standard HTTP status codes:
- `200`: Success
- `201`: Created
- `400`: Bad request (validation error)
- `401`: Unauthorized (missing/invalid token)
- `403`: Forbidden (insufficient permissions)
- `404`: Not found
- `422`: Unprocessable entity (invalid data)
- `429`: Too many requests (rate limit)
- `500`: Internal server error

Error response format:
```json
{
  "detail": "Error message in Vietnamese",
  "error_code": "SPECIFIC_ERROR_CODE"
}
```

## Health Checks

All services expose health endpoints:
- `GET /health`: Liveness probe (service is running)
- `GET /ready`: Readiness probe (service ready for traffic)

## Versioning

API versioning follows semantic versioning:
- Current version: `v1`
- Breaking changes increment major version
- New endpoints increment minor version
            """,
            "contact": {
                "name": "HCCVN-AI Development Team",
                "email": "support@hccvn-ai.gov.vn",
                "url": "https://hccvn-ai.gov.vn"
            },
            "license": {
                "name": "Proprietary",
                "url": "https://hccvn-ai.gov.vn/license"
            }
        },
        "servers": [
            {
                "url": "https://api.hccvn-ai.gov.vn",
                "description": "Production server"
            },
            {
                "url": "https://staging-api.hccvn-ai.gov.vn",
                "description": "Staging server"
            },
            {
                "url": "http://localhost:8080",
                "description": "Local development (API Gateway)"
            }
        ],
        "paths": {},
        "components": {
            "schemas": {},
            "securitySchemes": {
                "BearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT",
                    "description": "JWT access token obtained from POST /api/auth/login endpoint. Include in Authorization header: `Bearer <token>`"
                }
            },
            "responses": {
                "UnauthorizedError": {
                    "description": "Authentication token is missing or invalid",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "detail": {"type": "string", "example": "Token không hợp lệ hoặc đã hết hạn"}
                                }
                            }
                        }
                    }
                },
                "ForbiddenError": {
                    "description": "User lacks required permissions",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "detail": {"type": "string", "example": "Không có quyền truy cập"}
                                }
                            }
                        }
                    }
                },
                "NotFoundError": {
                    "description": "Requested resource not found",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "detail": {"type": "string", "example": "Không tìm thấy tài nguyên"}
                                }
                            }
                        }
                    }
                }
            }
        },
        "tags": [],
        "security": [
            {"BearerAuth": []}
        ]
    }
    
    # Merge paths from all services
    for spec in service_specs:
        if not spec or "paths" not in spec:
            continue
        
        for path, methods in spec.get("paths", {}).items():
            if path not in merged["paths"]:
                merged["paths"][path] = {}
            
            # Merge all HTTP methods
            for method, operation in methods.items():
                merged["paths"][path][method] = operation
    
    # Merge schemas (components)
    for spec in service_specs:
        if not spec:
            continue
        
        components = spec.get("components", {})
        schemas = components.get("schemas", {})
        
        for schema_name, schema_def in schemas.items():
            # Keep first occurrence, skip duplicates
            if schema_name not in merged["components"]["schemas"]:
                merged["components"]["schemas"][schema_name] = schema_def
    
    # Build service tags
    for service_config in services_config:
        merged["tags"].append({
            "name": service_config["name"],
            "description": service_config["description"]
        })
    
    # Add health check tag
    merged["tags"].append({
        "name": "health",
        "description": "Service health and readiness endpoints"
    })
    
    return merged


def remove_ml_inference_fields(spec: Dict[str, Any]) -> Dict[str, Any]:
    """
    Remove ML/inference fields from OpenAPI spec per requirements
    
    Args:
        spec: OpenAPI spec dict
        
    Returns:
        Cleaned spec without ML inference fields
    """
    ml_keywords = [
        "inference", "predict", "model", "training",
        "ml_score", "ai_confidence", "threshold"
    ]
    
    def clean_recursive(obj):
        """Recursively remove ML-related fields"""
        if isinstance(obj, dict):
            return {
                k: clean_recursive(v)
                for k, v in obj.items()
                if not any(keyword in k.lower() for keyword in ml_keywords)
            }
        elif isinstance(obj, list):
            return [clean_recursive(item) for item in obj]
        else:
            return obj
    
    return clean_recursive(spec)


def main():
    """Main aggregation workflow"""
    print("=" * 80)
    print("CANONICAL OPENAPI SPEC GENERATOR")
    print("=" * 80)
    print()
    
    # Step 1: Extract specs from each service
    print("STEP 1: Extracting OpenAPI specs from services")
    print("-" * 80)
    
    success_count = 0
    for service in SERVICES:
        if extract_service_spec(service["name"]):
            success_count += 1
    
    print(f"\nExtracted {success_count}/{len(SERVICES)} services")
    print()
    
    # Step 2: Load and normalize
    print("STEP 2: Loading and normalizing specs")
    print("-" * 80)
    
    service_specs = []
    for service in SERVICES:
        spec = load_service_spec(service["name"])
        if spec:
            # Normalize operationIds and tags
            spec = normalize_operation_ids(spec, service["name"])
            service_specs.append(spec)
            print(f"  [OK] {service['name']}: {len(spec.get('paths', {}))} paths")
    
    print()
    
    # Step 3: Merge all specs
    print("STEP 3: Merging specifications")
    print("-" * 80)
    
    merged_spec = merge_openapi_specs(service_specs, SERVICES)
    print(f"  [OK] Merged {len(merged_spec['paths'])} total paths")
    print(f"  [OK] Merged {len(merged_spec['components']['schemas'])} schemas")
    print()
    
    # Step 4: Remove ML/inference fields
    print("STEP 4: Removing ML/inference fields")
    print("-" * 80)
    
    cleaned_spec = remove_ml_inference_fields(merged_spec)
    print("  [OK] Cleaned ML/inference fields")
    print()
    
    # Step 5: Export to YAML and JSON
    print("STEP 5: Exporting canonical spec")
    print("-" * 80)
    
    output_dir = PROJECT_ROOT / "docs" / "openapi"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Write YAML
    yaml_file = output_dir / "openapi.yaml"
    with open(yaml_file, "w", encoding="utf-8") as f:
        yaml.dump(cleaned_spec, f, sort_keys=False, allow_unicode=True, default_flow_style=False, width=120)
    print(f"  [OK] YAML: {yaml_file}")
    
    # Write JSON
    json_file = output_dir / "openapi.json"
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(cleaned_spec, f, indent=2, ensure_ascii=False)
    print(f"  [OK] JSON: {json_file}")
    
    print()
    print("=" * 80)
    print("GENERATION COMPLETE")
    print("=" * 80)
    print()
    print(f"Total paths: {len(cleaned_spec['paths'])}")
    print(f"Total schemas: {len(cleaned_spec['components']['schemas'])}")
    print(f"Total tags: {len(cleaned_spec['tags'])}")
    print()
    print("Validation:")
    print(f"  openapi-generator-cli validate -i {yaml_file}")
    print()
    print("Next steps:")
    print("  1. Review generated spec in docs/openapi/")
    print("  2. Validate with openapi-generator-cli")
    print("  3. Generate client SDKs if needed")
    print("  4. Publish to API documentation platform")


if __name__ == "__main__":
    main()