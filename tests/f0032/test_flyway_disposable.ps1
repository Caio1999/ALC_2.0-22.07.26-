[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$composeFile = 'tests/f0032/docker-compose.yml'
$projectPrefix = 'alc_f0032_validation'

function Invoke-Compose {
    param([string]$Project, [string[]]$CommandArguments)

    & docker compose --project-name $Project -f $composeFile @CommandArguments
    if ($LASTEXITCODE -ne 0) {
        throw "docker compose falhou: $($CommandArguments -join ' ')"
    }
}

function Invoke-Psql {
    param([string]$Project, [string]$Sql)

    $result = $Sql | & docker compose --project-name $Project -f $composeFile exec -T postgres sh -lc 'psql -v ON_ERROR_STOP=1 -X -qAt -U "$POSTGRES_USER" -d "$POSTGRES_DB"' 2>&1
    if ($LASTEXITCODE -ne 0) { throw "psql falhou: $result" }
    return @($result | Where-Object { $_ -ne '' })
}

function Assert-Equal {
    param([object]$Actual, [object]$Expected, [string]$Message)
    if ($Actual -ne $Expected) { throw "$Message. Esperado: $Expected. Obtido: $Actual" }
}

function Assert-PsqlRejected {
    param(
        [string]$Project,
        [string]$Sql,
        [string]$Message,
        [string]$ExpectedConstraint
    )

    try {
        Invoke-Psql -Project $Project -Sql $Sql | Out-Null
    }
    catch {
        if ($ExpectedConstraint -and -not $_.Exception.Message.Contains($ExpectedConstraint)) {
            throw "${Message}: rejeicao sem a constraint esperada $ExpectedConstraint. Erro: $($_.Exception.Message)"
        }
        return
    }

    throw "${Message}: comando foi aceito"
}

function Initialize-LegacyV1 {
    param([string]$Project)
    Invoke-Psql -Project $Project -Sql '\i /migrations/V1__initial_core_schema.sql' | Out-Null
}

function Invoke-F0032 {
    param([string]$Project, [string]$Action)

    & pwsh -NoProfile -File 'scripts/postgres_migrations.ps1' `
        -Action $Action -EnvFile '' -ComposeFile $composeFile -ProjectName $Project
    if ($LASTEXITCODE -ne 0) {
        throw "Fluxo F-0032 falhou: $Action"
    }
}

function Assert-AdoptRejected {
    param([string]$Project, [string]$Message)

    & pwsh -NoProfile -File 'scripts/postgres_migrations.ps1' `
        -Action 'adopt' -EnvFile '' -ComposeFile $composeFile -ProjectName $Project 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) { throw "${Message}: adopt aceitou banco legado incompativel" }

    $history = Invoke-Psql -Project $Project -Sql "SELECT to_regclass('public.flyway_schema_history') IS NULL;"
    Assert-Equal -Actual $history[0] -Expected 't' -Message "${Message}: preflight criou flyway_schema_history"
}

function Invoke-Case {
    param([string]$Name, [scriptblock]$Body)

    $project = "$projectPrefix`_$Name"
    try {
        Invoke-Compose -Project $project -CommandArguments @('up', '-d', '--wait', '--wait-timeout', '75', 'postgres')
        & $Body $project
        if ($LASTEXITCODE -ne 0) { throw "O caso $Name falhou" }
        Write-Output "PASS: $Name"
    }
    finally {
        & docker compose --project-name $project -f $composeFile down --volumes --remove-orphans
    }
}

Invoke-Case -Name 'fresh' -Body {
    param($project)
    Invoke-Compose -Project $project -CommandArguments @('run', '--rm', 'flyway', 'migrate')
    Invoke-Compose -Project $project -CommandArguments @('run', '--rm', 'flyway', 'validate')
    $actual = Invoke-Psql -Project $project -Sql @'
SELECT to_regclass('public.core_records') IS NOT NULL;
SELECT EXISTS (
    SELECT 1 FROM pg_index index_definition
    JOIN pg_attribute attribute
      ON attribute.attrelid = 'public.core_records'::regclass
     AND attribute.attnum = index_definition.indkey[0]
    WHERE index_definition.indrelid = 'public.core_records'::regclass
      AND index_definition.indisunique
      AND index_definition.indnkeyatts = 1
      AND attribute.attname = 'source_id'
);
SELECT COUNT(*) = 2 FROM pg_trigger
WHERE tgrelid = 'public.core_records'::regclass
  AND tgname IN ('trg_block_update', 'trg_block_delete')
  AND NOT tgisinternal;
SELECT COUNT(*) FROM public.flyway_schema_history
WHERE success AND version IN ('1', '2', '3', '4');
SELECT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'pgcrypto');
SELECT to_regclass('public.embedding_specs') IS NOT NULL;
SELECT to_regclass('public.core_record_embeddings') IS NOT NULL;
SELECT pg_catalog.format_type(attribute.atttypid, attribute.atttypmod) = 'vector(1536)'
FROM pg_attribute attribute
WHERE attribute.attrelid = 'public.core_records'::regclass
  AND attribute.attname = 'embedding'
  AND NOT attribute.attisdropped;
