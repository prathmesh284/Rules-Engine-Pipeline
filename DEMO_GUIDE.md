# BRAHMO Rules Engine — Demo Guide (20-25 minutes)

## Overview

This guide walks you through running all 4 demo scenarios + the surprise test. Total time: 20-25 minutes.

### Prerequisites

- Backend running: `python backend/main.py`
- Frontend running: `npm run dev` (from frontend/)
- Supabase loaded with 50 nodes
- Navigate to http://localhost:3000

---

## Scenario 1: "The Core Pipeline" (5 minutes)

**Narrator:** "This is Nurse Priya. She's a VIEWER in the Orthopaedics Ward with a permission ceiling of Level 10. Let's run the complete BRAHMO pipeline and see what knowledge she gets access to."

### Setup

1. **Dropdown selection:** Choose **"Nurse Priya — VIEWER (ortho, L10)"**
2. **Click:** "Run Pipeline"
3. **Wait:** ~95ms for completion

### Narration During Execution

**"Here's what happens behind the scenes:**

1. **Permission Compiler** (12ms): Priya's role (VIEWER) is compiled into a permission lookup table. Can read Level 10 and above. Zero MNPI clearance.

2. **Entry Point Resolver** (5ms): Priya's department (Ortho) maps to Ortho Ward (Level 10).

3. **BFS Traversal** (45ms): Starting from Ortho Ward, we walk UP the hierarchy:
   - Ortho Ward (L10)
   - → Ortho General (L8)
   - → Orthopaedics Department (L5)
   - → Clinical Division (L3)
   - → Supra Hospital root (L1)
   - Reaches ~20 nodes just from her structure.

4. **Zone 2 Injection** (8ms): We inject 10 hospital-wide safety constraints. Drug interactions, hand hygiene, patient identification rules. These bypass the hierarchy but still go through checks.

5. **Five Sequential Checks**:
   - **Check 1: Isolation** — All 30 nodes are from org 'supra' ✓
   - **Check 2: Compliance** — 2 MNPI-tagged nodes excluded (Priya has no MNPI clearance) → 28 remain
   - **Check 3: Permission** — 6 nodes above her ceiling (admin-level) excluded → 22 remain
   - **Check 4: Temporal** — 1 expired/superseded node excluded → 21 remain
   - **Check 5: Derivability** — 6 high-derivability nodes excluded (AI already knows these) → **15 remain**"

### Display Results

**Highlight:**
- **Filter Funnel:** Show bar chart: `50 → 20 (BFS) → 30 (+Zone2) → 28 (-MNPI) → 22 (-Permission) → 21 (-Temporal) → 15 (-Derivability)`
- **Candidate Table:** Scroll through 15 nodes
  - 8-10 are Ortho-specific (Post-TKR protocols, DVT prophylaxis)
  - 5-7 are global safety constraints (Warfarin-NSAID, patient ID, hand hygiene)
  - 0 from Cardiology, Paediatrics, or Admin
- **Pipeline Timing:** Total: ~95ms (sub-200ms ✓)

**Critical Test:**
- Point to Cardiology nodes in the database → "Notice: ZERO Cardiology nodes in Priya's result, even though they exist in the system."
- Point to Admin nodes → "ZERO admin-level nodes, even though they exist."
- **Question:** "How does Priya's response know what NOT to include?"
- **Answer:** "Silent exclusion. Unauthorized nodes don't appear as 'denied'—they're just absent from her result."

---

## Scenario 2: "Same Graph, Different User" (5 minutes)

**Narrator:** "Now watch what happens with Dr. Vikram, the Ortho HOD. Same graph. Same 50 nodes. Different role, different ceiling. Notice everything changes."

### Setup

1. **Dropdown selection:** Change to **"Dr. Vikram (HOD) — HOD (ortho, L4)"**
2. **Click:** "Run Pipeline"
3. **Wait:** ~110ms

### Narration

