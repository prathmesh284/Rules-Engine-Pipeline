"""BRAHMO Rules Engine — FastAPI Application (Refactored)"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

from core import (
    get_user_by_id, get_all_users, get_all_hierarchy_levels,
    get_all_knowledge_nodes, get_organization, PipelineOrchestrator
)
from models import User, UserRole
from utils.errors import PipelineExecutionError, UserNotFoundError, DataValidationError


# ============================================================
# Startup
# ============================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize on startup."""
    print("BRAHMO Rules Engine starting...")
    try:
        org = await get_organization("supra")
        if org:
            print(f"✓ Organization loaded: {org['name']}")
        users = await get_all_users()
        users_supra = [u for u in users if u.get("org_id") == "supra"]
        print(f"✓ {len(users_supra)} users loaded")
        nodes = await get_all_knowledge_nodes("supra")
        print(f"✓ {len(nodes)} knowledge nodes loaded")
    except Exception as e:
        print(f"✗ Startup error: {e}")
    yield


app = FastAPI(
    title="BRAHMO Rules Engine",
    description="BFS Traversal + 5-Check Filter Pipeline",
    version="2.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# Request/Response Models
# ============================================================

class RunPipelineRequest(BaseModel):
    """Request to run pipeline for a user."""
    user_id: str
    org_id: str = "supra"


# ============================================================
# API Endpoints
# ============================================================

@app.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok", "service": "BRAHMO Rules Engine"}


@app.get("/users")
async def list_users(org_id: str = "supra") -> Dict[str, Any]:
    """List all users in organization."""
    try:
        users = await get_all_users()
        users = [u for u in users if u.get("org_id") == org_id]
        return {
            "count": len(users),
            "users": [
                {
                    "id": u["id"],
                    "name": u["name"],
                    "role": u["role"],
                    "department": u["department"],
                    "ceiling_level": u["ceiling_level"],
                }
                for u in users
            ],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/pipeline/run")
async def run_pipeline(request: RunPipelineRequest) -> Dict[str, Any]:
    """
    Run the complete BRAHMO Rules Engine pipeline for a user.
    
    Returns: Candidate set with metadata, timing, and pipeline metrics
    """
    try:
        # Load data
        user_dict = await get_user_by_id(request.user_id)
        if not user_dict:
            raise HTTPException(status_code=404, detail=f"User {request.user_id} not found")

        org = await get_organization(request.org_id)
        if not org:
            raise HTTPException(status_code=404, detail=f"Organization {request.org_id} not found")

        hierarchy_levels = await get_all_hierarchy_levels(request.org_id)
        knowledge_nodes = await get_all_knowledge_nodes(request.org_id)

        # Create user object
        user = User(
            id=user_dict["id"],
            org_id=user_dict["org_id"],
            name=user_dict["name"],
            role=UserRole[user_dict["role"]],
            department=user_dict["department"],
            ceiling_level=user_dict["ceiling_level"],
            write_ceiling=user_dict.get("write_ceiling"),
            compliance_clearance=user_dict.get("compliance_clearance", []),
        )

        # Execute pipeline
        orchestrator = PipelineOrchestrator(
            hierarchy_levels=hierarchy_levels,
            knowledge_nodes=knowledge_nodes,
            org_config=org.get('config', {})
        )
        result = await orchestrator.execute(user)

        # Return response
        return result.to_dict()

    except HTTPException:
        raise
    except (PipelineExecutionError, UserNotFoundError, DataValidationError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Pipeline error: {str(e)}")


@app.get("/pipeline/compare")
async def compare_users(user_ids: str, org_id: str = "supra") -> Dict[str, Any]:
    """
    Compare pipeline results for multiple users on the same graph.
    
    user_ids: comma-separated list of user IDs
    """
    try:
        user_list = [uid.strip() for uid in user_ids.split(",")]
        results = []

        for uid in user_list:
            response = await run_pipeline(RunPipelineRequest(user_id=uid, org_id=org_id))
            results.append(response)

        return {
            "comparison": results,
            "user_count": len(results),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
async def root() -> Dict[str, Any]:
    """Root endpoint with API documentation."""
    return {
        "service": "BRAHMO Rules Engine",
        "version": "2.0.0",
        "description": "Deterministic, zero-LLM knowledge graph filtering system for enterprise AI permission management",
        "endpoints": {
            "GET /health": "Health check",
            "GET /users": "List users in organization",
            "POST /pipeline/run": "Run pipeline for a user",
            "GET /pipeline/compare": "Compare pipeline results for multiple users",
        },
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