'@
    Assert-Equal -Actual $actual[0] -Expected 't' -Message 'Fresh DB nao criou core_records'
    Assert-Equal -Actual $actual[1] -Expected 't' -Message 'Fresh DB nao criou UNIQUE(source_id)'
    Assert-Equal -Actual $actual[2] -Expected 't' -Message 'Fresh DB nao preservou triggers append-only'
    Assert-Equal -Actual $actual[3] -Expected '4' -Message 'Fresh DB nao registrou V1, V2, V3 e V4 no Flyway history'
    Assert-Equal -Actual $actual[4] -Expected 't' -Message 'Fresh DB nao instalou pgcrypto'
    Assert-Equal -Actual $actual[5] -Expected 't' -Message 'Fresh DB nao criou embedding_specs'
    Assert-Equal -Actual $actual[6] -Expected 't' -Message 'Fresh DB nao criou core_record_embeddings'
    Assert-Equal -Actual $actual[7] -Expected 't' -Message 'V3 alterou core_records.embedding historico'

    $v4Columns = Invoke-Psql -Project $project -Sql @'
SELECT COUNT(*) FROM information_schema.columns
WHERE table_schema = 'public' AND table_name = 'core_records'
  AND column_name IN ('source_item_id', 'source_occurrence_key', 'source_state_sha256', 'record_state_sha256', 'version_reason')
  AND is_nullable = 'YES';
SELECT EXISTS (SELECT 1 FROM pg_indexes WHERE indexname = 'core_records_source_item_version_key');
SELECT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'core_records_previous_version_id_key');
'@
    Assert-Equal -Actual $v4Columns[0] -Expected '5' -Message 'V4 nao criou as cinco colunas nullable'
    Assert-Equal -Actual $v4Columns[1] -Expected 't' -Message 'V4 nao criou unicidade logica parcial'
    Assert-Equal -Actual $v4Columns[2] -Expected 't' -Message 'V4 nao criou unicidade de predecessor'

    $stateA = 'a' * 64
    $stateB = 'b' * 64
    $occurrence = 'c' * 64
    $idD = 'alc:v1:' + ('d' * 64)
    $idE = 'alc:v1:' + ('e' * 64)
    $idF = 'alc:v1:' + ('f' * 64)
    $id1 = 'alc:v1:' + ('1' * 64)
    $id2 = 'alc:v1:' + ('2' * 64)
    $id3 = 'alc:v1:' + ('3' * 64)
    $id4 = 'alc:v1:' + ('4' * 64)
    $id5 = 'alc:v1:' + ('5' * 64)
    $id6 = 'alc:v1:' + ('6' * 64)
    $id7 = 'alc:v1:' + ('7' * 64)
    $id8 = 'alc:v1:' + ('8' * 64)
    $id9 = 'alc:v1:' + ('9' * 64)
    Invoke-Psql -Project $project -Sql @"
INSERT INTO public.core_records (
    id, schema_version, type, source, source_id, timestamp, content, provenance,
    source_item_id, source_occurrence_key, source_state_sha256, record_state_sha256
) VALUES
    ('00000000-0000-0000-0000-000000000201', '1.1.0', 'observation', 'synthetic', '$idD', now(), '{}'::jsonb, '{}'::jsonb, 'item-1', NULL, '$stateA', '$stateA'),
    ('00000000-0000-0000-0000-000000000202', '1.1.0', 'observation', 'synthetic', '$idE', now(), '{}'::jsonb, '{}'::jsonb, NULL, '$occurrence', '$stateA', '$stateA');
"@ | Out-Null
    Invoke-Psql -Project $project -Sql @"
INSERT INTO public.core_records (
    id, schema_version, type, source, source_id, timestamp, content, provenance,
    source_item_id, source_state_sha256, record_state_sha256
) VALUES (
    '00000000-0000-0000-0000-000000000213', '1.1.0', 'observation', 'synthetic', '$id8', now(), '{}'::jsonb, '{}'::jsonb,
    'item-null-reason', '$stateA', '$stateA'
);
"@ | Out-Null
    Assert-PsqlRejected -Project $project -Message 'V4 aceitou version logica sem version_reason' -ExpectedConstraint 'core_records_v4_shape_check' -Sql @"
INSERT INTO public.core_records (
    id, schema_version, type, source, source_id, timestamp, content, provenance,
    previous_version_id, source_item_id, source_state_sha256, record_state_sha256,
    version, version_reason
) VALUES (
    '00000000-0000-0000-0000-000000000214', '1.1.0', 'observation', 'synthetic', '$id9', now(), '{}'::jsonb, '{}'::jsonb,
    '00000000-0000-0000-0000-000000000213', 'item-null-reason', '$stateB', '$stateB',
    2, NULL
);
"@
    Assert-PsqlRejected -Project $project -Message 'V4 aceitou source_id invalido' -Sql @"
