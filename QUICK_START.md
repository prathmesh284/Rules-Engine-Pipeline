# Quick Start Guide

## 5-Minute Setup

This guide gets the BRAHMO Rules Engine running locally in under 5 minutes.

### Prerequisites Check

```bash
# Verify Python 3.11+
python --version

# Verify Node.js 18+
node --version

# Verify Git
git --version
```

### Step 1: Clone & Navigate
```bash
cd f:/JobTasks/Astroum\ AI\ -\ Rules\ Engine\ Pipeline
```

### Step 2: Supabase Setup (2 minutes)

1. Go to **https://supabase.com** → Sign up
2. Create new project: "brahmo-rules-engine"
3. Wait ~2 minutes for provisioning
4. Go to **SQL Editor** → Click **New query**
5. Copy & paste contents of `supabase/schema.sql` → Execute
6. Copy & paste contents of `supabase/seed.sql` → Execute
7. Verify: `SELECT COUNT(*) FROM knowledge_nodes;` → Should show **50**

### Step 3: Backend Setup (2 minutes)

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env  # Windows: copy
# For Mac/Linux:
cp .env.example .env

# Edit .env with your Supabase credentials
# Get URL and Key from Supabase → Settings → API
# SUPABASE_URL=https://your-project.supabase.co
# SUPABASE_KEY=your_anon_key_here
```

### Step 4: Run Backend

```bash
python main.py
# Output: "✓ Organization loaded: Supra Multi-Specialty Hospital"
#         "✓ 7 users loaded"
#         "✓ 50 knowledge nodes loaded"
# Running on http://localhost:8000
```

### Step 5: Frontend Setup & Run (1 minute)

Open a NEW terminal:

```bash
cd frontend
npm install
npm run dev
# Open http://localhost:3000
```

### Done! 🎉

You should now see:
- Frontend at **http://localhost:3000** with user dropdown
- Backend API at **http://localhost:8000/docs** (Swagger UI)
- Database with 50 nodes loaded

---

## Running Demos

### Demo 1: Full Pipeline (Nurse Priya)

1. Go to http://localhost:3000
2. Select **"Nurse Priya — VIEWER (ortho, L10)"** from dropdown
3. Click **"Run Pipeline"**
4. Expected result: **15 candidate nodes**
   - All Orthopaedics + Global safety constraints
   - Zero Cardiology, Paeds, or Admin nodes
   - Timing: ~95ms

### Demo 2: Same Graph, Different User (Dr. Vikram)

1. Select **"Dr. Vikram (HOD) — HOD (ortho, L4)"** from dropdown
2. Click **"Run Pipeline"**
3. Expected result: **22 candidate nodes** (7 more than Priya)
   - Includes Ortho HOD-level decisions (budget, vendor negotiation)
   - Still zero cross-department nodes
   - Timing: ~110ms

### Demo 3: Admin Sees Everything

1. Select **"Admin Suresh — ADMIN (admin, L1)"** from dropdown
2. Click **"Run Pipeline"**
3. Expected result: **38 candidate nodes**
   - Includes hospital-wide MNPI, confidential data
   - All departments visible
   - Timing: ~125ms

### Demo 4: Filter Funnel Visualization

After running any pipeline, observe the **Filter Funnel** section:
```
Total Nodes:     50
├─ After BFS:     ~20  (reachable from entry point)
├─ After Zone 2:  ~30  (+ 10 globals)
├─ Check 1:       ~30  (isolation: all pass in single org)
├─ Check 2:       ~28  (compliance: -2 MNPI nodes if no clearance)
├─ Check 3:       ~22  (permission: -6 above ceiling)
├─ Check 4:       ~21  (temporal: -1 expired/superseded)
└─ Check 5:       ~15  (derivability: -6 high-derivability)
```

---

## API Direct Testing

### List Users
```bash
curl http://localhost:8000/users?org_id=supra
```

### Run Pipeline (Priya)
```bash
curl -X POST http://localhost:8000/pipeline/run \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "U-PRIYA",
    "org_id": "supra"
  }' | jq .
```

### Compare Multiple Users
```bash
curl "http://localhost:8000/pipeline/compare?user_ids=U-PRIYA,U-VIKRAM,U-SURESH&org_id=supra" | jq .
```

---

## Troubleshooting

### Error: "SUPABASE_URL not found"
- ✓ Check `.env` file exists (not `.env.example`)
- ✓ Check `.env` has `SUPABASE_URL=` and `SUPABASE_KEY=`
- ✓ Restart backend: `python main.py`

### Error: "Connection refused" or "50 nodes expected, got 0"
- ✓ Run `supabase/schema.sql` in Supabase SQL Editor
- ✓ Run `supabase/seed.sql` in Supabase SQL Editor
- ✓ Verify: `SELECT COUNT(*) FROM knowledge_nodes;`

### Frontend shows "Failed to load users"
- ✓ Check backend is running: `python main.py` (terminal 1)
- ✓ Check `API_URL = 'http://localhost:8000'` in `frontend/src/app/page.tsx`
- ✓ Check browser console (F12) for CORS errors

### Priya sees same 15 nodes every time
- ✓ This is correct! She sees the same set because the graph is static
- ✓ Try selecting Vikram (should see 22) or Suresh (should see 38)

---

## Project Structure

```
brahmo-rules-engine/
├── backend/                    ← FastAPI application
│   ├── main.py               ← Start here: python main.py
│   ├── db.py                 ← Supabase connection
│   ├── pipeline/             ← Core pipeline modules
│   │   ├── permission_compiler.py
│   │   ├── entry_point_resolver.py
│   │   ├── bfs_traversal.py
│   │   ├── zone2_injector.py
│   │   ├── five_check_filter.py
│   │   └── candidate_assembler.py
│   ├── models/               ← Data models (User, Node)
│   ├── requirements.txt
│   └── .env.example          ← Copy to .env
│
├── frontend/                   ← React/Next.js application
│   ├── src/app/page.tsx      ← Main UI
│   ├── src/components/       ← Reusable components
│   │   ├── UserSelector.tsx
│   │   ├── FilterFunnel.tsx  ← Visualization
│   │   └── CandidateTable.tsx
│   └── package.json
│
├── supabase/
│   ├── schema.sql            ← Database structure
│   └── seed.sql              ← 50 sample nodes
│
├── docs/
│   └── architecture.md        ← Detailed design decisions
│
├── data_sources.md            ← Data provenance
├── README.md                  ← Full documentation
└── .gitignore
```

---

## Next Steps

1. **Understand the architecture:** Read `docs/architecture.md`
2. **Learn the data:** Read `data_sources.md`
3. **Modify the pipeline:** Edit `backend/pipeline/` files
4. **Try the surprise test:** Add a new user to Supabase, re-run without code changes

---

## Support & Questions

Refer to:
- **How it works?** → `docs/architecture.md`
- **What's the data?** → `data_sources.md`
- **API Documentation?** → http://localhost:8000/docs (when running)
- **Full setup guide?** → `README.md`

---

**BRAHMO Rules Engine v1.0 — Zero-LLM Knowledge Infrastructure**
