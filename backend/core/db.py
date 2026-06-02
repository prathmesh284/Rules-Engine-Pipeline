"""Supabase client and database operations."""

import os
from dotenv import load_dotenv
from supabase import create_client, Client
from typing import Dict, List, Any, Optional

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Missing SUPABASE_URL or SUPABASE_KEY in .env file")

# Use anonymous key for regular operations
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Use service role key for admin operations (initialization, etc)
supabase_admin: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY) if SUPABASE_SERVICE_KEY else supabase


async def get_user_by_id(user_id: str) -> Optional[Dict[str, Any]]:
    """Fetch user profile."""
    try:
        response = supabase_admin.table("users").select("*").eq("id", user_id).single().execute()
        return response.data if response.data else None
    except Exception as e:
        print(f"Error fetching user {user_id}: {e}")
        return None


async def get_all_users() -> List[Dict[str, Any]]:
    """Fetch all users."""
    try:
        response = supabase_admin.table("users").select("*").execute()
        return response.data if response.data else []
    except Exception as e:
        print(f"Error fetching users: {e}")
        return []


async def get_all_hierarchy_levels(org_id: str) -> Dict[str, Dict[str, Any]]:
    """Fetch all hierarchy levels for organization."""
    try:
        response = supabase_admin.table("hierarchy_levels").select("*").eq("org_id", org_id).execute()
        # Convert to dict keyed by ID
        result = {}
        for level in response.data or []:
            result[level['id']] = level
        return result
    except Exception as e:
        print(f"Error fetching hierarchy levels: {e}")
        return {}


async def get_all_knowledge_nodes(org_id: str) -> Dict[str, Dict[str, Any]]:
    """Fetch all knowledge nodes for organization."""
    try:
        response = supabase_admin.table("knowledge_nodes").select("*").eq("org_id", org_id).execute()
        # Convert to dict keyed by ID
        result = {}
        for node in response.data or []:
            result[node['id']] = node
        return result
    except Exception as e:
        print(f"Error fetching knowledge nodes: {e}")
        return {}


async def get_knowledge_nodes_by_hierarchy_levels(
    org_id: str,
    hierarchy_level_ids: List[str],
    include_zone2: bool = True
) -> Dict[str, Dict[str, Any]]:
    """Fetch only knowledge nodes for the requested hierarchy levels plus optional global zone nodes."""
    try:
        result = {}

        if hierarchy_level_ids:
            response = (
                supabase_admin.table("knowledge_nodes")
                .select("*")
                .eq("org_id", org_id)
                .in_("hierarchy_level_id", hierarchy_level_ids)
                .execute()
            )
            for node in response.data or []:
                result[node['id']] = node

        if include_zone2:
            zone2_resp = (
                supabase_admin.table("knowledge_nodes")
                .select("*")
                .eq("org_id", org_id)
                .eq("zone", 2)
                .execute()
            )
            for node in zone2_resp.data or []:
                result[node['id']] = node

        return result
    except Exception as e:
        print(f"Error fetching filtered knowledge nodes: {e}")
        return {}


async def get_organization(org_id: str) -> Optional[Dict[str, Any]]:
    """Fetch organization details."""
    try:
        response = supabase_admin.table("organizations").select("*").eq("id", org_id).single().execute()
        return response.data if response.data else None
    except Exception as e:
        print(f"Error fetching organization {org_id}: {e}")
        return None