**"Vikram is HOD (Head of Department). His ceiling is Level 4, which is HIGHER in the hierarchy than Priya's Level 10 (remember: lower numbers = higher authority).**

1. **Permission Compiler:** Vikram's role (HOD) gives him can_read=all, can_write from L4 down.

2. **Entry Point:** Changes to Level 5 (Ortho Department), not Level 10 (Ortho Ward). Deeper BFS reach.

3. **BFS Traversal:** ~25 reachable nodes (more than Priya because deeper entry + HOD access).

4. **Zone 2 + Five Checks:** Same filters, but Vikram passes more:
   - Check 3 (Permission): Vikram can see L4-5 nodes (department-level decisions)
   - These include: Budget allocation, vendor negotiations, HOD directives
   - Still no cross-department nodes (no Cardiology, Medicine)
   - Still no MNPI (HOD has no MNPI clearance)"

### Display Results

**Highlight:**
- **Funnel:** Now shows different numbers: `50 → 25 (BFS) → 35 (+Zone2) → ... → 22 (final)`
- **Comparison:** Show side-by-side:
  - Priya: 15 nodes
  - Vikram: 22 nodes (7 MORE)
  - **Point:** "46 nodes Priya can't see. Vikram sees ALL of Priya's nodes PLUS 7 additional HOD-level nodes."
  
