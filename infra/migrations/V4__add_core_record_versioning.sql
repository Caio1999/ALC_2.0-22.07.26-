ALTER TABLE public.core_records
    ADD COLUMN source_item_id TEXT,
    ADD COLUMN source_occurrence_key TEXT,
    ADD COLUMN source_state_sha256 TEXT,
    ADD COLUMN record_state_sha256 TEXT,
    ADD COLUMN version_reason TEXT;

ALTER TABLE public.core_records
    ADD CONSTRAINT core_records_v4_shape_check
    CHECK (
        (
            source_item_id IS NULL
            AND source_occurrence_key IS NULL
            AND source_state_sha256 IS NULL
            AND record_state_sha256 IS NULL
            AND version_reason IS NULL
        )
        OR (
            source_id IS NOT NULL
            AND source_id ~ '^alc:v1:[0-9a-f]{64}$'
            AND source_state_sha256 IS NOT NULL
            AND source_state_sha256 ~ '^[0-9a-f]{64}$'
            AND record_state_sha256 IS NOT NULL
            AND record_state_sha256 ~ '^[0-9a-f]{64}$'
            AND (
                (
                    source_item_id IS NULL
                    AND source_occurrence_key IS NOT NULL
                    AND source_occurrence_key ~ '^[0-9a-f]{64}$'
                    AND version = 1
                    AND previous_version_id IS NULL
                    AND version_reason IS NULL
                )
                OR (
                    source_item_id IS NOT NULL
                    AND btrim(source_item_id) <> ''
                    AND (source_occurrence_key IS NULL OR (source_occurrence_key IS NOT NULL AND source_occurrence_key ~ '^[0-9a-f]{64}$'))
                    AND (
                        (
                            version = 1
                            AND previous_version_id IS NULL
                            AND version_reason IS NULL
                        )
                        OR (
                            version >= 2
                            AND previous_version_id IS NOT NULL
                            AND version_reason IS NOT NULL
                            AND version_reason IN ('SOURCE_CHANGE', 'PARSER_UPGRADE')
                        )
                    )
                )
            )
        )
    );

ALTER TABLE public.core_records
    ADD CONSTRAINT core_records_version_reason_check
    CHECK (version_reason IS NULL OR version_reason IN ('SOURCE_CHANGE', 'PARSER_UPGRADE'));

CREATE UNIQUE INDEX core_records_source_item_version_key
    ON public.core_records (source, source_item_id, version)
    WHERE source_item_id IS NOT NULL;

ALTER TABLE public.core_records
    ADD CONSTRAINT core_records_previous_version_id_key UNIQUE (previous_version_id);
