CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Canonicalization v1 is permanent. Future formats require new versioned
-- functions and a new migration; do not redefine these functions.
CREATE FUNCTION public.embedding_spec_canonical_field_v1(
    p_name TEXT,
    p_value TEXT
)
RETURNS TEXT
LANGUAGE sql
IMMUTABLE
STRICT
AS $$
    SELECT p_name
        || ':'
        || octet_length(convert_to(p_value, 'UTF8'))::TEXT
        || ':'
        || p_value
        || E'\n';
$$;

CREATE FUNCTION public.embedding_spec_canonical_payload_v1(
    p_spec_format_version SMALLINT,
    p_model_id TEXT,
    p_model_revision TEXT,
    p_model_artifact_manifest_sha256 TEXT,
    p_tokenizer_id TEXT,
    p_tokenizer_revision TEXT,
    p_dimension INTEGER,
    p_chunk_size_tokens INTEGER,
    p_overlap_tokens INTEGER,
    p_query_prefix TEXT,
    p_passage_prefix TEXT,
    p_normalize_embeddings BOOLEAN,
    p_max_sequence_length INTEGER,
    p_pooling_method TEXT,
    p_encoder_implementation TEXT,
    p_encoder_implementation_version TEXT,
    p_python_version TEXT,
    p_sentence_transformers_version TEXT,
    p_transformers_version TEXT,
    p_torch_version TEXT,
    p_inference_device TEXT,
    p_inference_dtype TEXT,
    p_deterministic_algorithms BOOLEAN,
    p_determinism_config TEXT,
    p_embedding_algorithm_version TEXT,
    p_chunking_algorithm_version TEXT
)
RETURNS TEXT
LANGUAGE sql
IMMUTABLE
STRICT
AS $$
    SELECT 'alc.embedding-spec/v1' || E'\n'
        || public.embedding_spec_canonical_field_v1(
            'spec_format_version', p_spec_format_version::TEXT
        )
        || public.embedding_spec_canonical_field_v1('model_id', p_model_id)
        || public.embedding_spec_canonical_field_v1(
            'model_revision', p_model_revision
        )
        || public.embedding_spec_canonical_field_v1(
            'model_artifact_manifest_sha256',
            p_model_artifact_manifest_sha256
        )
        || public.embedding_spec_canonical_field_v1(
            'tokenizer_id', p_tokenizer_id
        )
        || public.embedding_spec_canonical_field_v1(
            'tokenizer_revision', p_tokenizer_revision
        )
        || public.embedding_spec_canonical_field_v1(
            'dimension', p_dimension::TEXT
        )
        || public.embedding_spec_canonical_field_v1(
            'chunk_size_tokens', p_chunk_size_tokens::TEXT
        )
        || public.embedding_spec_canonical_field_v1(
            'overlap_tokens', p_overlap_tokens::TEXT
        )
        || public.embedding_spec_canonical_field_v1(
            'query_prefix', p_query_prefix
        )
        || public.embedding_spec_canonical_field_v1(
            'passage_prefix', p_passage_prefix
        )
        || public.embedding_spec_canonical_field_v1(
            'normalize_embeddings',
            CASE WHEN p_normalize_embeddings THEN 'true' ELSE 'false' END
        )
        || public.embedding_spec_canonical_field_v1(
            'max_sequence_length', p_max_sequence_length::TEXT
        )
        || public.embedding_spec_canonical_field_v1(
            'pooling_method', p_pooling_method
        )
        || public.embedding_spec_canonical_field_v1(
            'encoder_implementation', p_encoder_implementation
        )
        || public.embedding_spec_canonical_field_v1(
            'encoder_implementation_version',
            p_encoder_implementation_version
        )
        || public.embedding_spec_canonical_field_v1(
            'python_version', p_python_version
        )
        || public.embedding_spec_canonical_field_v1(
            'sentence_transformers_version',
            p_sentence_transformers_version
        )
        || public.embedding_spec_canonical_field_v1(
            'transformers_version', p_transformers_version
        )
        || public.embedding_spec_canonical_field_v1(
            'torch_version', p_torch_version
        )
        || public.embedding_spec_canonical_field_v1(
            'inference_device', p_inference_device
        )
        || public.embedding_spec_canonical_field_v1(
            'inference_dtype', p_inference_dtype
        )
        || public.embedding_spec_canonical_field_v1(
            'deterministic_algorithms',
            CASE WHEN p_deterministic_algorithms THEN 'true' ELSE 'false' END
        )
        || public.embedding_spec_canonical_field_v1(
            'determinism_config', p_determinism_config
        )
        || public.embedding_spec_canonical_field_v1(
            'embedding_algorithm_version',
            p_embedding_algorithm_version
        )
        || public.embedding_spec_canonical_field_v1(
            'chunking_algorithm_version',
            p_chunking_algorithm_version
        );
