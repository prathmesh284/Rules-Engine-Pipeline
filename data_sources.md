# Data Sources

## Seed Clinical Data Origin

This document describes the source and provenance of the 50 seed knowledge nodes used in the BRAHMO Rules Engine demonstration.

### Data Organization

The seed data is organized into 6 clinical domains across a 180-bed multi-specialty hospital:

| Domain | Nodes | Source |
|--------|-------|--------|
| Orthopaedics | 15 | Hospital protocols + Clinical decision support + Patient-specific constraints |
| General Medicine | 8 | Evidence-based protocols (Sepsis bundle, diabetes management) |
| Cardiology | 5 | Specialized unit protocols (troponin, dual antiplatelet therapy) |
| Paediatrics | 3 | Specialized pediatric protocols |
| Hospital Administration | 4 | Organizational policies + Legal holds |
| Global (Zone 2) | 10 | Hospital-wide safety constraints + Emergency procedures |

**Total: 50 nodes** (Production: 842 across 6 departments)

---

## Data Categories

### 1. Clinical Decision Support (10 nodes)

**Origin:** Evidence-based clinical guidelines adapted for institution-specific use

Examples:
- "Post-TKR Physiotherapy Start" (Ortho) — Based on standard post-operative protocols
- "Paracetamol First-Line Post-TKR" (Ortho) — Institution's pain management SOP
- "Sepsis Protocol v3 2026" (Medicine) — Supra's adaptation of Surviving Sepsis Guidelines
- "Diabetic Fasting Protocol" (Medicine) — Institution's endocrinology best practice

**Sources:**
- Internal: Hospital's clinical governance documents
- External: WHO guidelines, professional society recommendations (ACOG, ACC, etc.)

### 2. Constraints & Safety Rules (15 nodes)

**Origin:** Hospital safety protocols, regulatory requirements, documented incidents

Examples:
- "Warfarin-NSAID Interaction" (Global) — Documented high-risk medication interaction
- "Blood Transfusion Two-Person Verification" (Global) — Joint Commission patient safety standard
- "Never Discharge TKR Under 48 Hours" (Ortho) — From incident 2023 (DVT post-discharge)
- "Patient Identification Two-Identifier Rule" (Global) — Accreditation requirement

**Sources:**
- Internal: Root cause analysis from past incidents, quality improvement initiatives
- External: Patient safety standards (NABH, Joint Commission)

### 3. Anti-Patterns (5 nodes)

**Origin:** Common errors documented in peer reviews, incident reports, morbidity/mortality conferences

Examples:
- "Insulin Sliding Scale Alone" (Medicine) — Retrospective review of readmissions
- "Discharge Without ECHO After First MI" (Cardiology) — Cardiology M&M conference case
- "Weight-Bearing Before X-Ray Confirmation" (Ortho) — Ortho surgical complication

**Sources:**
- Internal: Hospital incident reporting system, clinical audits
- Learning from: Published case reports, institutional memory

### 4. Organizational Facts & Infrastructure (8 nodes)

**Origin:** Hospital operational data, public records, departmental records

Examples:
- "Ortho Ward Bed Capacity" (Ortho) — Current Census Management System
- "Medicine Department Specialty Clinics" (Medicine) — OPD scheduling data
- "Supra Hospital Emergency Codes" (Global) — Hospital emergency procedures manual
- "Supra Formulary Preferred Brands" (Global) — Pharmacy department formulary

**Sources:**
- Internal: Hospital management systems (census, pharmacy, administrative databases)

### 5. Compliance & Legal (4 nodes)

**Origin:** Regulatory documentation, legal department

Examples:
- "Hospital Accreditation Status" (Admin) — NABH accreditation registry
- "Legal Case: Rajan Medico-Legal Hold" (Admin) — Court-ordered retention

**Sources:**
- Internal: Legal department, compliance officer
- External: Regulatory bodies (NABH, state health department)

