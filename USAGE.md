# BRAHMO Rules Engine — Usage Guide

Complete installation, configuration, and usage instructions.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Running the System](#running-the-system)
5. [API Usage](#api-usage)
6. [Testing](#testing)
7. [Troubleshooting](#troubleshooting)

---

## Prerequisites

Verify you have these installed:

```bash
# Python 3.11 or higher
python --version

# Node.js 18 or higher
node --version

# Git (any version)
git --version
```

If not installed:
- **Python:** https://www.python.org/downloads/ (3.11+)
- **Node.js:** https://nodejs.org/en/download/ (18+)
- **Git:** https://git-scm.com/

---

## Installation

### Step 1: Clone Repository

```bash
cd /path/to/projects
git clone <repository-url>
cd "Astroum AI - Rules Engine Pipeline"
```

### Step 2: Setup Supabase (Database)

1. **Create account** at https://supabase.com (free tier sufficient)

2. **Create project:**
   - Click "New Project"
   - Name: "brahmo-rules-engine"
   - Password: Generate random (save somewhere)
   - Wait ~2 minutes for provisioning

3. **Load schema:**
   - Go to **SQL Editor** → **New Query**
   - Open `supabase/schema.sql` from the repo
   - Copy entire contents
   - Paste into SQL Editor
   - Click **Execute**

4. **Load seed data:**
   - Go to **SQL Editor** → **New Query**
   - Open `supabase/seed.sql` from the repo
   - Copy entire contents
   - Paste into SQL Editor
   - Click **Execute**

5. **Verify data:**
   ```sql
   -- Run these queries in SQL Editor to verify
   SELECT COUNT(*) as node_count FROM knowledge_nodes;     -- Should return 50
   SELECT COUNT(*) as user_count FROM users;               -- Should return 7
   SELECT COUNT(*) as level_count FROM hierarchy_levels;   -- Should return 20
   ```

### Step 3: Backend Setup

```bash
cd backend

# Create Python virtual environment
python -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 4: Configure Backend

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your Supabase credentials
# Open .env in your editor and fill in:
# SUPABASE_URL=https://your-project.supabase.co
# SUPABASE_KEY=your_anon_key
# SUPABASE_SERVICE_KEY=your_service_key  (for admin operations)
```

**Finding your credentials in Supabase:**
1. Go to your Supabase project
2. Click **Settings** (gear icon, bottom left)
3. Click **API** (left menu)
4. Copy **Project URL** → paste as `SUPABASE_URL`
5. Copy **anon public** key → paste as `SUPABASE_KEY`
6. Copy **service_role secret** key → paste as `SUPABASE_SERVICE_KEY`

### Step 5: Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# (Optional) Create .env.local if you need custom API URL
# API_URL=http://localhost:8000
```

---

## Running the System

You need **two terminal windows** running simultaneously.

### Terminal 1: Start Backend API

```bash
cd backend
source venv/bin/activate  # macOS/Linux: . venv/Scripts/activate on Windows
python main.py
```

**Expected output:**
```
Uvicorn running on http://0.0.0.0:8000
Press CTRL+C to quit
```

Verify the API is running:
```bash
# In another terminal:
curl http://localhost:8000/health
# Should return: {"status":"ok","service":"BRAHMO Rules Engine"}
```

### Terminal 2: Start Frontend

```bash
cd frontend
npm run dev
```

**Expected output:**
```
ready - started server on 0.0.0.0:3000, url: http://localhost:3000
```

### Access the Application

Open http://localhost:3000 in your browser. You should see:
- **User Selector dropdown** (top left)
- **Run Pipeline button**
- **Funnel visualization** (filter stages)
- **Results table** (candidate nodes)

---

## API Usage

### Base URL
```
http://localhost:8000
```

### Endpoints

#### 1. Health Check
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "ok",
  "service": "BRAHMO Rules Engine"
}
```

---

#### 2. List All Users
```bash
curl http://localhost:8000/users?org_id=supra
```

**Response:**
```json
{
  "count": 7,
  "users": [
    {
      "id": "U-PRIYA",
      "name": "Nurse Priya",
      "role": "VIEWER",
      "department": "Orthopaedics",
      "ceiling_level": 10
    },
    ...
  ]
}
```

---

#### 3. Run Pipeline (Main Endpoint)
```bash
curl -X POST http://localhost:8000/pipeline/run \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "U-PRIYA",
    "org_id": "supra"
  }'
```

**Response:**
```json
{
  "candidate_set": {
    "user_id": "U-PRIYA",
    "user_name": "Nurse Priya",
    "user_role": "VIEWER",
    "ceiling_level": 10,
    "entry_point": "HL-10-ORTHO-W",
    "candidate_count": 15,
    "candidates": [
      {
        "id": "NK-001",
        "title": "Post-TKR Physiotherapy Start",
        "content": "...",
        "type": "CONSTRAINT",
        "importance": 0.9,
        "zone": 1,
        "status": "ACTIVE",
        "derivability_score": 0.45,
        "compliance_tags": [],
        "distance_from_entry": 2
      },
      ...
    ],
    "funnel": {
      "total_nodes": 50,
      "after_bfs": 20,
      "after_zone2": 30,
      "after_check1": 30,
      "after_check2": 28,
      "after_check3": 22,
      "after_check4": 21,
      "after_check5": 15
    }
  },
  "pipeline_timing": {
    "total_time_ms": 95.4,
    "permission_compile_ms": 12.1,
    "entry_point_resolution_ms": 5.2,
    "bfs_traversal_ms": 45.8,
    "zone2_injection_ms": 8.3,
    "five_checks_ms": 20.1,
    "candidate_assembly_ms": 5.0
  }
}
```

---

## Testing

### Manual Testing Checklist

- [ ] **Backend starts:** `python main.py` → no errors
- [ ] **Frontend loads:** http://localhost:3000 → page renders
- [ ] **User dropdown:** All 7 users visible
- [ ] **Priya pipeline:** Clicks "Run" → 15 candidates, ~95ms
- [ ] **Vikram pipeline:** Different candidates than Priya (expected: 22 nodes)
- [ ] **Admin pipeline:** Sees 38-42 nodes (most permissive)
- [ ] **Funnel visualization:** Shows filter stages (50 → 20 → 30 → ... → 15)
- [ ] **API health:** `curl http://localhost:8000/health` → "ok"

### Test Cases

**Test 1: Same Graph, Different Users**
```bash
# Terminal 3:
curl -X POST http://localhost:8000/pipeline/run -H "Content-Type: application/json" -d '{"user_id": "U-PRIYA", "org_id": "supra"}' | jq '.candidate_set.candidate_count'
# Expected: 15

curl -X POST http://localhost:8000/pipeline/run -H "Content-Type: application/json" -d '{"user_id": "U-VIKRAM", "org_id": "supra"}' | jq '.candidate_set.candidate_count'
# Expected: 22

curl -X POST http://localhost:8000/pipeline/run -H "Content-Type: application/json" -d '{"user_id": "U-SURESH", "org_id": "supra"}' | jq '.candidate_set.candidate_count'
# Expected: 38-42
```

**Test 2: Performance**
```bash
# Should complete in <200ms for all users
curl -X POST http://localhost:8000/pipeline/run -H "Content-Type: application/json" -d '{"user_id": "U-PRIYA", "org_id": "supra"}' | jq '.pipeline_timing.total_time_ms'
# Expected: < 200
```

**Test 3: Silent Exclusion**
```bash
# Priya's response should NOT contain field like "excluded_nodes" or "denied_count"
# She simply doesn't see unauthorized nodes
curl -X POST http://localhost:8000/pipeline/run -H "Content-Type: application/json" -d '{"user_id": "U-PRIYA", "org_id": "supra"}' | jq '.candidate_set | keys'
# Should NOT include: denied, excluded, hidden_count, etc.
```

---

## Troubleshooting

### "SUPABASE_URL not found" Error

**Cause:** Missing .env file or incorrect configuration

**Fix:**
```bash
cd backend
cp .env.example .env
# Edit .env and fill in SUPABASE_URL, SUPABASE_KEY, SUPABASE_SERVICE_KEY
```

---

### "50 nodes expected but 0 loaded" Error

**Cause:** Seed data not loaded into Supabase

**Fix:**
1. Go to Supabase SQL Editor
2. Run: `SELECT COUNT(*) FROM knowledge_nodes;`
3. If returns 0:
   ```bash
   # Open supabase/seed.sql
   # Copy entire contents
   # Paste into SQL Editor and execute
   ```

---

### "User not found" Error

**Cause:** User ID doesn't exist in database

**Fix:**
```bash
# Verify user exists in Supabase
# In SQL Editor:
SELECT * FROM users WHERE id = 'U-PRIYA';
# Should return 1 row

# If not, re-run:
cp supabase/seed.sql seed-fresh.sql
# Execute in SQL Editor
```

---

### Priya and Vikram See Same Nodes

**Cause:** Pipeline not running per-user or entry point not changing

**Fix:**
1. Check frontend is sending different `user_id` values
2. Verify backend is receiving: `curl http://localhost:8000/users` → see all 7 users
3. Check `entry_point_resolution_ms` > 0 in pipeline response (should be ~5ms)
4. Backend logs should show different entry points

---

### "Connection refused" on Port 8000

**Cause:** Backend not running

**Fix:**
```bash
cd backend
python main.py
# Should see: Uvicorn running on http://0.0.0.0:8000
```

---

### "Connection refused" on Port 3000

**Cause:** Frontend not running

**Fix:**
```bash
cd frontend
npm run dev
# Should see: ready - started server on 0.0.0.0:3000
```

---

### Slow Performance (>500ms)

**Cause:** Possible Supabase latency or large knowledge base

**Fix:**
1. Check Supabase status: https://status.supabase.com
2. Verify database indexes: In Supabase SQL Editor
   ```sql
   SELECT * FROM pg_indexes WHERE tablename = 'knowledge_nodes';
   -- Should show indexes on org_id, status, hierarchy_level_id
   ```
3. Consider caching permission_map for repeated queries

---

## Demo Scenarios

### Scenario 1: Core Pipeline (5 minutes)

1. Select "Nurse Priya — VIEWER (ortho, L10)"
2. Click "Run Pipeline"
3. Observe: 15 candidates, all Ortho-related + globals
4. Expected time: ~95ms

### Scenario 2: Same Graph, Different Access (5 minutes)

1. Run Priya → 15 candidates
2. Run Vikram (HOD) → 22 candidates (includes dept-level)
3. Run Suresh (Admin) → 38-42 candidates (most permissive)
4. Observe how same 50-node graph produces different results

### Scenario 3: Funnel Visualization (3 minutes)

1. Run any user
2. Look at "Funnel" chart (filter stages)
3. Observe: 50 → 20 (BFS) → 30 (Zone 2) → ... → final
4. Each stage shows what was filtered and why

---

## Next Steps

1. ✅ System running locally
2. 📖 Read [ARCHITECTURE.md](./ARCHITECTURE.md) for deep technical details
3. 🔧 Explore [REFACTORING.md](./REFACTORING.md) to understand code improvements
4. 🚀 Deploy to production (GCP Cloud Run, AWS Lambda, etc.)
5. 📊 Integrate API into your own applications

---

## Support

For detailed architecture explanations, see [ARCHITECTURE.md](./ARCHITECTURE.md).

For code refactoring changes, see [REFACTORING.md](./REFACTORING.md).