INSERT INTO public.core_records (id, schema_version, type, source, source_id, timestamp, content, provenance, source_item_id, source_state_sha256, record_state_sha256)
VALUES ('00000000-0000-0000-0000-000000000203', '1.1.0', 'observation', 'synthetic', 'bad-id', now(), '{}'::jsonb, '{}'::jsonb, 'item-2', '$stateA', '$stateA');
"@
    Assert-PsqlRejected -Project $project -Message 'V4 aceitou source_id ausente' -Sql @"
INSERT INTO public.core_records (id, schema_version, type, source, source_id, timestamp, content, provenance, source_item_id, source_state_sha256, record_state_sha256)
VALUES ('00000000-0000-0000-0000-000000000212', '1.1.0', 'observation', 'synthetic', NULL, now(), '{}'::jsonb, '{}'::jsonb, 'item-null-id', '$stateA', '$stateA');
"@
    Assert-PsqlRejected -Project $project -Message 'V4 aceitou hash uppercase' -Sql @"
INSERT INTO public.core_records (id, schema_version, type, source, source_id, timestamp, content, provenance, source_item_id, source_state_sha256, record_state_sha256)
VALUES ('00000000-0000-0000-0000-000000000204', '1.1.0', 'observation', 'synthetic', '$idF', now(), '{}'::jsonb, '{}'::jsonb, 'item-3', 'A$($stateA.Substring(1))', '$stateA');
"@
    Assert-PsqlRejected -Project $project -Message 'V4 aceitou version logica sem predecessor' -Sql @"
INSERT INTO public.core_records (id, schema_version, type, source, source_id, timestamp, content, provenance, source_item_id, source_state_sha256, record_state_sha256, version, version_reason)
VALUES ('00000000-0000-0000-0000-000000000205', '1.1.0', 'observation', 'synthetic', '$id1', now(), '{}'::jsonb, '{}'::jsonb, 'item-4', '$stateA', '$stateB', 2, 'SOURCE_CHANGE');
"@
    Assert-PsqlRejected -Project $project -Message 'V4 aceitou identityless versionada' -Sql @"
INSERT INTO public.core_records (id, schema_version, type, source, source_id, timestamp, content, provenance, source_item_id, source_occurrence_key, source_state_sha256, record_state_sha256, version)
VALUES ('00000000-0000-0000-0000-000000000206', '1.1.0', 'observation', 'synthetic', '$id2', now(), '{}'::jsonb, '{}'::jsonb, NULL, '$occurrence', '$stateA', '$stateB', 2);
"@
    Assert-PsqlRejected -Project $project -Message 'V4 aceitou version_reason invalido' -Sql @"
INSERT INTO public.core_records (id, schema_version, type, source, source_id, timestamp, content, provenance, source_item_id, source_state_sha256, record_state_sha256, version_reason)
VALUES ('00000000-0000-0000-0000-000000000207', '1.1.0', 'observation', 'synthetic', '$id3', now(), '{}'::jsonb, '{}'::jsonb, 'item-5', '$stateA', '$stateA', 'BAD');
"@
    Assert-PsqlRejected -Project $project -Message 'V4 aceitou duplicidade logica' -Sql @"
INSERT INTO public.core_records (id, schema_version, type, source, source_id, timestamp, content, provenance, source_item_id, source_state_sha256, record_state_sha256)
VALUES ('00000000-0000-0000-0000-000000000208', '1.1.0', 'observation', 'synthetic', '$id4', now(), '{}'::jsonb, '{}'::jsonb, 'item-1', '$stateA', '$stateA');
"@
    Invoke-Psql -Project $project -Sql @"
INSERT INTO public.core_records (id, schema_version, type, source, source_id, timestamp, content, provenance, source_item_id, source_occurrence_key, source_state_sha256, record_state_sha256)
VALUES ('00000000-0000-0000-0000-000000000209', '1.1.0', 'observation', 'synthetic', '$id5', now(), '{}'::jsonb, '{}'::jsonb, NULL, '$occurrence', '$stateB', '$stateB');
"@ | Out-Null
    Invoke-Psql -Project $project -Sql @"
INSERT INTO public.core_records (id, schema_version, type, source, source_id, timestamp, content, provenance, previous_version_id, source_item_id, source_state_sha256, record_state_sha256, version, version_reason)
VALUES ('00000000-0000-0000-0000-000000000210', '1.1.0', 'observation', 'synthetic', '$id6', now(), '{}'::jsonb, '{}'::jsonb, '00000000-0000-0000-0000-000000000201', 'item-1', '$stateB', '$stateB', 2, 'SOURCE_CHANGE');
"@ | Out-Null
    Assert-PsqlRejected -Project $project -Message 'V4 aceitou predecessor duplicado' -Sql @"
INSERT INTO public.core_records (id, schema_version, type, source, source_id, timestamp, content, provenance, previous_version_id, source_item_id, source_state_sha256, record_state_sha256, version, version_reason)
VALUES ('00000000-0000-0000-0000-000000000211', '1.1.0', 'observation', 'synthetic', '$id7', now(), '{}'::jsonb, '{}'::jsonb, '00000000-0000-0000-0000-000000000201', 'item-2', '$stateB', '$stateB', 2, 'SOURCE_CHANGE');
"@

    Invoke-Psql -Project $project -Sql @'