$$;

CREATE TABLE public.embedding_specs (
    embedding_spec_id TEXT PRIMARY KEY,
    spec_format_version SMALLINT NOT NULL DEFAULT 1,
    model_id TEXT NOT NULL,
    model_revision TEXT NOT NULL,
    model_artifact_manifest_sha256 TEXT NOT NULL,
    tokenizer_id TEXT NOT NULL,
    tokenizer_revision TEXT NOT NULL,
    dimension INTEGER NOT NULL,
    chunk_size_tokens INTEGER NOT NULL,
    overlap_tokens INTEGER NOT NULL,
    query_prefix TEXT NOT NULL,
    passage_prefix TEXT NOT NULL,
    normalize_embeddings BOOLEAN NOT NULL,
    max_sequence_length INTEGER NOT NULL,
    pooling_method TEXT NOT NULL,
    encoder_implementation TEXT NOT NULL,
    encoder_implementation_version TEXT NOT NULL,
    python_version TEXT NOT NULL,
    sentence_transformers_version TEXT NOT NULL,
    transformers_version TEXT NOT NULL,
    torch_version TEXT NOT NULL,
    inference_device TEXT NOT NULL,
    inference_dtype TEXT NOT NULL,
    deterministic_algorithms BOOLEAN NOT NULL,
    determinism_config TEXT NOT NULL,
    embedding_algorithm_version TEXT NOT NULL,
    chunking_algorithm_version TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT embedding_specs_id_sha256_format
        CHECK (embedding_spec_id ~ '^[0-9a-f]{64}$'),
    CONSTRAINT embedding_specs_format_v1_only
        CHECK (spec_format_version = 1),
    CONSTRAINT embedding_specs_model_id_present
        CHECK (btrim(model_id) <> ''),
    CONSTRAINT embedding_specs_model_revision_present
        CHECK (btrim(model_revision) <> ''),
    CONSTRAINT embedding_specs_artifact_manifest_sha256_format
        CHECK (model_artifact_manifest_sha256 ~ '^[0-9a-f]{64}$'),
    CONSTRAINT embedding_specs_tokenizer_id_present
        CHECK (btrim(tokenizer_id) <> ''),
    CONSTRAINT embedding_specs_tokenizer_revision_present
        CHECK (btrim(tokenizer_revision) <> ''),
    CONSTRAINT embedding_specs_dimension_positive
        CHECK (dimension > 0),
    CONSTRAINT embedding_specs_chunk_size_positive
        CHECK (chunk_size_tokens > 0),
    CONSTRAINT embedding_specs_overlap_valid
        CHECK (overlap_tokens >= 0 AND overlap_tokens < chunk_size_tokens),
    CONSTRAINT embedding_specs_sequence_length_valid
        CHECK (
            max_sequence_length > 0
            AND chunk_size_tokens <= max_sequence_length
        ),
    CONSTRAINT embedding_specs_pooling_present
        CHECK (btrim(pooling_method) <> ''),
    CONSTRAINT embedding_specs_encoder_present
        CHECK (btrim(encoder_implementation) <> ''),
    CONSTRAINT embedding_specs_encoder_version_present
        CHECK (btrim(encoder_implementation_version) <> ''),
    CONSTRAINT embedding_specs_python_version_present
        CHECK (btrim(python_version) <> ''),
    CONSTRAINT embedding_specs_sentence_transformers_version_present
        CHECK (btrim(sentence_transformers_version) <> ''),
    CONSTRAINT embedding_specs_transformers_version_present
        CHECK (btrim(transformers_version) <> ''),
    CONSTRAINT embedding_specs_torch_version_present
        CHECK (btrim(torch_version) <> ''),
    CONSTRAINT embedding_specs_cpu_only
        CHECK (inference_device = 'cpu'),
    CONSTRAINT embedding_specs_float32_only
        CHECK (inference_dtype = 'float32'),
    CONSTRAINT embedding_specs_deterministic_algorithms_enabled
        CHECK (deterministic_algorithms),
    CONSTRAINT embedding_specs_determinism_config_present
        CHECK (btrim(determinism_config) <> ''),
    CONSTRAINT embedding_specs_embedding_algorithm_present
        CHECK (btrim(embedding_algorithm_version) <> ''),
    CONSTRAINT embedding_specs_chunking_algorithm_present
        CHECK (btrim(chunking_algorithm_version) <> ''),
    CONSTRAINT embedding_specs_id_matches_configuration_v1
        CHECK (
            embedding_spec_id = encode(
                digest(
                    convert_to(
                        public.embedding_spec_canonical_payload_v1(
                            spec_format_version,
                            model_id,
                            model_revision,
                            model_artifact_manifest_sha256,
                            tokenizer_id,
                            tokenizer_revision,
                            dimension,
                            chunk_size_tokens,
                            overlap_tokens,
                            query_prefix,
                            passage_prefix,
                            normalize_embeddings,
                            max_sequence_length,
                            pooling_method,
                            encoder_implementation,
                            encoder_implementation_version,
                            python_version,
                            sentence_transformers_version,
                            transformers_version,
                            torch_version,
                            inference_device,
                            inference_dtype,
                            deterministic_algorithms,
                            determinism_config,
                            embedding_algorithm_version,
                            chunking_algorithm_version
                        ),
                        'UTF8'
                    ),
                    'sha256'
                ),
                'hex'
            )
        )
);

