CREATE TABLE IF NOT EXISTS public.core_record_fts (
    core_record_id UUID PRIMARY KEY REFERENCES public.core_records(id) ON DELETE RESTRICT,
    fts_vector tsvector NOT NULL
);

INSERT INTO public.core_record_fts (core_record_id, fts_vector)
SELECT
    id,
    setweight(to_tsvector('portuguese', coalesce(content->>'normalized_text', '')), 'A') ||
    setweight(to_tsvector('simple', coalesce(content->>'normalized_text', '')), 'B')
FROM public.core_records
WHERE length(coalesce(content->>'normalized_text', '')) > 0
ON CONFLICT (core_record_id) DO NOTHING;

CREATE INDEX IF NOT EXISTS idx_core_record_fts_gin
    ON public.core_record_fts USING GIN (fts_vector);

CREATE OR REPLACE FUNCTION public.sync_core_record_fts()
RETURNS TRIGGER AS $$
BEGIN
    IF length(coalesce(NEW.content->>'normalized_text', '')) > 0 THEN
        INSERT INTO public.core_record_fts (core_record_id, fts_vector)
        VALUES (
            NEW.id,
            setweight(to_tsvector('portuguese', coalesce(NEW.content->>'normalized_text', '')), 'A') ||
            setweight(to_tsvector('simple', coalesce(NEW.content->>'normalized_text', '')), 'B')
        )
        ON CONFLICT (core_record_id) DO UPDATE
        SET fts_vector = EXCLUDED.fts_vector;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_sync_core_record_fts ON public.core_records;
CREATE TRIGGER trg_sync_core_record_fts
    AFTER INSERT ON public.core_records
    FOR EACH ROW
    EXECUTE FUNCTION public.sync_core_record_fts();
