# ============================================
# File: hccvn-runtime/tools/scripts/generate_openapi.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): sys, os, json, yaml, pathlib, typing, importlib, importlib.util
# Imports (VI): sys, os, json, yaml, pathlib, typing, importlib, importlib.util
# Functions (EN): load_fastapi_app, extract_openapi_from_service, merge_openapi_specs, remove_ml_fields, main
# Functions (VI): load_fastapi_app, extract_openapi_from_service, merge_openapi_specs, remove_ml_fields, main
# Classes (EN): none
# Classes (VI): none
# Variables (EN): PROJECT_ROOT, SERVICES
# Variables (VI): PROJECT_ROOT, SERVICES
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: scripts/generate_openapi.py
Purpose: Generate canonical OpenAPI 3.1 specification from all FastAPI services
EN: Extracts OpenAPI from each service and aggregates into single spec
VI: Trích xuất OpenAPI từ mỗi dịch vụ và tổng hợp thành spec duy nhất

RULES:
- Backend FastAPI is source of truth
- No schema guessing
- Respect router prefixes and versioning
- Output must be OpenAPI 3.1
- One spec per system (aggregated)
"""

import sys
import os
import json
import yaml
from pathlib import Path
from typing import Dict, Any, List
from importlib import import_module
import importlib.util

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Service configurations with their main app paths
SERVICES = [
    {
        "name": "auth-service",
        "path": "services/auth-service/app/main.py",
        "prefix": "/api/auth",
        "tags": ["Authentication", "Admin"],
    },
    {
        "name": "user-service",
        "path": "services/user-service/app/main.py",
        "prefix": "/api/users",
        "tags": ["Users", "Profiles", "Feedback"],
    },
    {
        "name": "business-licensing-service",
        "path": "services/business-licensing-service/app/main.py",
        "prefix": "/api/v1",
        "tags": ["procedures", "reviews", "UC01", "UC02", "UC03", "UC04"],
    },
    {
        "name": "ai-procedure-service",
        "path": "services/ai-procedure-service/app/main.py",
        "prefix": "/api/v1",
        "tags": ["documents", "ai-analysis", "workflows", "legal-guidance"],
    },
    {
        "name": "data-ingestion-service",
        "path": "services/data-ingestion-service/app/main.py",
        "prefix": "/api/v1",
        "tags": ["ingestion", "uploads"],
    },
]


def load_fastapi_app(service_path: str, service_name: str) -> Any:
    """
    Load FastAPI app from service main.py
    
    Args:
        service_path: Relative path to service main.py
        service_name: Name of the service for sys.path manipulation
        
    Returns:
        FastAPI app instance
    """
    full_path = PROJECT_ROOT / service_path
    
    if not full_path.exists():
        raise FileNotFoundError(f"Service not found: {full_path}")
    
    # Add service directory to Python path
    service_dir = full_path.parent.parent
    if str(service_dir) not in sys.path:
        sys.path.insert(0, str(service_dir))
    
    # Load module dynamically
    spec = importlib.util.spec_from_file_location(f"{service_name}_main", full_path)
    module = importlib.util.module_from_spec(spec)
    
    try:
        spec.loader.exec_module(module)
    except Exception as e:
        print(f"Warning: Could not load {service_path}: {e}")
        # Remove from path
        if str(service_dir) in sys.path:
            sys.path.remove(str(service_dir))
        return None
    
    # Get app instance
    if hasattr(module, "app"):
        app = module.app
        # Remove from path after loading
        if str(service_dir) in sys.path:
            sys.path.remove(str(service_dir))
        return app
    else:
        if str(service_dir) in sys.path:
            sys.path.remove(str(service_dir))
        raise ValueError(f"No 'app' found in {service_path}")


def extract_openapi_from_service(service_name: str, service_config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract OpenAPI spec from a single service
    
    Args:
        service_name: Name of the service
        service_config: Service configuration dict
        
    Returns:
        OpenAPI spec dict for the service
    """
    print(f"Extracting OpenAPI from {service_name}...")
    
    try:
        app = load_fastapi_app(service_config["path"], service_name)
        
        if app is None:
            print(f"Skipping {service_name} - could not load app")
            return {}
        
        # Get OpenAPI schema from FastAPI app
        openapi_schema = app.openapi()
        
        # Normalize operation IDs: service__router__action
        if "paths" in openapi_schema:
            for path, methods in openapi_schema["paths"].items():
                for method, operation in methods.items():
                    if method in ["get", "post", "put", "patch", "delete", "options", "head"]:
                        # Get original operationId or generate one
                        original_op_id = operation.get("operationId", "")
                        
                        # Normalize to service__router__action
                        operation["operationId"] = f"{service_name}__{original_op_id}"
                        
                        # Ensure tags include service name
                        tags = operation.get("tags", [])
                        if service_name not in [t.lower() for t in tags]:
                            tags.insert(0, service_name)
                        operation["tags"] = tags
        
        return openapi_schema
        
    except Exception as e:
        print(f"Error extracting from {service_name}: {e}")
        import traceback
        traceback.print_exc()
        return {}