INSERT INTO public.core_records (
    id, schema_version, type, source, source_id, timestamp, content, provenance
)
VALUES (
    '00000000-0000-0000-0000-000000000101',
    '1.1.0',
    'observation',
    'synthetic',
    'semantic-v3-core',
    now(),
    '{"raw_text":"synthetic","normalized_text":"synthetic"}'::jsonb,
    '{"origin_system":"synthetic"}'::jsonb
);

WITH spec_input AS (
    SELECT
        1::smallint AS spec_format_version,
        'synthetic/model'::text AS model_id,
        'synthetic-revision'::text AS model_revision,
        repeat('a', 64)::text AS model_artifact_manifest_sha256,
        'synthetic/tokenizer'::text AS tokenizer_id,
        'synthetic-tokenizer-revision'::text AS tokenizer_revision,
        3::integer AS dimension,
        4::integer AS chunk_size_tokens,
        1::integer AS overlap_tokens,
        'query: '::text AS query_prefix,
        'passage: '::text AS passage_prefix,
        true AS normalize_embeddings,
        8::integer AS max_sequence_length,
        'mean'::text AS pooling_method,
        'sentence-transformers'::text AS encoder_implementation,
        'synthetic-version'::text AS encoder_implementation_version,
        '3.12.10'::text AS python_version,
        '5.6.0'::text AS sentence_transformers_version,
        '4.52.3'::text AS transformers_version,
        '2.7.0+cpu'::text AS torch_version,
        'cpu'::text AS inference_device,
        'float32'::text AS inference_dtype,
        true AS deterministic_algorithms,
        'torch.use_deterministic_algorithms=true;warn_only=false'::text AS determinism_config,
        'encode-v1'::text AS embedding_algorithm_version,
        'window-v1'::text AS chunking_algorithm_version
)
INSERT INTO public.embedding_specs (
    embedding_spec_id, spec_format_version, model_id, model_revision,
    model_artifact_manifest_sha256, tokenizer_id, tokenizer_revision,
    dimension, chunk_size_tokens, overlap_tokens, query_prefix, passage_prefix,
    normalize_embeddings, max_sequence_length, pooling_method,
    encoder_implementation, encoder_implementation_version, python_version,
    sentence_transformers_version, transformers_version, torch_version,
    inference_device, inference_dtype, deterministic_algorithms,
    determinism_config, embedding_algorithm_version, chunking_algorithm_version
)
SELECT
    encode(digest(convert_to(public.embedding_spec_canonical_payload_v1(
        spec_format_version, model_id, model_revision, model_artifact_manifest_sha256,
        tokenizer_id, tokenizer_revision, dimension, chunk_size_tokens,
        overlap_tokens, query_prefix, passage_prefix, normalize_embeddings,
        max_sequence_length, pooling_method, encoder_implementation,
        encoder_implementation_version, python_version,
        sentence_transformers_version, transformers_version, torch_version,
        inference_device, inference_dtype, deterministic_algorithms,
        determinism_config, embedding_algorithm_version, chunking_algorithm_version
    ), 'UTF8'), 'sha256'), 'hex'),
    spec_format_version, model_id, model_revision, model_artifact_manifest_sha256,
    tokenizer_id, tokenizer_revision, dimension, chunk_size_tokens,
    overlap_tokens, query_prefix, passage_prefix, normalize_embeddings,
    max_sequence_length, pooling_method, encoder_implementation,
    encoder_implementation_version, python_version,
    sentence_transformers_version, transformers_version, torch_version,
    inference_device, inference_dtype, deterministic_algorithms,
    determinism_config, embedding_algorithm_version, chunking_algorithm_version
FROM spec_input;

INSERT INTO public.core_record_embeddings (
    core_record_id, embedding_spec_id, chunk_index, token_start, token_end,
    normalized_text_sha256, embedding
)
SELECT
    '00000000-0000-0000-0000-000000000101',
    embedding_spec_id,
    0,
    0,
    4,
    encode(digest(convert_to('synthetic', 'UTF8'), 'sha256'), 'hex'),
    '[0.1,0.2,0.3]'::vector
FROM public.embedding_specs;

INSERT INTO public.core_record_embeddings (
    core_record_id, embedding_spec_id, chunk_index, token_start, token_end,
    normalized_text_sha256, embedding
)
SELECT
    '00000000-0000-0000-0000-000000000101',
    embedding_spec_id,
    0,
    0,
    4,
    encode(digest(convert_to('synthetic', 'UTF8'), 'sha256'), 'hex'),
    '[0.3,0.2,0.1]'::vector
FROM public.embedding_specs
ON CONFLICT (core_record_id, embedding_spec_id, chunk_index) DO NOTHING;
'@ | Out-Null

    $invariants = Invoke-Psql -Project $project -Sql @'
