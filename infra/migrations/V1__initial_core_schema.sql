CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE core_records (
    id UUID PRIMARY KEY,
    schema_version TEXT NOT NULL,
    previous_version_id UUID NULL,
    system_status TEXT NOT NULL DEFAULT 'active',
    type TEXT NOT NULL,
    source TEXT NOT NULL,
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

CREATE FUNCTION block_mutation()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'ALC 2.0 Core e append-only. UPDATE/DELETE bloqueados. Insira uma nova versao.';
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_block_update
    BEFORE UPDATE ON core_records
    FOR EACH ROW EXECUTE FUNCTION block_mutation();

CREATE TRIGGER trg_block_delete
    BEFORE DELETE ON core_records
    FOR EACH ROW EXECUTE FUNCTION block_mutation();

CREATE INDEX idx_core_records_timestamp ON core_records (timestamp);
CREATE INDEX idx_core_records_source ON core_records (source);
CREATE INDEX idx_core_records_type ON core_records (type);