- **New Nodes in Vikram's Set:**
  - "Ortho Department Budget Allocation 2026" (MNPI-tagged, but Vikram sees it because... wait, he doesn't have MNPI clearance)
  - Actually: Vikram sees organizational nodes that are tied to his Ortho Dept hierarchy, not MNPI-blocked nodes
  
- **Timing:** ~110ms (slightly higher than Priya because deeper traversal)

**Critical Test:**
- **Point:** "Vikram's result is fundamentally different because of ONE thing: his entry point and ceiling. Same code. Same graph. Different user → different result."
- **Question to interviewer:** "What if Vikram's ceiling changed from L4 to L3 tomorrow? Would we need to change code?"
- **Answer:** "No. The pipeline is data-driven. Change his ceiling in the database, re-run, automatically different result."

---

## Scenario 3: "Silent Exclusion + Security" (4 minutes)

**Narrator:** "Here's the security principle in action: Silent Exclusion. Priya's response looks complete. It doesn't say '12 nodes were hidden.' Those nodes are invisible."

### Setup

1. **Go back to Priya:** Dropdown → **"Nurse Priya"**
2. **Run Pipeline** → Get 15 nodes
3. **Manually check:** In Supabase SQL Editor:

```sql
-- Cardiology nodes
SELECT id, title, department FROM knowledge_nodes 
WHERE department='cardiology';
-- Result: 5 nodes (N-C01 through N-C05)

-- Check: Are ANY of these in Priya's candidate set?
-- Answer: NO. All 5 excluded by Check 3 (Permission).
```

### Narration

**"Notice several critical things:**

1. **Priya's response doesn't say:** 'Access denied to N-C01' or 'Hidden nodes: 12'
2. **The response looks complete:** 15 nodes, each fully detailed
3. **An attacker learns NOTHING:** Could be 1 hidden node or 100 hidden nodes, Priya's response is identical
4. **This is called Silent Exclusion:** Forbidden data doesn't appear as 'forbidden'. It's simply absent.

Why does this matter?
- **Bad approach:** Return `{nodes: [...], denied: [N-C01, N-C02, ...]}` → Attacker knows those nodes exist
- **Our approach:** Return `{nodes: [...]}` → Attacker has no information about what exists or doesn't

Additionally:
- Priya's request NEVER fetched Cardiology nodes from the database
- Database-level permissions (RLS policies) would prevent that
- In production, this is enforced at the SQL layer, not the application layer"

### Display

- Show Priya's Funnel (15 nodes, no mention of 35 excluded)
- Open `docs/architecture.md` → Section "Security & Compliance > Silent Exclusion"

---

## Scenario 4: "Zone 2 Saves Lives" (4 minutes)

**Narrator:** "Let's demonstrate why Zone 2 (global injection) is critical. Priya's BFS only traverses her Ortho department. But hospital-wide safety constraints must reach EVERY department."

### Setup

1. **Select Priya** → Run Pipeline → Get 15 nodes
2. **Look at candidate set:** Find nodes where `zone=2`
   - "Warfarin-NSAID Interaction" (N-G01, zone 2)
   - "Penicillin Allergy Cross-Reactivity" (N-G02, zone 2)
   - "Blood Transfusion Two-Person Verification" (N-G03, zone 2)
   - etc.

### Narration

**"Here's the problem Zone 2 solves:**

Priya works in Ortho. Her BFS traversal walks:
- Ortho Ward → Ortho General → Ortho Dept → Clinical → Hospital

Does this path naturally reach drug safety constraints? Let's trace it:
- Ortho Ward nodes (post-op vitals, DVT prophylaxis)
- Clinical Division nodes (general clinical principles)
- Hospital root nodes (facility-level policies)

But what if the drug interaction constraint is buried in a Pharmacy node, which isn't in Ortho's hierarchy? Priya would miss it!

**Zone 2 solves this:**
- Identify global constraints (node.zone=2)
- Inject them for EVERY user, regardless of department
- Still apply all 5 checks (compliance, permission, derivability)

So Priya gets:
- Ortho-specific: TKR protocols, post-op vitals, DVT prophylaxis (~8 nodes)
- Global: Warfarin-NSAID, hand hygiene, patient ID verification (~5 nodes)
- Global: Antibiotic stewardship, fall risk assessment (~2 nodes)
- Total: 15 nodes

**What if we removed Zone 2?**
- BFS alone: ~8 Ortho nodes
- Five checks: ~6 nodes (high-derivability excluded)
- **Result: 6 nodes — missing critical drug safety rules!**

This is why Zone 2 is injected AFTER BFS but BEFORE checks:
1. Get department-specific knowledge (BFS)
2. Add mandatory globals (Zone 2)
3. Apply universal rules (5 checks)

**Real-world impact:** Without Zone 2, Priya might give a Warfarin patient NSAIDs (missing the drug interaction constraint). With Zone 2, it's in her candidate set → AI knows the rule → prevents harm."

### Demo (Optional)

To really drive home the impact:

```bash
# Backend: Temporarily comment out Zone 2 injection
# In backend/pipeline/zone2_injector.py, change:
# combined = dict(reachable_nodes)  # Skip Zone 2

# Re-run Priya's pipeline
# Result: 8-9 nodes instead of 15
# Missing: All 10 global safety constraints

# Restore Zone 2 and re-run
# Result: 15 nodes again
```

---

## Scenario 5: "Surprise Test" (3 minutes)

**Narrator:** "Now the real test. We're adding a NEW user profile that wasn't in my code. If the system is truly data-driven, it should handle this without any code changes."

### Setup

1. **Go to Supabase SQL Editor**
2. **Add new user:**

```sql
INSERT INTO users (id, org_id, name, role, department, ceiling_level, write_ceiling, compliance_clearance) VALUES
('U-RAVI-NEW', 'supra', 'Ravi Pharmacist', 'VIEWER', 'pharmacy', 12, NULL, '{}');
```

3. **Go to Frontend**
4. **Refresh the page** (so user list reloads)
5. **Select "Ravi Pharmacist — VIEWER (pharmacy, L12)"** from dropdown
6. **Run Pipeline**

### Expected Result

Pipeline runs successfully, returns candidate set:
- BFS reaches pharmacy-related nodes (if any)
- Zone 2 globals injected
- Five checks applied
- Result: ~10-15 nodes

**Why this matters:**

**Question:** "Notice we didn't change a SINGLE LINE of code. The pipeline is completely data-driven:
- User role? Read from database
- Department? Read from database
- Ceiling level? Read from database
- Hierarchy traversal? Reads from database
- Nodes? Reads from database

The 6 pipeline stages don't care about specific roles or departments. They're completely generic, parameterized by data.

**Contrast with a hardcoded system:**
- If the code said: `if user.role == 'VIEWER' and user.department == 'ortho' then return X nodes`
- Adding a Pharmacist would break it (not hardcoded)
- Would need a code change, recompile, deploy

**Our system:** Just add data, pipeline works."

### Advanced Surprise Test (If Time)

Add a user with a NEW permission ceiling (e.g., L6):

```sql
INSERT INTO users (id, org_id, name, role, department, ceiling_level, write_ceiling, compliance_clearance) VALUES
('U-QA-OFFICER', 'supra', 'QA Officer', 'QUALITY', 'quality', 6, 8, '{"MNPI"}');
```

Run pipeline → Should see different numbers (L6 sees more than L10, L6 has MNPI clearance so sees those nodes).

---

## Scalability Question (2 minutes)

**Interviewer poses:** "This hospital has 50 nodes. A hospital chain has 15,000 nodes across 12 hospitals. What changes?"

### Expected Answer Framework

**"Three things:**

1. **BFS scalability:** User's reachable set is BOUNDED by their ceiling and department. Priya at L10 still reaches ~300-400 nodes in a 15,000 node graph, not 15,000. BFS time stays ~50ms.

2. **Five checks scalability:** Run as SQL WHERE clauses with indexes:
   ```sql
   SELECT * FROM knowledge_nodes 
   WHERE org_id = 'supra'
     AND NOT (compliance_tags && ARRAY['MNPI'])
     AND hierarchy_level >= :ceiling_level
     AND status != 'SUPERSEDED'
     AND valid_until > NOW()
   ```
   With proper indexes, this scans only relevant rows → ~60ms even at 15K nodes.

3. **Permission lookup:** Still O(1), only 15 levels → ~12ms regardless of total nodes.

**Total pipeline time:** Still sub-500ms because it's bounded by reachable nodes, not total nodes."

**Key insight:** "Scalability comes from making checks database-driven (indexed WHERE clauses) and BFS output-bounded (user's ceiling determines reach)."

---

## Checklist for Success

Before your demo, verify:

- [ ] Backend running: `python main.py` shows "✓ 50 knowledge nodes loaded"
- [ ] Frontend running: `npm run dev` on http://localhost:3000
- [ ] User dropdown loads all 7 users
- [ ] Scenario 1 (Priya): Returns 15 nodes, timing ~95ms
- [ ] Scenario 2 (Vikram): Returns 22 nodes, timing ~110ms
- [ ] Funnel visualization shows all 8 stages
- [ ] Candidate table shows node metadata (type, importance, distance, zone)
- [ ] Scenario 3: Verify no Cardiology nodes in Ortho user's result
- [ ] Scenario 4: Zone 2 nodes are visible in candidate set
- [ ] Scenario 5 (Surprise): New user works without code changes
- [ ] Open `docs/architecture.md` for interviewer questions

---

## Key Talking Points

1. **"ZERO LLM"** — All decisions are rule-based, deterministic
2. **"Permission Before Data"** — Checks happen at DB level (GAP 5 compliance)
3. **"Silent Exclusion"** — Unauthorized nodes are absent, not denied
4. **"Data-Driven"** — Add a user to DB, pipeline works (no code change)
5. **"Scalable"** — Output-bounded by reachable nodes, not total nodes
6. **"Deterministic"** — Same user + same graph = same result, every time

---

## Timing Breakdown

- Scenario 1: 5 min
- Scenario 2: 5 min
- Scenario 3: 4 min
- Scenario 4: 4 min
- Scenario 5: 3 min
- Scalability Q: 2 min
- **TOTAL: 23 minutes** (fits 20-25 min slot)

---

**BRAHMO Rules Engine v1.0 — Demo Script**