SELECT COUNT(*) = 1 FROM public.core_record_embeddings;
SELECT embedding = '[0.1,0.2,0.3]'::vector FROM public.core_record_embeddings;
'@
    Assert-Equal -Actual $invariants[0] -Expected 't' -Message 'Reexecucao idempotente inseriu segundo chunk'
    Assert-Equal -Actual $invariants[1] -Expected 't' -Message 'Reexecucao idempotente substituiu vetor persistido'

    $specMutationGuard = Invoke-Psql -Project $project -Sql @'
SELECT EXISTS (
    SELECT 1
    FROM pg_trigger
    WHERE tgrelid = 'public.embedding_specs'::regclass
      AND tgname = 'trg_block_embedding_specs_mutation'
      AND NOT tgisinternal
      AND tgenabled = 'O'
);
'@
    Assert-Equal -Actual $specMutationGuard[0] -Expected 't' -Message 'V3 nao criou trigger de imutabilidade de spec'
    Assert-PsqlRejected -Project $project -Message 'V3 aceitou hash divergente' -Sql @'
INSERT INTO public.core_record_embeddings (core_record_id, embedding_spec_id, chunk_index, token_start, token_end, normalized_text_sha256, embedding)
VALUES ('00000000-0000-0000-0000-000000000101', (SELECT embedding_spec_id FROM public.embedding_specs), 1, 3, 4, repeat('b', 64), '[0.1,0.2,0.3]'::vector);
'@
    Assert-PsqlRejected -Project $project -Message 'V3 aceitou dimensao divergente' -Sql @'
INSERT INTO public.core_record_embeddings (core_record_id, embedding_spec_id, chunk_index, token_start, token_end, normalized_text_sha256, embedding)
VALUES ('00000000-0000-0000-0000-000000000101', (SELECT embedding_spec_id FROM public.embedding_specs), 1, 3, 4, encode(digest(convert_to('synthetic', 'UTF8'), 'sha256'), 'hex'), '[0.1,0.2]'::vector);
'@
    Assert-PsqlRejected -Project $project -Message 'V3 aceitou offsets divergentes' -Sql @'
INSERT INTO public.core_record_embeddings (core_record_id, embedding_spec_id, chunk_index, token_start, token_end, normalized_text_sha256, embedding)
VALUES ('00000000-0000-0000-0000-000000000101', (SELECT embedding_spec_id FROM public.embedding_specs), 1, 1, 4, encode(digest(convert_to('synthetic', 'UTF8'), 'sha256'), 'hex'), '[0.1,0.2,0.3]'::vector);
'@
    Assert-PsqlRejected -Project $project -Message 'V3 aceitou metadados divergentes na mesma PK' -Sql @'
INSERT INTO public.core_record_embeddings (core_record_id, embedding_spec_id, chunk_index, token_start, token_end, normalized_text_sha256, embedding)
VALUES ('00000000-0000-0000-0000-000000000101', (SELECT embedding_spec_id FROM public.embedding_specs), 0, 0, 3, encode(digest(convert_to('synthetic', 'UTF8'), 'sha256'), 'hex'), '[0.3,0.2,0.1]'::vector)
ON CONFLICT (core_record_id, embedding_spec_id, chunk_index) DO NOTHING;
'@
    Invoke-Psql -Project $project -Sql @'
INSERT INTO public.core_records (
    id, schema_version, type, source, source_id, timestamp, content, provenance
)
VALUES (
    '00000000-0000-0000-0000-000000000102',
    '1.1.0',
    'observation',
    'synthetic',
    'semantic-v3-empty',
    now(),
    '{"raw_text":"","normalized_text":""}'::jsonb,
    '{"origin_system":"synthetic"}'::jsonb
);
'@ | Out-Null
    Invoke-Psql -Project $project -Sql @'
INSERT INTO public.core_records (
    id, schema_version, type, source, source_id, timestamp, content, provenance
)
VALUES (
    '00000000-0000-0000-0000-000000000103',
    '1.1.0',
    'observation',
    'synthetic',
    'semantic-v3-missing-normalized-text',
    now(),
    '{"raw_text":"synthetic"}'::jsonb,
    '{"origin_system":"synthetic"}'::jsonb
);
'@ | Out-Null
    Assert-PsqlRejected -Project $project -Message 'V3 aceitou embedding sem normalized_text' -Sql @'
INSERT INTO public.core_record_embeddings (core_record_id, embedding_spec_id, chunk_index, token_start, token_end, normalized_text_sha256, embedding)
VALUES ('00000000-0000-0000-0000-000000000103', (SELECT embedding_spec_id FROM public.embedding_specs), 0, 0, 1, repeat('a', 64), '[0.1,0.2,0.3]'::vector);
'@
    Invoke-Psql -Project $project -Sql @'
INSERT INTO public.core_records (
    id, schema_version, type, source, source_id, timestamp, content, provenance
)
VALUES (
    '00000000-0000-0000-0000-000000000104',
    '1.1.0',
    'observation',
    'synthetic',
    'semantic-v3-nonstring-normalized-text',
    now(),
    '{"raw_text":"synthetic","normalized_text":123}'::jsonb,
    '{"origin_system":"synthetic"}'::jsonb
);
'@ | Out-Null
    Assert-PsqlRejected -Project $project -Message 'V3 aceitou normalized_text nao-string' -Sql @'
