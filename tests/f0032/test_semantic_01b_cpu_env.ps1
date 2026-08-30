$ErrorActionPreference = 'Stop'
$environmentRoot = Join-Path ([System.IO.Path]::GetTempPath()) ('alc-semantic-01b-cpu-' + [guid]::NewGuid())

try {
    python -m venv $environmentRoot
    if ($LASTEXITCODE -ne 0) { throw 'venv creation failed' }
    $python = Join-Path $environmentRoot 'Scripts\python.exe'
    & $python -m pip install --disable-pip-version-check --progress-bar off --quiet --upgrade pip
    if ($LASTEXITCODE -ne 0) { throw 'venv pip upgrade failed' }
    & $python -m pip install --disable-pip-version-check --progress-bar off --quiet -r requirements-semantic-01b.txt
    if ($LASTEXITCODE -ne 0) { throw 'CPU requirements installation failed' }
    & $python -m pip check
    if ($LASTEXITCODE -ne 0) { throw 'pip check failed' }
    & $python -c "import importlib.metadata as m, platform, torch; assert torch.version.cuda is None; print('PYTHON=' + platform.python_version()); print('TORCH=' + torch.__version__); print('TORCH_CUDA=' + str(torch.version.cuda)); print('SENTENCE_TRANSFORMERS=' + m.version('sentence-transformers')); print('TRANSFORMERS=' + m.version('transformers')); print('CPU_CLEAN_ENV_PROOF=PASS')"
    if ($LASTEXITCODE -ne 0) { throw 'CPU runtime verification failed' }
}
finally {
    if (Test-Path -LiteralPath $environmentRoot) {
        Remove-Item -LiteralPath $environmentRoot -Recurse -Force
    }
}
