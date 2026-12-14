$ErrorActionPreference = "Stop"

function Assert-Success {
    param([string]$Message)

    if ($LASTEXITCODE -ne 0) {
        throw "$Message (exit code: $LASTEXITCODE)"
    }
}

$ProjectRoot = Split-Path -Parent $PSScriptRoot

Set-Location $ProjectRoot

$AppName = "ArchitectureCodeAgent"

$Distribution = Join-Path $ProjectRoot "dist\$AppName"

Write-Host "========================================"
Write-Host "ARCHITECTURE CODE AGENT - WINDOWS BUILD"
Write-Host "========================================"

# Stage 1: Verify Python.

Write-Host "`n[1/5] Checking Python environment"

python --version
Assert-Success "Python is unavailable"

python -c "import tkinter; print('Tkinter available')"
Assert-Success "Tkinter is unavailable"

# Stage 2: Install dependencies.

Write-Host "`n[2/5] Installing dependencies"

python -m pip install --upgrade pip
Assert-Success "Pip upgrade failed"

python -m pip install -r requirements.txt
Assert-Success "Dependency installation failed"

python -m pip install "pyinstaller>=6.16,<7"
Assert-Success "PyInstaller installation failed"

python -m pip check
Assert-Success "Dependency compatibility check failed"

# Stage 3: Run selected offline tests.

Write-Host "`n[3/5] Running offline regression tests"

python -m pytest `
    tests/test_runtime_manager.py `
    tests/test_windows_backend.py `
    tests/test_agent_edit_integration.py `
    tests/test_permission_propagation.py `
    -v --tb=short

Assert-Success "Regression tests failed"

# Stage 4: Build the executable.

Write-Host "`n[4/5] Building Windows executable"

python -m PyInstaller `
    --noconfirm `
    --clean `
    --onedir `
    --windowed `
    --name $AppName `
    --collect-all pydantic `
    --collect-submodules openai `
    main.py

Assert-Success "PyInstaller build failed"

# Stage 5: Validate build output.

Write-Host "`n[5/5] Validating executable"

$Executable = Join-Path $Distribution "$AppName.exe"

if (-not (Test-Path $Executable)) {
    throw "Expected executable was not created."
}

Write-Host "`n========================================"
Write-Host "EXECUTABLE BUILD SUCCESSFUL"
Write-Host "========================================"

Write-Host "Executable: $Executable"
Write-Host "Distribution: $Distribution"

Write-Host "`nStarting Python runtime bundling"

& (Join-Path $PSScriptRoot "bundle_runtime.ps1")

& (Join-Path $PSScriptRoot "bundle_node.ps1")

Write-Host "`nApplication and runtime build completed."
