-- infra/init/postgres_init.sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS core_records (
    id UUID PRIMARY KEY,
    schema_version TEXT NOT NULL,
    previous_version_id UUID NULL,
    system_status TEXT NOT NULL DEFAULT 'active',
    type TEXT NOT NULL,
    source TEXT NOT NULL,
    source_id TEXT UNIQUE,
    timestamp TIMESTAMPTZ NOT NULL,
    content JSONB NOT NULL,
    entities JSONB NOT NULL DEFAULT '[]',
    events JSONB NOT NULL DEFAULT '[]',
    relations JSONB NOT NULL DEFAULT '[]',
    provenance JSONB NOT NULL,
    confidence NUMERIC(3,2) NOT NULL DEFAULT 1.0,
    version INT NOT NULL DEFAULT 1,
    embedding VECTOR(1536),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Regra de ouro: append-only. Bloquear UPDATE e DELETE via trigger.
CREATE OR REPLACE FUNCTION block_mutation()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'ALC 2.0 Core e append-only. UPDATE/DELETE bloqueados. Insira uma nova versao.';
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_block_update ON core_records;
CREATE TRIGGER trg_block_update
    BEFORE UPDATE ON core_records
    FOR EACH ROW EXECUTE FUNCTION block_mutation();

DROP TRIGGER IF EXISTS trg_block_delete ON core_records;
CREATE TRIGGER trg_block_delete
    BEFORE DELETE ON core_records
    FOR EACH ROW EXECUTE FUNCTION block_mutation();

CREATE INDEX IF NOT EXISTS idx_core_records_timestamp ON core_records (timestamp);
CREATE INDEX IF NOT EXISTS idx_core_records_source ON core_records (source);
CREATE INDEX IF NOT EXISTS idx_core_records_type ON core_records (type);
