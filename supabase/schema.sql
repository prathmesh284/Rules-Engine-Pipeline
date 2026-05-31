-- ============================================================
-- BRAHMO Rules Engine — Database Schema
-- ============================================================

-- Organizations
CREATE TABLE IF NOT EXISTS organizations (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    segment TEXT NOT NULL CHECK (segment IN ('hospital', 'law_firm', 'software')),
    config JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Hierarchy Levels (15-level DAG structure)
CREATE TABLE IF NOT EXISTS hierarchy_levels (
    id TEXT PRIMARY KEY,
    org_id TEXT NOT NULL REFERENCES organizations(id),
    level_number INTEGER NOT NULL CHECK (level_number BETWEEN 1 AND 15),
    level_name TEXT NOT NULL,
    department TEXT,
    parent_ids TEXT[] DEFAULT '{}',
    zone INTEGER NOT NULL DEFAULT 1 CHECK (zone IN (1, 2, 3)),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Knowledge Nodes
CREATE TABLE IF NOT EXISTS knowledge_nodes (
    id TEXT PRIMARY KEY,
    org_id TEXT NOT NULL REFERENCES organizations(id),
    hierarchy_level_id TEXT NOT NULL REFERENCES hierarchy_levels(id),
    type TEXT NOT NULL CHECK (type IN ('CONSTRAINT', 'DECISION', 'ANTI_PATTERN', 'FACT')),
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    importance DECIMAL(3,2) NOT NULL CHECK (importance BETWEEN 0.0 AND 1.0),
    zone INTEGER NOT NULL DEFAULT 1 CHECK (zone IN (1, 2, 3)),
    status TEXT NOT NULL DEFAULT 'ACTIVE' CHECK (status IN (
        'ACTIVE', 'REVIEW_REQUIRED', 'SUPERSEDED', 'EXPIRED', 'LEGAL_HOLD'
    )),
    derivability_score DECIMAL(3,2) NOT NULL DEFAULT 0.0 CHECK (derivability_score BETWEEN 0.0 AND 1.0),
    compliance_tags TEXT[] DEFAULT '{}',
    valid_until TIMESTAMPTZ,
    superseded_by TEXT REFERENCES knowledge_nodes(id),
    department TEXT,
    created_by TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Edges
CREATE TABLE IF NOT EXISTS edges (
    id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
    source_id TEXT NOT NULL REFERENCES knowledge_nodes(id),
    target_id TEXT NOT NULL REFERENCES knowledge_nodes(id),
    edge_type TEXT NOT NULL CHECK (edge_type IN (
        'SUPPORTS', 'CONTRADICTS', 'SUPERSEDES', 'DERIVED_FROM', 'REQUIRES'
    )),
    confidence DECIMAL(3,2) DEFAULT 1.0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Users
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    org_id TEXT NOT NULL REFERENCES organizations(id),
    name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('ADMIN', 'HOD', 'EDITOR', 'VIEWER', 'QUALITY', 'AUDITOR')),
    department TEXT NOT NULL,
    ceiling_level INTEGER NOT NULL CHECK (ceiling_level BETWEEN 1 AND 15),
    write_ceiling INTEGER,
    compliance_clearance TEXT[] DEFAULT '{}',
    status TEXT DEFAULT 'ACTIVE',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Audit Log
CREATE TABLE IF NOT EXISTS audit_log (
    id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
    node_id TEXT REFERENCES knowledge_nodes(id),
    action TEXT NOT NULL,
    old_value TEXT,
    new_value TEXT,
    actor_id TEXT REFERENCES users(id),
    org_id TEXT NOT NULL,
    timestamp TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_nodes_org ON knowledge_nodes(org_id);
CREATE INDEX IF NOT EXISTS idx_nodes_zone ON knowledge_nodes(zone);
CREATE INDEX IF NOT EXISTS idx_nodes_status ON knowledge_nodes(status);
CREATE INDEX IF NOT EXISTS idx_nodes_dept ON knowledge_nodes(department);
CREATE INDEX IF NOT EXISTS idx_nodes_hierarchy ON knowledge_nodes(hierarchy_level_id);
CREATE INDEX IF NOT EXISTS idx_nodes_compliance ON knowledge_nodes USING GIN(compliance_tags);
CREATE INDEX IF NOT EXISTS idx_edges_source ON edges(source_id);
CREATE INDEX IF NOT EXISTS idx_edges_target ON edges(target_id);
CREATE INDEX IF NOT EXISTS idx_hierarchy_org ON hierarchy_levels(org_id);
CREATE INDEX IF NOT EXISTS idx_hierarchy_level ON hierarchy_levels(level_number);
CREATE INDEX IF NOT EXISTS idx_users_org ON users(org_id);
CREATE INDEX IF NOT EXISTS idx_users_dept ON users(department);
