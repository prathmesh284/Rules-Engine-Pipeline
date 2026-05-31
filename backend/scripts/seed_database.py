"""Seed the Supabase database with initial data."""

import os
import json
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
# Use service role key for seeding (bypasses RLS)
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_KEY") or os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Missing SUPABASE_URL or SUPABASE_KEY/SUPABASE_SERVICE_KEY in .env file")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def seed_database():
    """Seed the database with hardcoded data."""
    
    print("🌱 Seeding BRAHMO Rules Engine database...\n")
    
    # Step 1: Organization
    print("1️⃣  Seeding organization...")
    org_data = {
        "id": "supra",
        "name": "Supra Multi-Specialty Hospital",
        "segment": "hospital",
        "config": {
            "derivability_threshold": 0.7,
            "max_candidate_set": 50,
            "token_budget": 4000
        }
    }
    try:
        result = supabase.table("organizations").upsert(org_data, on_conflict="id").execute()
        print(f"   ✓ Organization seeded\n")
    except Exception as e:
        print(f"   ✗ Error seeding organization: {e}\n")
        return False
    
    # Step 2: Hierarchy Levels (key levels only for testing)
    print("2️⃣  Seeding hierarchy levels...")
    hierarchy_levels = [
        {"id": "HL-01", "org_id": "supra", "level_number": 1, "level_name": "Hospital", "department": None, "parent_ids": [], "zone": 1},
        {"id": "HL-03-CLIN", "org_id": "supra", "level_number": 3, "level_name": "Clinical Division", "department": None, "parent_ids": ["HL-01"], "zone": 1},
        {"id": "HL-05-ORTHO", "org_id": "supra", "level_number": 5, "level_name": "Orthopaedics Department", "department": "ortho", "parent_ids": ["HL-03-CLIN"], "zone": 1},
        {"id": "HL-05-MED", "org_id": "supra", "level_number": 5, "level_name": "General Medicine Department", "department": "medicine", "parent_ids": ["HL-03-CLIN"], "zone": 1},
        {"id": "HL-GLOBAL", "org_id": "supra", "level_number": 3, "level_name": "Global Constraints", "department": None, "parent_ids": ["HL-01"], "zone": 2},
    ]
    try:
        for level in hierarchy_levels:
            supabase.table("hierarchy_levels").upsert(level, on_conflict="id").execute()
        print(f"   ✓ {len(hierarchy_levels)} hierarchy levels seeded\n")
    except Exception as e:
        print(f"   ✗ Error seeding hierarchy levels: {e}\n")
        return False
    
    # Step 3: Users
    print("3️⃣  Seeding users...")
    users = [
        {"id": "U-PRIYA", "org_id": "supra", "name": "Nurse Priya", "role": "VIEWER", "department": "ortho", "ceiling_level": 10, "write_ceiling": None, "compliance_clearance": []},
        {"id": "U-VIKRAM", "org_id": "supra", "name": "Dr. Vikram (HOD)", "role": "HOD", "department": "ortho", "ceiling_level": 4, "write_ceiling": 4, "compliance_clearance": []},
        {"id": "U-ANANYA", "org_id": "supra", "name": "Dr. Ananya", "role": "EDITOR", "department": "medicine", "ceiling_level": 8, "write_ceiling": 8, "compliance_clearance": []},
        {"id": "U-SHARMA", "org_id": "supra", "name": "Dr. Sharma (HOD)", "role": "HOD", "department": "medicine", "ceiling_level": 4, "write_ceiling": 4, "compliance_clearance": []},
        {"id": "U-RAVI", "org_id": "supra", "name": "Pharmacist Ravi", "role": "VIEWER", "department": "pharmacy", "ceiling_level": 12, "write_ceiling": None, "compliance_clearance": []},
        {"id": "U-SUNITA", "org_id": "supra", "name": "Dr. Sunita (QA)", "role": "QUALITY", "department": "quality", "ceiling_level": 6, "write_ceiling": 8, "compliance_clearance": ["MNPI"]},
        {"id": "U-SURESH", "org_id": "supra", "name": "Admin Suresh", "role": "ADMIN", "department": "admin", "ceiling_level": 1, "write_ceiling": 1, "compliance_clearance": ["MNPI", "PHI", "CONFIDENTIAL"]},
    ]
    try:
        for user in users:
            supabase.table("users").upsert(user, on_conflict="id").execute()
        print(f"   ✓ {len(users)} users seeded\n")
    except Exception as e:
        print(f"   ✗ Error seeding users: {e}\n")
        return False
    
    # Step 4: Knowledge Nodes (sample)
    print("4️⃣  Seeding knowledge nodes...")
    knowledge_nodes = [
        {
            "id": "N-G01",
            "org_id": "supra",
            "hierarchy_level_id": "HL-GLOBAL",
            "type": "CONSTRAINT",
            "title": "Warfarin-NSAID Interaction",
            "content": "CRITICAL: Never prescribe NSAIDs to patients on Warfarin. Risk of life-threatening GI bleed.",
            "importance": 0.98,
            "zone": 2,
            "status": "ACTIVE",
            "derivability_score": 0.15,
            "compliance_tags": [],
            "department": None,
        },
        {
            "id": "N-O01",
            "org_id": "supra",
            "hierarchy_level_id": "HL-05-ORTHO",
            "type": "CONSTRAINT",
            "title": "Post-Op Vitals Monitoring",
            "content": "Post-operative vitals must be recorded every 15 minutes for first 4 hours, then hourly for 24 hours.",
            "importance": 0.94,
            "zone": 1,
            "status": "ACTIVE",
            "derivability_score": 0.35,
            "compliance_tags": [],
            "department": "ortho",
        },
        {
            "id": "N-M01",
            "org_id": "supra",
            "hierarchy_level_id": "HL-05-MED",
            "type": "CONSTRAINT",
            "title": "Diabetic Fasting Protocol",
            "content": "For diabetic patients observing religious fasts — adjust insulin timing, NOT dose.",
            "importance": 0.90,
            "zone": 1,
            "status": "ACTIVE",
            "derivability_score": 0.15,
            "compliance_tags": [],
            "department": "medicine",
        },
    ]
    try:
        for node in knowledge_nodes:
            supabase.table("knowledge_nodes").upsert(node, on_conflict="id").execute()
        print(f"   ✓ {len(knowledge_nodes)} knowledge nodes seeded\n")
    except Exception as e:
        print(f"   ✗ Error seeding knowledge nodes: {e}\n")
        return False
    
    print("✅ Database seeded successfully!\n")
    return True

if __name__ == "__main__":
    try:
        success = seed_database()
        if not success:
            exit(1)
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        exit(1)