def merge_openapi_specs(service_specs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Merge multiple OpenAPI specs into a single canonical spec
    
    Args:
        service_specs: List of OpenAPI spec dicts
        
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

Complete API specification for the HCCVN-AI platform covering all microservices.

## Services
- **auth-service**: Authentication and user management
- **user-service**: User profiles and feedback
- **business-licensing-service**: Business license procedures (UC01-04)
- **ai-procedure-service**: AI-guided procedure processing
- **data-ingestion-service**: Document ingestion and processing

## Security
All endpoints (except registration/login) require JWT authentication:
```
Authorization: Bearer <access_token>
```

## Rate Limiting
API requests are rate-limited per service. See individual service documentation.
            """,
            "contact": {
                "name": "HCCVN-AI Team",
                "email": "support@hccvn-ai.gov.vn"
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
                "description": "Local development (gateway)"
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
                    "description": "JWT access token obtained from /api/auth/login"
                }
            }
        },
        "tags": [],
        "security": [
            {"BearerAuth": []}
        ]
    }
    
    # Merge paths
    for spec in service_specs:
        if not spec or "paths" not in spec:
            continue
            
        for path, methods in spec.get("paths", {}).items():
            if path not in merged["paths"]:
                merged["paths"][path] = {}
            
            # Merge methods
            for method, operation in methods.items():
                merged["paths"][path][method] = operation
    
    # Merge schemas
    for spec in service_specs:
        if not spec:
            continue
            
        components = spec.get("components", {})
        schemas = components.get("schemas", {})
        
        for schema_name, schema_def in schemas.items():
            # Avoid duplicate schemas (keep first occurrence)
            if schema_name not in merged["components"]["schemas"]:
                merged["components"]["schemas"][schema_name] = schema_def
    
    # Collect unique tags
    tags_set = set()
    for spec in service_specs:
        if not spec:
            continue
        for tag in spec.get("tags", []):
            tag_name = tag.get("name") if isinstance(tag, dict) else tag
            if tag_name:
                tags_set.add(tag_name)
    
    # Add service tags
    merged["tags"] = [
        {"name": "auth-service", "description": "Authentication and user management"},
        {"name": "user-service", "description": "User profiles and AI feedback"},
        {"name": "business-licensing-service", "description": "Business licensing procedures"},
        {"name": "ai-procedure-service", "description": "AI-guided procedure analysis"},
        {"name": "data-ingestion-service", "description": "Document ingestion and uploads"},
        {"name": "health", "description": "Health check endpoints"},
    ]
    
    # Add operational tags
    for tag in sorted(tags_set):
        if tag not in [t["name"] for t in merged["tags"]]:
            merged["tags"].append({"name": tag, "description": f"{tag} endpoints"})
    
    return merged


def remove_ml_fields(spec: Dict[str, Any]) -> Dict[str, Any]:
    """
    Remove ML/inference fields from OpenAPI spec
    
    Args:
        spec: OpenAPI spec dict
        
    Returns:
        Cleaned spec without ML fields
    """
    # Keywords to exclude
    ml_keywords = [
        "inference", "model", "prediction", "training",
        "ml_", "ai_score", "confidence_threshold"
    ]
    
    def clean_dict(d: Dict) -> Dict:
        """Recursively remove ML-related fields"""
        if not isinstance(d, dict):
            return d
            
        cleaned = {}
        for key, value in d.items():
            # Skip ML-related keys
            if any(keyword in key.lower() for keyword in ml_keywords):
                continue
                
            if isinstance(value, dict):
                cleaned[key] = clean_dict(value)
            elif isinstance(value, list):
                cleaned[key] = [clean_dict(item) if isinstance(item, dict) else item for item in value]
            else:
                cleaned[key] = value
        
        return cleaned
    
    return clean_dict(spec)


def main():
    """Generate canonical OpenAPI specification"""
    print("=" * 80)
    print("GENERATING CANONICAL OPENAPI SPECIFICATION")
    print("=" * 80)
    
    # Extract specs from each service
    service_specs = []
    for service_config in SERVICES:
        service_name = service_config["name"]
        spec = extract_openapi_from_service(service_name, service_config)
        if spec:
            service_specs.append(spec)
    
    print(f"\nExtracted {len(service_specs)} service specifications")
    
    # Merge all specs
    print("\nMerging specifications...")
    merged_spec = merge_openapi_specs(service_specs)
    
    # Remove ML/inference fields
    print("Removing ML/inference fields...")
    cleaned_spec = remove_ml_fields(merged_spec)
    
    # Ensure /health endpoints are included
    if "/health" not in cleaned_spec.get("paths", {}):
        cleaned_spec["paths"]["/health"] = {
            "get": {
                "tags": ["health"],
                "summary": "Health check endpoint",
                "description": "Returns service health status",
                "operationId": "health_check",
                "responses": {
                    "200": {
                        "description": "Service is healthy",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "status": {"type": "string", "example": "healthy"}
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    
    # Write to YAML file
    output_file = PROJECT_ROOT / "docs" / "openapi" / "openapi.yaml"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    print(f"\nWriting OpenAPI spec to: {output_file}")
    with open(output_file, "w", encoding="utf-8") as f:
        yaml.dump(cleaned_spec, f, sort_keys=False, allow_unicode=True, default_flow_style=False)
    
    # Also write JSON version
    json_file = PROJECT_ROOT / "docs" / "openapi" / "openapi.json"
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(cleaned_spec, f, indent=2, ensure_ascii=False)
    
    # Print statistics
    print("\n" + "=" * 80)
    print("GENERATION COMPLETE")
    print("=" * 80)
    print(f"Paths: {len(cleaned_spec.get('paths', {}))}")
    print(f"Schemas: {len(cleaned_spec.get('components', {}).get('schemas', {}))}")
    print(f"Tags: {len(cleaned_spec.get('tags', []))}")
    print(f"\nOutput files:")
    print(f"  - {output_file}")
    print(f"  - {json_file}")
    print("\nValidation command:")
    print(f"  openapi-generator-cli validate -i {output_file}")


if __name__ == "__main__":
    main()