CREATE FUNCTION public.block_embedding_spec_mutation()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION
        'embedding_specs are immutable; create a new embedding_spec instead';
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_block_embedding_specs_mutation
    BEFORE UPDATE OR DELETE ON public.embedding_specs
    FOR EACH ROW EXECUTE FUNCTION public.block_embedding_spec_mutation();

CREATE TABLE public.core_record_embeddings (
    core_record_id UUID NOT NULL,
    embedding_spec_id TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    token_start INTEGER NOT NULL,
    token_end INTEGER NOT NULL,
    normalized_text_sha256 TEXT NOT NULL,
    embedding VECTOR NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT core_record_embeddings_pkey
        PRIMARY KEY (core_record_id, embedding_spec_id, chunk_index),
    CONSTRAINT core_record_embeddings_core_record_fkey
        FOREIGN KEY (core_record_id)
        REFERENCES public.core_records(id)
        ON UPDATE RESTRICT
        ON DELETE RESTRICT,
    CONSTRAINT core_record_embeddings_spec_fkey
        FOREIGN KEY (embedding_spec_id)
        REFERENCES public.embedding_specs(embedding_spec_id)
        ON UPDATE RESTRICT
        ON DELETE RESTRICT,
    CONSTRAINT core_record_embeddings_chunk_index_valid
        CHECK (chunk_index >= 0),
    CONSTRAINT core_record_embeddings_token_start_valid
        CHECK (token_start >= 0),
    CONSTRAINT core_record_embeddings_token_end_valid
        CHECK (token_end > token_start),
    CONSTRAINT core_record_embeddings_sha256_format
        CHECK (normalized_text_sha256 ~ '^[0-9a-f]{64}$'),
    CONSTRAINT core_record_embeddings_vector_nonempty
        CHECK (vector_dims(embedding) > 0)
);

CREATE INDEX idx_core_record_embeddings_spec_record
    ON public.core_record_embeddings (embedding_spec_id, core_record_id);