### 6. High-Derivability Nodes (5 nodes)

**Origin:** General medical knowledge (not organization-specific)

Examples:
- "What is a Total Knee Replacement" (Ortho) — General medical knowledge
- "Normal Vital Sign Ranges Adult" (Global) — Universal clinical knowledge
- "What is Type 2 Diabetes Mellitus" (Medicine) — General medical education

**Purpose:** Demonstrate derivability filtering (excluded by Check 5 because AI already knows this)

**Sources:**
- Public: Medical textbooks, Wikipedia, UpToDate

---

## Data Compliance & Ethics

### PHI Anonymization

The 3 patient-specific nodes (Rajan, Padma, Aadhya) use:
- **First name only** (not full patient ID)
- **Age/gender anonymized** (e.g., "68M", "62F")
- **No real hospital record numbers**
- **Real clinical scenarios** based on common presentations

### Regulatory Compliance

All data aligns with:
- **HIPAA/India POPIA:** No individually identifiable PHI in public repo
- **NABH Standards:** Patient safety, medication safety, infection control
- **Clinical Evidence:** Recommendations based on accepted guidelines

### Disclaimer

This seed data is for demonstration purposes only. In production, all knowledge nodes must be:
1. **Clinically validated** by qualified physicians
2. **Audited** for compliance and accuracy
3. **Version-controlled** with change tracking
4. **Authorized** by hospital medical staff and administration

---

## Production Data Model

For a production system with 842 nodes across 6 departments, data would come from:

### Sources

| Source | Volume | Update Frequency |
|--------|--------|-----------------|
| Clinical Governance (protocols, SOPs) | ~300 nodes | Quarterly review |
| Safety Incident Database | ~150 nodes | Real-time (post-incident) |
| Regulatory Requirements (NABH, JCI) | ~100 nodes | Annual or as notified |
| Medication Safety Database | ~80 nodes | Continuous |
| Patient-Level Constraints | ~100 nodes | Per admission |
| Administrative Policies | ~32 nodes | As changed |

### Data Pipeline (Production)

```
Clinical Governance System
├─ Protocol updates → Parse + validate → Knowledge Node
Incident Reporting System
├─ New incident → RCA → Extract constraint → Knowledge Node
Medication Safety Database
├─ Drug interactions → Auto-extracted → Knowledge Node
```

---

## Data Quality Assurance

### Validation

Each node undergoes:
1. **Medical accuracy review** (qualified clinician)
2. **Compliance check** (legal/compliance officer)
3. **Formatting validation** (schema compliance)
4. **Uniqueness check** (no duplicates)

### Versioning

Each node tracks:
- `created_at`: When first added
- `created_by`: Which clinician/admin
- `valid_until`: Expiry date (if applicable)
- `superseded_by`: Replacement node (if updated)

---

## Accessing the Data

### For Demo

See [supabase/seed.sql](../supabase/seed.sql) for complete 50-node dataset.

### Loading Into Your Environment

```bash
# 1. Create Supabase project
# 2. Run schema: supabase/schema.sql
# 3. Run seed: supabase/seed.sql

# Verify:
psql -h <host> -U postgres -c "SELECT COUNT(*) FROM knowledge_nodes WHERE org_id='supra';"
# Expected: 50
```

---

## References & Standards

### Clinical Guidelines Referenced
- WHO Sepsis Guidelines (sepsis protocol)
- ACOG/ACC Cardiac Care Guidelines (troponin, antiplatelet duration)
- NABH Patient Safety Standards (two-identifier rule, hand hygiene)
- Joint Commission Medication Safety (verbal orders, transfusion verification)

### Systems & Standards
- Morse Fall Scale (fall risk assessment)
- SBAR Handover Format (communication protocol)
- RLS - Row-Level Security (database-level access control)

---

*Last Updated: May 2026*
*BRAHMO Rules Engine v1.0 — Data Sources Documentation*