INSERT INTO public.core_record_embeddings (core_record_id, embedding_spec_id, chunk_index, token_start, token_end, normalized_text_sha256, embedding)
VALUES ('00000000-0000-0000-0000-000000000104', (SELECT embedding_spec_id FROM public.embedding_specs), 0, 0, 1, repeat('a', 64), '[0.1,0.2,0.3]'::vector);
'@
    Assert-PsqlRejected -Project $project -Message 'V3 aceitou embedding para normalized_text vazio' -Sql @'
INSERT INTO public.core_record_embeddings (core_record_id, embedding_spec_id, chunk_index, token_start, token_end, normalized_text_sha256, embedding)
VALUES ('00000000-0000-0000-0000-000000000102', (SELECT embedding_spec_id FROM public.embedding_specs), 0, 0, 1, encode(digest(convert_to('', 'UTF8'), 'sha256'), 'hex'), '[0.1,0.2,0.3]'::vector);
'@
    Assert-PsqlRejected -Project $project -Message 'V3 aceitou core_record_id inexistente' -Sql @'
INSERT INTO public.core_record_embeddings (core_record_id, embedding_spec_id, chunk_index, token_start, token_end, normalized_text_sha256, embedding)
VALUES ('00000000-0000-0000-0000-000000000199', (SELECT embedding_spec_id FROM public.embedding_specs), 0, 0, 1, repeat('a', 64), '[0.1,0.2,0.3]'::vector);
'@
    Assert-PsqlRejected -Project $project -Message 'V3 aceitou embedding_spec_id inexistente' -Sql @'
INSERT INTO public.core_record_embeddings (core_record_id, embedding_spec_id, chunk_index, token_start, token_end, normalized_text_sha256, embedding)
VALUES ('00000000-0000-0000-0000-000000000101', 'missing-embedding-spec', 0, 0, 1, encode(digest(convert_to('synthetic', 'UTF8'), 'sha256'), 'hex'), '[0.1,0.2,0.3]'::vector);
'@
    Assert-PsqlRejected -Project $project -Message 'V3 aceitou UPDATE de spec' -Sql @'
UPDATE public.embedding_specs SET model_id = 'changed';
'@
    Assert-PsqlRejected -Project $project -Message 'V3 aceitou DELETE de spec' -Sql @'
DELETE FROM public.embedding_specs;
'@
    Assert-PsqlRejected -Project $project -Message 'V3 aceitou UPDATE de embedding' -Sql @"
UPDATE public.core_record_embeddings SET embedding = '[0.3,0.2,0.1]'::vector WHERE core_record_id = '00000000-0000-0000-0000-000000000101';
"@

    Invoke-Psql -Project $project -Sql @'
DELETE FROM public.core_record_embeddings
WHERE core_record_id = '00000000-0000-0000-0000-000000000101'
  AND embedding_spec_id = (SELECT embedding_spec_id FROM public.embedding_specs);
'@ | Out-Null
    $deleteAllowed = Invoke-Psql -Project $project -Sql 'SELECT COUNT(*) = 0 FROM public.core_record_embeddings;'
    Assert-Equal -Actual $deleteAllowed[0] -Expected 't' -Message 'V3 bloqueou DELETE deliberado de infraestrutura derivada'
}

Invoke-Case -Name 'idempotency' -Body {
    param($project)
    Invoke-Compose -Project $project -CommandArguments @('run', '--rm', 'flyway', 'migrate')
    Invoke-Compose -Project $project -CommandArguments @('run', '--rm', 'flyway', 'migrate')
    Invoke-Compose -Project $project -CommandArguments @('run', '--rm', 'flyway', 'validate')
    $actual = Invoke-Psql -Project $project -Sql "SELECT COUNT(*) FROM public.flyway_schema_history WHERE success AND version IN ('1', '2', '3', '4');"
    Assert-Equal -Actual $actual[0] -Expected '4' -Message 'Segundo migrate registrou nova migration'
}

Invoke-Case -Name 'adoption_without_unique' -Body {
    param($project)
    Initialize-LegacyV1 -Project $project
    Invoke-Psql -Project $project -Sql "ALTER TABLE public.core_records ADD COLUMN source_id TEXT; INSERT INTO public.core_records (id, schema_version, type, source, source_id, timestamp, content, provenance) VALUES ('00000000-0000-0000-0000-000000000001', '1', 'observation', 'synthetic', 'legacy-source', now(), '{}'::jsonb, '{}'::jsonb);" | Out-Null
    Invoke-F0032 -Project $project -Action 'preflight'
    & docker compose --project-name $project -f $composeFile run --rm flyway migrate 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) { throw 'migrate fez auto-baseline em banco legado nao vazio' }
    $historyBefore = Invoke-Psql -Project $project -Sql "SELECT to_regclass('public.flyway_schema_history') IS NULL;"
    Assert-Equal -Actual $historyBefore[0] -Expected 't' -Message 'migrate direto criou flyway_schema_history'
    Invoke-F0032 -Project $project -Action 'adopt'
    $actual = Invoke-Psql -Project $project -Sql @'