CREATE FUNCTION public.validate_core_record_embedding_insert()
RETURNS TRIGGER AS $$
DECLARE
    v_dimension INTEGER;
    v_chunk_size_tokens INTEGER;
    v_overlap_tokens INTEGER;
    v_normalized_text TEXT;
    v_normalized_text_type TEXT;
    v_expected_hash TEXT;
    v_stride INTEGER;
BEGIN
    PERFORM pg_advisory_xact_lock(
        hashtextextended(
            NEW.core_record_id::TEXT || ':' || NEW.embedding_spec_id,
            0
        )
    );

    SELECT
        embedding_specs.dimension,
        embedding_specs.chunk_size_tokens,
        embedding_specs.overlap_tokens,
        jsonb_typeof(core_records.content -> 'normalized_text'),
        core_records.content ->> 'normalized_text'
    INTO
        v_dimension,
        v_chunk_size_tokens,
        v_overlap_tokens,
        v_normalized_text_type,
        v_normalized_text
    FROM public.core_records
    JOIN public.embedding_specs
      ON embedding_specs.embedding_spec_id = NEW.embedding_spec_id
    WHERE core_records.id = NEW.core_record_id;

    IF NOT FOUND OR v_normalized_text_type IS DISTINCT FROM 'string' THEN
        RAISE EXCEPTION
            'embedding requires an existing CoreRecord with string normalized_text';
    END IF;

    IF v_normalized_text = '' THEN
        RAISE EXCEPTION
            'empty normalized_text must produce zero chunks';
    END IF;

    v_expected_hash := encode(
        digest(convert_to(v_normalized_text, 'UTF8'), 'sha256'),
        'hex'
    );

    IF NEW.normalized_text_sha256 <> v_expected_hash THEN
        RAISE EXCEPTION
            'normalized_text SHA-256 diverges from CoreRecord; STOP';
    END IF;

    IF vector_dims(NEW.embedding) <> v_dimension THEN
        RAISE EXCEPTION
            'embedding dimension % diverges from spec dimension %',
            vector_dims(NEW.embedding),
            v_dimension;
    END IF;

    v_stride := v_chunk_size_tokens - v_overlap_tokens;

    IF NEW.token_start <> NEW.chunk_index * v_stride
       OR NEW.token_end > NEW.token_start + v_chunk_size_tokens THEN
        RAISE EXCEPTION
            'chunk offsets diverge from the embedding_spec window policy';
    END IF;

    IF EXISTS (
        SELECT 1
        FROM public.core_record_embeddings existing
        WHERE existing.core_record_id = NEW.core_record_id
          AND existing.embedding_spec_id = NEW.embedding_spec_id
          AND existing.normalized_text_sha256 <> NEW.normalized_text_sha256
    ) THEN
        RAISE EXCEPTION
            'normalized_text SHA-256 divergence for CoreRecord and spec; STOP';
    END IF;

    IF EXISTS (
        SELECT 1
        FROM public.core_record_embeddings existing
        WHERE existing.core_record_id = NEW.core_record_id
          AND existing.embedding_spec_id = NEW.embedding_spec_id
          AND existing.chunk_index = NEW.chunk_index
          AND (
              existing.normalized_text_sha256 <> NEW.normalized_text_sha256
              OR existing.token_start <> NEW.token_start
              OR existing.token_end <> NEW.token_end
          )
    ) THEN
        RAISE EXCEPTION
            'existing chunk identity conflicts with generated metadata; STOP';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_validate_core_record_embedding_insert
    BEFORE INSERT ON public.core_record_embeddings
    FOR EACH ROW
    EXECUTE FUNCTION public.validate_core_record_embedding_insert();

CREATE FUNCTION public.block_core_record_embedding_update()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION
        'core_record_embeddings are immutable; delete and regenerate explicitly';
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_block_core_record_embeddings_update
    BEFORE UPDATE ON public.core_record_embeddings
    FOR EACH ROW
    EXECUTE FUNCTION public.block_core_record_embedding_update();
