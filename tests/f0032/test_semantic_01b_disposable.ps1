$ErrorActionPreference = 'Stop'
$composeFile = 'tests/f0032/docker-compose.yml'
$semanticComposeFile = 'tests/f0032/docker-compose.semantic-01b.yml'
$project = 'alc_semantic_01b_synthetic'
$modelCacheDir = $env:ALC_SEMANTIC_MODEL_CACHE_DIR

if ([string]::IsNullOrWhiteSpace($modelCacheDir)) {
    throw 'ALC_SEMANTIC_MODEL_CACHE_DIR must select the Hugging Face hub cache directory.'
}

try {
    & docker compose --project-name $project -f $composeFile -f $semanticComposeFile up -d --wait --wait-timeout 75 postgres
    if ($LASTEXITCODE -ne 0) { throw 'disposable PostgreSQL startup failed' }
    & docker compose --project-name $project -f $composeFile -f $semanticComposeFile run --rm flyway migrate
    if ($LASTEXITCODE -ne 0) { throw 'Flyway migrate failed' }
    python -u scripts/semantic_01b_synthetic_proof.py --dsn 'dbname=f0032_test user=f0032_test password=f0032_synthetic_only host=127.0.0.1 port=55432' --model-cache-dir $modelCacheDir
    if ($LASTEXITCODE -ne 0) { throw 'synthetic embedding proof failed' }
    Write-Output 'SEMANTIC_01B_DISPOSABLE=PASS'
}
finally {
    & docker compose --project-name $project -f $composeFile -f $semanticComposeFile down --volumes --remove-orphans
    if ($LASTEXITCODE -ne 0) { throw 'disposable PostgreSQL cleanup failed' }
}
