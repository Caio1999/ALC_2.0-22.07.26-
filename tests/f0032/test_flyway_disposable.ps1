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
WHERE success AND version IN ('1', '2');
'@
    Assert-Equal -Actual $actual[0] -Expected 't' -Message 'Fresh DB nao criou core_records'
    Assert-Equal -Actual $actual[1] -Expected 't' -Message 'Fresh DB nao criou UNIQUE(source_id)'
    Assert-Equal -Actual $actual[2] -Expected 't' -Message 'Fresh DB nao preservou triggers append-only'
    Assert-Equal -Actual $actual[3] -Expected '2' -Message 'Fresh DB nao registrou V1 e V2 no Flyway history'
}

Invoke-Case -Name 'idempotency' -Body {
    param($project)
    Invoke-Compose -Project $project -CommandArguments @('run', '--rm', 'flyway', 'migrate')
    Invoke-Compose -Project $project -CommandArguments @('run', '--rm', 'flyway', 'migrate')
    Invoke-Compose -Project $project -CommandArguments @('run', '--rm', 'flyway', 'validate')
    $actual = Invoke-Psql -Project $project -Sql "SELECT COUNT(*) FROM public.flyway_schema_history WHERE success AND version IN ('1', '2');"
    Assert-Equal -Actual $actual[0] -Expected '2' -Message 'Segundo migrate registrou nova migration'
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
'@
    Assert-Equal -Actual $actual[0] -Expected 't' -Message 'Adoção nao criou UNIQUE(source_id)'
    Assert-Equal -Actual $actual[1] -Expected '1' -Message 'Adoção nao aplicou V2'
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