SELECT EXISTS (
    SELECT 1 FROM pg_index index_definition
    JOIN pg_attribute attribute
      ON attribute.attrelid = 'public.core_records'::regclass
     AND attribute.attnum = index_definition.indkey[0]
    WHERE index_definition.indrelid = 'public.core_records'::regclass
      AND index_definition.indisunique
      AND index_definition.indnkeyatts = 1
      AND attribute.attname = 'source_id'
);
SELECT COUNT(*) FROM public.flyway_schema_history WHERE success AND version = '2';
SELECT COUNT(*) FROM public.flyway_schema_history WHERE success AND version = '3';
SELECT COUNT(*) FROM public.flyway_schema_history WHERE success AND version = '4';
SELECT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'pgcrypto');
SELECT to_regclass('public.embedding_specs') IS NOT NULL
   AND to_regclass('public.core_record_embeddings') IS NOT NULL;
'@
    Assert-Equal -Actual $actual[0] -Expected 't' -Message 'Adoção nao criou UNIQUE(source_id)'
    Assert-Equal -Actual $actual[1] -Expected '1' -Message 'Adoção nao aplicou V2'
    Assert-Equal -Actual $actual[2] -Expected '1' -Message 'Adoção nao aplicou V3'
    Assert-Equal -Actual $actual[3] -Expected '1' -Message 'Adoção nao aplicou V4'
    Assert-Equal -Actual $actual[4] -Expected 't' -Message 'Adoção nao instalou pgcrypto'
    Assert-Equal -Actual $actual[5] -Expected 't' -Message 'Adoção nao criou infraestrutura derivada V3'
}

Invoke-Case -Name 'adoption_existing_unique' -Body {
    param($project)
    Initialize-LegacyV1 -Project $project
    Invoke-Psql -Project $project -Sql "ALTER TABLE public.core_records ADD COLUMN source_id TEXT; ALTER TABLE public.core_records ADD CONSTRAINT legacy_source_id_unique UNIQUE (source_id);" | Out-Null
    Invoke-F0032 -Project $project -Action 'adopt'
    $actual = Invoke-Psql -Project $project -Sql @'
SELECT COUNT(*) FROM pg_index index_definition
JOIN pg_attribute attribute
  ON attribute.attrelid = 'public.core_records'::regclass
 AND attribute.attnum = index_definition.indkey[0]
WHERE index_definition.indrelid = 'public.core_records'::regclass
  AND index_definition.indisunique
  AND index_definition.indnkeyatts = 1
  AND attribute.attname = 'source_id';
'@
    Assert-Equal -Actual $actual[0] -Expected '1' -Message 'V2 duplicou UNIQUE(source_id) existente'
}

Invoke-Case -Name 'preflight_default_incompatible' -Body {
    param($project)
    Initialize-LegacyV1 -Project $project
    Invoke-Psql -Project $project -Sql 'ALTER TABLE public.core_records ALTER COLUMN system_status DROP DEFAULT;' | Out-Null
    Assert-AdoptRejected -Project $project -Message 'P1a default V1 ausente'
    $actual = Invoke-Psql -Project $project -Sql @'
SELECT NOT EXISTS (
    SELECT 1 FROM pg_attrdef
    WHERE adrelid = 'public.core_records'::regclass
      AND adnum = (SELECT attnum FROM pg_attribute WHERE attrelid = 'public.core_records'::regclass AND attname = 'system_status')
);
'@
    Assert-Equal -Actual $actual[0] -Expected 't' -Message 'P1a alterou o default sintetico'
}

Invoke-Case -Name 'preflight_primary_key_incompatible' -Body {
    param($project)
    Initialize-LegacyV1 -Project $project
    Invoke-Psql -Project $project -Sql @'
ALTER TABLE public.core_records DROP CONSTRAINT core_records_pkey;
ALTER TABLE public.core_records ADD CONSTRAINT legacy_wrong_primary_key PRIMARY KEY (schema_version);
'@ | Out-Null
    Assert-AdoptRejected -Project $project -Message 'P1b primary key divergente'
    $actual = Invoke-Psql -Project $project -Sql @'
SELECT conkey = ARRAY[(SELECT attnum FROM pg_attribute WHERE attrelid = 'public.core_records'::regclass AND attname = 'schema_version')]::smallint[]
FROM pg_constraint
WHERE conrelid = 'public.core_records'::regclass AND contype = 'p';
'@
    Assert-Equal -Actual $actual[0] -Expected 't' -Message 'P1b reparou a primary key sintetica'
}

Invoke-Case -Name 'preflight_function_incompatible' -Body {
    param($project)
    Initialize-LegacyV1 -Project $project
    Invoke-Psql -Project $project -Sql @'
CREATE OR REPLACE FUNCTION public.block_mutation()
RETURNS TRIGGER AS $$
BEGIN
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
'@ | Out-Null
    Assert-AdoptRejected -Project $project -Message 'P1c block_mutation inoperante'
    $actual = Invoke-Psql -Project $project -Sql "SELECT regexp_replace(lower(prosrc), '[[:space:]]', '', 'g') = 'beginreturnnew;end;' FROM pg_proc WHERE oid = 'public.block_mutation()'::regprocedure;"
    Assert-Equal -Actual $actual[0] -Expected 't' -Message 'P1c reparou block_mutation sintetica'
}

