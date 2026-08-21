DO $$
DECLARE
    source_id_attnum SMALLINT;
    has_unique_source_id BOOLEAN;
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = 'core_records'
          AND column_name = 'source_id'
    ) THEN
        ALTER TABLE public.core_records ADD COLUMN source_id TEXT;
    END IF;

    SELECT attnum
    INTO source_id_attnum
    FROM pg_attribute
    WHERE attrelid = 'public.core_records'::regclass
      AND attname = 'source_id'
      AND NOT attisdropped;

    IF EXISTS (
        SELECT 1
        FROM public.core_records
        WHERE source_id IS NOT NULL
        GROUP BY source_id
        HAVING COUNT(*) > 1
    ) THEN
        RAISE EXCEPTION
            'F-0032 cannot create UNIQUE(source_id): duplicate non-null source_id values exist';
    END IF;

    SELECT EXISTS (
        SELECT 1
        FROM pg_index index_definition
        WHERE index_definition.indrelid = 'public.core_records'::regclass
          AND index_definition.indisunique
          AND index_definition.indpred IS NULL
          AND index_definition.indnkeyatts = 1
          AND index_definition.indkey[0] = source_id_attnum
    )
    INTO has_unique_source_id;

    IF NOT has_unique_source_id THEN
        ALTER TABLE public.core_records
            ADD CONSTRAINT core_records_source_id_key UNIQUE (source_id);
    END IF;
END;
$$;
