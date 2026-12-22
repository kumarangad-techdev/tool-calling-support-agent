param([string]$PythonExe = "")

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot

$candidates = @(
    $PythonExe,
    $env:SUPPORTOPS_PYTHON,
    "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python310\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe"
) | Where-Object { $_ }

$python = $null
foreach ($candidate in $candidates) {
    if (Test-Path $candidate) {
        $python = (Resolve-Path $candidate).Path
        break
    }
}

if (-not $python) {
    $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if ($pythonCommand) {
        $python = $pythonCommand.Source
    }
}

if (-not $python) {
    $pyLauncher = Get-Command py -ErrorAction SilentlyContinue
    if ($pyLauncher) {
        $resolved = & $pyLauncher.Source -3 -c "import sys; print(sys.executable)"
        if ($resolved -and (Test-Path $resolved.Trim())) {
            $python = $resolved.Trim()
        }
    }
}

if (-not $python) {
    throw "Python was not found. Pass -PythonExe or set SUPPORTOPS_PYTHON."
}
$pythonArgsPrefix = @()

Set-Location $projectRoot
& $python @($pythonArgsPrefix + @("scripts\seed_db.py"))

Start-Process -FilePath $python -ArgumentList @($pythonArgsPrefix + @(
    "-m", "uvicorn", "app.main:app",
    "--host", "127.0.0.1",
    "--port", "8000"
)) -WorkingDirectory $projectRoot

Start-Sleep -Seconds 3
$healthReady = $false
for ($attempt = 0; $attempt -lt 10; $attempt++) {
    try {
        $response = Invoke-RestMethod -Uri "http://127.0.0.1:8000/health" -TimeoutSec 2
        if ($response.ok) {
            $healthReady = $true
            break
        }
    } catch {
        Start-Sleep -Seconds 1
    }
}
if (-not $healthReady) {
    throw "API did not become healthy on http://127.0.0.1:8000."
}

Start-Process -FilePath $python -ArgumentList @($pythonArgsPrefix + @(
    "-m", "streamlit", "run", ".\ui\streamlit_app.py",
    "--server.address", "127.0.0.1",
    "--server.port", "8501"
)) -WorkingDirectory $projectRoot

Write-Host "SupportOps API: http://127.0.0.1:8000"
Write-Host "SupportOps UI:  http://127.0.0.1:8501"