Invoke-Case -Name 'preflight_trigger_disabled' -Body {
    param($project)
    Initialize-LegacyV1 -Project $project
    Invoke-Psql -Project $project -Sql 'ALTER TABLE public.core_records DISABLE TRIGGER trg_block_update;' | Out-Null
    Assert-AdoptRejected -Project $project -Message 'P1d trigger desabilitado'
    $actual = Invoke-Psql -Project $project -Sql "SELECT tgenabled = 'D' FROM pg_trigger WHERE tgrelid = 'public.core_records'::regclass AND tgname = 'trg_block_update';"
    Assert-Equal -Actual $actual[0] -Expected 't' -Message 'P1d reabilitou o trigger sintetico'
}

Invoke-Case -Name 'preflight_trigger_function_incompatible' -Body {
    param($project)
    Initialize-LegacyV1 -Project $project
    Invoke-Psql -Project $project -Sql @'
CREATE FUNCTION public.allow_mutation()
RETURNS TRIGGER AS $$
BEGIN
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER trg_block_update ON public.core_records;
CREATE TRIGGER trg_block_update
    BEFORE UPDATE ON public.core_records
    FOR EACH ROW EXECUTE FUNCTION public.allow_mutation();
'@ | Out-Null
    Assert-AdoptRejected -Project $project -Message 'P1e trigger com funcao alvo incorreta'
    $actual = Invoke-Psql -Project $project -Sql "SELECT tgfoid = 'public.allow_mutation()'::regprocedure FROM pg_trigger WHERE tgrelid = 'public.core_records'::regclass AND tgname = 'trg_block_update';"
    Assert-Equal -Actual $actual[0] -Expected 't' -Message 'P1e reparou o alvo do trigger sintetico'
}

Invoke-Case -Name 'preflight_index_incompatible' -Body {
    param($project)
    Initialize-LegacyV1 -Project $project
    Invoke-Psql -Project $project -Sql @'
DROP INDEX public.idx_core_records_source;
CREATE INDEX idx_core_records_source ON public.core_records (type);
'@ | Out-Null
    Assert-AdoptRejected -Project $project -Message 'P1f indice V1 com chave incorreta'
    $actual = Invoke-Psql -Project $project -Sql @'
SELECT attribute.attname = 'type'
FROM pg_index index_definition
JOIN pg_class index_class ON index_class.oid = index_definition.indexrelid
JOIN pg_attribute attribute
  ON attribute.attrelid = index_definition.indrelid
 AND attribute.attnum = index_definition.indkey[0]
WHERE index_definition.indrelid = 'public.core_records'::regclass
  AND index_class.relname = 'idx_core_records_source';
'@
    Assert-Equal -Actual $actual[0] -Expected 't' -Message 'P1f reparou o indice sintetico'
}

Invoke-Case -Name 'duplicate_failure' -Body {
    param($project)
    Initialize-LegacyV1 -Project $project
    Invoke-Psql -Project $project -Sql @'
ALTER TABLE public.core_records ADD COLUMN source_id TEXT;
INSERT INTO public.core_records (id, schema_version, type, source, source_id, timestamp, content, provenance)
VALUES
    ('00000000-0000-0000-0000-000000000011', '1', 'observation', 'synthetic', 'duplicate-source', now(), '{}'::jsonb, '{}'::jsonb),
    ('00000000-0000-0000-0000-000000000012', '1', 'observation', 'synthetic', 'duplicate-source', now(), '{}'::jsonb, '{}'::jsonb);
'@ | Out-Null
    Invoke-F0032 -Project $project -Action 'preflight'
    & pwsh -NoProfile -File 'scripts/postgres_migrations.ps1' `
        -Action 'adopt' -EnvFile '' -ComposeFile $composeFile -ProjectName $project 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) { throw 'V2 aceitou source_id duplicado' }
    $actual = Invoke-Psql -Project $project -Sql @'
SELECT COUNT(*) FROM public.core_records;
SELECT COUNT(*) FROM public.core_records WHERE source_id = 'duplicate-source';
SELECT EXISTS (
    SELECT 1 FROM pg_index index_definition
    JOIN pg_attribute attribute
      ON attribute.attrelid = 'public.core_records'::regclass
     AND attribute.attnum = index_definition.indkey[0]
    WHERE index_definition.indrelid = 'public.core_records'::regclass
      AND index_definition.indisunique
      AND index_definition.indnkeyatts = 1
      AND attribute.attname = 'source_id'
);
'@
    Assert-Equal -Actual $actual[0] -Expected '2' -Message 'Falha de V2 modificou registros'
    Assert-Equal -Actual $actual[1] -Expected '2' -Message 'Falha de V2 alterou source_id duplicados'
    Assert-Equal -Actual $actual[2] -Expected 'f' -Message 'Falha de V2 criou UNIQUE(source_id)'
}
