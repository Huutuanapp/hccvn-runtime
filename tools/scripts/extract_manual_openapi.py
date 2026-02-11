# ============================================
# File: hccvn-runtime/tools/scripts/extract_manual_openapi.py
# Description (EN):
# Module source file.
# Description (VI):
# Tap tin ma nguon cho module.
# Imports (EN): json, yaml, pathlib, typing
# Imports (VI): json, yaml, pathlib, typing
# Functions (EN): create_manual_specs
# Functions (VI): create_manual_specs
# Classes (EN): none
# Classes (VI): none
# Variables (EN): PROJECT_ROOT, SERVICE_SPECS
# Variables (VI): PROJECT_ROOT, SERVICE_SPECS
# ============================================
"""
GOVERNED_BY_SSOT: GOVERNANCE_FROZEN.md
"""
"""
File: scripts/extract_manual_openapi.py
Purpose: Manually construct OpenAPI spec from router inspection (no imports)
EN: Parses FastAPI routers directly to extract OpenAPI without running apps
VI: Phân tích router FastAPI trực tiếp để trích xuất OpenAPI mà không chạy ứng dụng
"""

import json
import yaml
from pathlib import Path
from typing import Dict, Any

PROJECT_ROOT = Path(__file__).parent.parent

# Manually defined service specs based on code inspection
SERVICE_SPECS = {
    "user-service": {
        "paths": {
            "/api/users/profile": {
                "get": {
                    "tags": ["user-service", "profiles"],
                    "summary": "Get user profile",
                    "operationId": "user-service__get_profile",
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "200": {
                            "description": "User profile data",
                            "content": {"application/json": {"schema": {"$ref": "#/components/schemas/UserProfile"}}}
                        }
                    }
                },
                "put": {
                    "tags": ["user-service", "profiles"],
                    "summary": "Update user profile",
                    "operationId": "user-service__update_profile",
                    "security": [{"BearerAuth": []}],
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": {"$ref": "#/components/schemas/UserProfileUpdate"}}}
                    },
                    "responses": {
                        "200": {"description": "Profile updated"}
                    }
                }
            },
            "/api/users/feedback": {
                "post": {
                    "tags": ["user-service", "feedback"],
                    "summary": "Submit AI feedback",
                    "operationId": "user-service__submit_feedback",
                    "security": [{"BearerAuth": []}],
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": {"$ref": "#/components/schemas/FeedbackRequest"}}}
                    },
                    "responses": {
                        "201": {"description": "Feedback submitted"}
                    }
                }
            },
            "/health": {
                "get": {
                    "tags": ["health"],
                    "summary": "Health check",
                    "operationId": "user-service__health",
                    "responses": {
                        "200": {"description": "Service is healthy"}
                    }
                }
            }
        },
        "schemas": {
            "UserProfile": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "integer"},
                    "email": {"type": "string"},
                    "department": {"type": "string"},
                    "role": {"type": "string"},
                    "position": {"type": "string"}
                }
            },
            "UserProfileUpdate": {
                "type": "object",
                "properties": {
                    "department": {"type": "string"},
                    "position": {"type": "string"}
                }
            },
            "FeedbackRequest": {
                "type": "object",
                "properties": {
                    "action": {"type": "string"},
                    "target": {"type": "string"},
                    "feedback_type": {"type": "string", "enum": ["positive", "negative", "neutral"]},
                    "comment": {"type": "string"}
                }
            }
        }
    },
    
    "business-licensing-service": {
        "paths": {
            "/api/v1/procedures": {
                "get": {
                    "tags": ["business-licensing-service", "procedures"],
                    "summary": "List procedures",
                    "operationId": "business-licensing-service__list_procedures",
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "200": {"description": "List of procedures"}
                    }
                },
                "post": {
                    "tags": ["business-licensing-service", "procedures"],
                    "summary": "Create procedure",
                    "operationId": "business-licensing-service__create_procedure",
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "201": {"description": "Procedure created"}
                    }
                }
            },
            "/api/v1/procedures/{procedure_id}": {
                "get": {
                    "tags": ["business-licensing-service", "procedures"],
                    "summary": "Get procedure details",
                    "operationId": "business-licensing-service__get_procedure",
                    "security": [{"BearerAuth": []}],
                    "parameters": [
                        {"name": "procedure_id", "in": "path", "required": True, "schema": {"type": "integer"}}
                    ],
                    "responses": {
                        "200": {"description": "Procedure details"}
                    }
                }
            },
            "/api/v1/uc01/registration": {
                "post": {
                    "tags": ["business-licensing-service", "UC01"],
                    "summary": "Business registration (UC-01)",
                    "operationId": "business-licensing-service__uc01_register",
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "201": {"description": "Registration submitted"}
                    }
                }
            },
            "/api/v1/uc02/amendment": {
                "post": {
                    "tags": ["business-licensing-service", "UC02"],
                    "summary": "Business amendment (UC-02)",
                    "operationId": "business-licensing-service__uc02_amend",
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "201": {"description": "Amendment submitted"}
                    }
                }
            },
            "/api/v1/uc03/termination": {
                "post": {
                    "tags": ["business-licensing-service", "UC03"],
                    "summary": "Business termination (UC-03)",
                    "operationId": "business-licensing-service__uc03_terminate",
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "201": {"description": "Termination submitted"}
                    }
                }
            },
            "/api/v1/uc04/authorization": {
                "post": {
                    "tags": ["business-licensing-service", "UC04"],
                    "summary": "Business authorization (UC-04)",
                    "operationId": "business-licensing-service__uc04_authorize",
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "201": {"description": "Authorization granted"}
                    }
                }
            },
            "/health": {
                "get": {
                    "tags": ["health"],
                    "summary": "Health check",
                    "operationId": "business-licensing-service__health",
                    "responses": {
                        "200": {"description": "Service is healthy"}
                    }
                }
            }
        }
    },
    
    "ai-procedure-service": {
        "paths": {
            "/api/v1/documents/upload": {
                "post": {
                    "tags": ["ai-procedure-service", "documents"],
                    "summary": "Upload document",
                    "operationId": "ai-procedure-service__upload_document",
                    "security": [{"BearerAuth": []}],
                    "requestBody": {
                        "required": True,
                        "content": {"multipart/form-data": {"schema": {"type": "object"}}}
                    },
                    "responses": {
                        "201": {"description": "Document uploaded"}
                    }
                }
            },
            "/api/v1/analysis/procedure": {
                "post": {
                    "tags": ["ai-procedure-service", "analysis"],
                    "summary": "Analyze procedure",
                    "operationId": "ai-procedure-service__analyze_procedure",
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "200": {"description": "Analysis complete"}
                    }
                }
            },
            "/api/v1/workflows": {
                "get": {
                    "tags": ["ai-procedure-service", "workflows"],
                    "summary": "List workflows",
                    "operationId": "ai-procedure-service__list_workflows",
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "200": {"description": "Workflows list"}
                    }
                }
            },
            "/api/v1/legal/guidance": {
                "post": {
                    "tags": ["ai-procedure-service", "legal"],
                    "summary": "Get legal guidance",
                    "operationId": "ai-procedure-service__get_guidance",
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "200": {"description": "Legal guidance"}
                    }
                }
            },
            "/health": {
                "get": {
                    "tags": ["health"],
                    "summary": "Health check",
                    "operationId": "ai-procedure-service__health",
                    "responses": {
                        "200": {"description": "Service is healthy"}
                    }
                }
            }
        }
    },
    
    "data-ingestion-service": {
        "paths": {
            "/api/v1/ingestion/upload": {
                "post": {
                    "tags": ["data-ingestion-service", "ingestion"],
                    "summary": "Upload file for ingestion",
                    "operationId": "data-ingestion-service__upload_file",
                    "security": [{"BearerAuth": []}],
                    "requestBody": {
                        "required": True,
                        "content": {"multipart/form-data": {"schema": {"type": "object"}}}
                    },
                    "responses": {
                        "201": {"description": "File uploaded"}
                    }
                }
            },
            "/api/v1/ingestion/status/{ingestion_id}": {
                "get": {
                    "tags": ["data-ingestion-service", "ingestion"],
                    "summary": "Check ingestion status",
                    "operationId": "data-ingestion-service__check_status",
                    "security": [{"BearerAuth": []}],
                    "parameters": [
                        {"name": "ingestion_id", "in": "path", "required": True, "schema": {"type": "string"}}
                    ],
                    "responses": {
                        "200": {"description": "Ingestion status"}
                    }
                }
            },
            "/health": {
                "get": {
                    "tags": ["health"],
                    "summary": "Health check",
                    "operationId": "data-ingestion-service__health",
                    "responses": {
                        "200": {"description": "Service is healthy"}
                    }
                }
            },
            "/ready": {
                "get": {
                    "tags": ["health"],
                    "summary": "Readiness check",
                    "operationId": "data-ingestion-service__ready",
                    "responses": {
                        "200": {"description": "Service is ready"}
                    }
                }
            }
        }
    }
}


def create_manual_specs():
    """Create manual OpenAPI specs for services that failed auto-extraction"""
    output_dir = PROJECT_ROOT / "docs" / "openapi"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    for service_name, spec_data in SERVICE_SPECS.items():
        spec_file = output_dir / f"{service_name}.json"
        
        # Create minimal OpenAPI spec
        spec = {
            "openapi": "3.1.0",
            "info": {
                "title": service_name,
                "version": "1.0.0"
            },
            "paths": spec_data.get("paths", {}),
            "components": {
                "schemas": spec_data.get("schemas", {}),
                "securitySchemes": {
                    "BearerAuth": {
                        "type": "http",
                        "scheme": "bearer",
                        "bearerFormat": "JWT"
                    }
                }
            }
        }
        
        with open(spec_file, "w", encoding="utf-8") as f:
            json.dump(spec, f, indent=2)
        
        print(f"✓ Created {service_name}.json ({len(spec['paths'])} paths)")


if __name__ == "__main__":
    print("Creating manual OpenAPI specs...")
    create_manual_specs()
    print("\nNow run: python scripts/aggregate_openapi.py")