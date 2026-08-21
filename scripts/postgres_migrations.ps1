[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('migrate', 'validate', 'preflight', 'adopt')]
    [string]$Action,
    [string]$EnvFile = '.env',
    [string]$ComposeFile = 'infra/docker-compose.yml',
    [string]$ProjectName
)

$ErrorActionPreference = 'Stop'

if ($EnvFile -and -not (Test-Path -LiteralPath $EnvFile)) {
    throw "Arquivo de ambiente nao encontrado: $EnvFile"
}

$composeBase = @('compose')
if ($ProjectName) { $composeBase += @('--project-name', $ProjectName) }
if ($EnvFile) { $composeBase += @('--env-file', $EnvFile) }
$composeBase += @('-f', $ComposeFile)

function Invoke-Compose {
    param([string[]]$CommandArguments)

    & docker @composeBase @CommandArguments
    if ($LASTEXITCODE -ne 0) {
        throw "docker compose falhou: $($CommandArguments -join ' ')"
    }
}

function Invoke-Preflight {
    # Query intentionally read-only: it accepts only V1 plus optional source_id.
    $preflightSql = @'
BEGIN TRANSACTION READ ONLY;
DO $$
DECLARE
    missing_or_incompatible TEXT;
BEGIN
    IF to_regclass('public.flyway_schema_history') IS NOT NULL THEN
        RAISE EXCEPTION 'F-0032 adoption preflight: flyway_schema_history already exists';
    END IF;

    IF NOT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'vector') THEN
        RAISE EXCEPTION 'F-0032 adoption preflight: pgvector extension is missing';
    END IF;

    IF to_regclass('public.core_records') IS NULL THEN
        RAISE EXCEPTION 'F-0032 adoption preflight: public.core_records is missing';
    END IF;

    WITH expected(name, data_type, nullable, default_expression) AS (
        VALUES
            ('id', 'uuid', false, NULL),
            ('schema_version', 'text', false, NULL),
            ('previous_version_id', 'uuid', true, NULL),
            ('system_status', 'text', false, '''active''::text'),
            ('type', 'text', false, NULL),
            ('source', 'text', false, NULL),
            ('timestamp', 'timestamp with time zone', false, NULL),
            ('content', 'jsonb', false, NULL),
            ('entities', 'jsonb', false, '''[]''::jsonb'),
            ('events', 'jsonb', false, '''[]''::jsonb'),
            ('relations', 'jsonb', false, '''[]''::jsonb'),
            ('provenance', 'jsonb', false, NULL),
            ('confidence', 'numeric(3,2)', false, '1.0'),
            ('version', 'integer', false, '1'),
            ('embedding', 'vector(1536)', true, NULL),
            ('created_at', 'timestamp with time zone', false, 'now')
    )
    SELECT string_agg(expected.name, ', ')
    INTO missing_or_incompatible
    FROM expected
    LEFT JOIN pg_attribute attribute
      ON attribute.attrelid = 'public.core_records'::regclass
     AND attribute.attname = expected.name
      AND attribute.attnum > 0
      AND NOT attribute.attisdropped
    LEFT JOIN pg_attrdef default_definition
      ON default_definition.adrelid = attribute.attrelid
     AND default_definition.adnum = attribute.attnum
    WHERE attribute.attname IS NULL
       OR pg_catalog.format_type(attribute.atttypid, attribute.atttypmod) <> expected.data_type
       OR attribute.attnotnull = expected.nullable
       OR (expected.default_expression IS NULL AND default_definition.oid IS NOT NULL)
       OR (
            expected.default_expression IS NOT NULL
            AND COALESCE(
                regexp_replace(
                    lower(pg_get_expr(default_definition.adbin, default_definition.adrelid)),
                    '[[:space:]()]',
                    '',
                    'g'
                ),
                ''
            ) <> expected.default_expression
       );

    IF missing_or_incompatible IS NOT NULL THEN
        RAISE EXCEPTION
            'F-0032 adoption preflight: incompatible core_records columns: %',
            missing_or_incompatible;
    END IF;

    IF EXISTS (
        SELECT 1
        FROM pg_attribute attribute
        WHERE attribute.attrelid = 'public.core_records'::regclass
          AND attribute.attnum > 0
          AND NOT attribute.attisdropped
          AND attribute.attname NOT IN (
              'id', 'schema_version', 'previous_version_id', 'system_status',
              'type', 'source', 'source_id', 'timestamp', 'content', 'entities',
              'events', 'relations', 'provenance', 'confidence', 'version',
              'embedding', 'created_at'
          )
    ) THEN
        RAISE EXCEPTION 'F-0032 adoption preflight: unexpected core_records column';
    END IF;

    IF EXISTS (
        SELECT 1
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = 'core_records'
          AND column_name = 'source_id'
          AND (data_type <> 'text' OR is_nullable <> 'YES')
    ) THEN
        RAISE EXCEPTION 'F-0032 adoption preflight: incompatible source_id column';
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint constraint_definition
        WHERE constraint_definition.conrelid = 'public.core_records'::regclass
          AND constraint_definition.contype = 'p'
          AND constraint_definition.conkey = ARRAY[
              (SELECT attnum
               FROM pg_attribute
               WHERE attrelid = 'public.core_records'::regclass
                 AND attname = 'id'
                 AND NOT attisdropped)
          ]::smallint[]
          AND NOT constraint_definition.condeferrable
          AND NOT constraint_definition.condeferred
    ) THEN
        RAISE EXCEPTION 'F-0032 adoption preflight: primary key is not V1 primary key (id)';
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM pg_proc function_definition
        WHERE function_definition.oid = 'public.block_mutation()'::regprocedure
          AND function_definition.prorettype = 'trigger'::regtype
          AND (SELECT nspname FROM pg_namespace WHERE oid = function_definition.pronamespace) = 'public'
          AND (SELECT lanname FROM pg_language WHERE oid = function_definition.prolang) = 'plpgsql'
          AND regexp_replace(lower(function_definition.prosrc), '[[:space:]]', '', 'g') =
              'beginraiseexception''alc2.0coreeappend-only.update/deletebloqueados.insiraumanovaversao.'';end;'
    ) THEN
        RAISE EXCEPTION 'F-0032 adoption preflight: block_mutation is not the V1 append-only function';
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM pg_trigger trigger_definition
        WHERE trigger_definition.tgrelid = 'public.core_records'::regclass
          AND trigger_definition.tgname = 'trg_block_update'
          AND NOT trigger_definition.tgisinternal
          AND trigger_definition.tgfoid = 'public.block_mutation()'::regprocedure
          AND trigger_definition.tgtype = 19
          AND trigger_definition.tgenabled = 'O'
    ) THEN
        RAISE EXCEPTION 'F-0032 adoption preflight: trg_block_update is not the enabled V1 BEFORE UPDATE row trigger';
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM pg_trigger trigger_definition
        WHERE trigger_definition.tgrelid = 'public.core_records'::regclass
          AND trigger_definition.tgname = 'trg_block_delete'
          AND NOT trigger_definition.tgisinternal
          AND trigger_definition.tgfoid = 'public.block_mutation()'::regprocedure
          AND trigger_definition.tgtype = 11
          AND trigger_definition.tgenabled = 'O'
    ) THEN
        RAISE EXCEPTION 'F-0032 adoption preflight: trg_block_delete is not the enabled V1 BEFORE DELETE row trigger';
    END IF;

    IF EXISTS (
        SELECT 1
        FROM (VALUES
            ('idx_core_records_timestamp', 'timestamp'),
            ('idx_core_records_source', 'source'),
            ('idx_core_records_type', 'type')
        ) AS expected_index(index_name, column_name)
        WHERE NOT EXISTS (
            SELECT 1
            FROM pg_index index_definition
            JOIN pg_class index_class ON index_class.oid = index_definition.indexrelid
            JOIN pg_am access_method ON access_method.oid = index_class.relam
            JOIN pg_attribute attribute
              ON attribute.attrelid = index_definition.indrelid
             AND attribute.attnum = index_definition.indkey[0]
            WHERE index_definition.indrelid = 'public.core_records'::regclass
              AND index_class.relname = expected_index.index_name
              AND access_method.amname = 'btree'
              AND NOT index_definition.indisunique
              AND index_definition.indisvalid
              AND index_definition.indisready
              AND index_definition.indpred IS NULL
              AND index_definition.indexprs IS NULL
              AND index_definition.indnkeyatts = 1
              AND index_definition.indnatts = 1
              AND index_definition.indkey[0] = attribute.attnum
              AND attribute.attname = expected_index.column_name
              AND index_definition.indoption[0] = 0
        )
    ) THEN
        RAISE EXCEPTION 'F-0032 adoption preflight: required Core indexes are not V1 indexes';
    END IF;
END;
$$;
COMMIT;
'@

    $preflightSql | & docker @composeBase 'exec' '-T' 'postgres' 'sh' '-lc' 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
    if ($LASTEXITCODE -ne 0) {
        throw 'F-0032 adoption preflight failed; no Flyway baseline was executed.'
    }
}

switch ($Action) {
    'migrate' {
        Invoke-Compose @('--profile', 'migrations', 'run', '--rm', 'flyway', 'migrate')
    }
    'validate' {
        Invoke-Compose @('--profile', 'migrations', 'run', '--rm', 'flyway', 'validate')
    }
    'preflight' {
        Invoke-Preflight
    }
    'adopt' {
        Invoke-Preflight
        Invoke-Compose @('--profile', 'migrations', 'run', '--rm', 'flyway', 'baseline', '-baselineVersion=1')
        Invoke-Compose @('--profile', 'migrations', 'run', '--rm', 'flyway', 'migrate')
        Invoke-Compose @('--profile', 'migrations', 'run', '--rm', 'flyway', 'validate')
    }
}
