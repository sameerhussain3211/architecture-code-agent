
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

$RuntimeDirectory = Join-Path $Distribution "runtime"

Write-Host "========================================"
Write-Host "BUNDLING STANDALONE PYTHON RUNTIME"
Write-Host "========================================"

# Stage 1: Locate the installed Python runtime.

Write-Host "`n[1/6] Locating Python installation"

$PythonHome = (
    python -c "import sys; print(sys.base_prefix)"
).Trim()

Assert-Success "Unable to locate Python installation"

if (-not (Test-Path "$PythonHome\python.exe")) {
    throw "Python executable not found in $PythonHome"
}

if (-not (Test-Path $Distribution)) {
    throw "Application distribution does not exist."
}

Write-Host "Python installation: $PythonHome"

# Stage 2: Copy the full runtime.

Write-Host "`n[2/6] Copying Python runtime"

if (Test-Path $RuntimeDirectory) {
    Remove-Item $RuntimeDirectory -Recurse -Force
}

New-Item `
    -ItemType Directory `
    -Path $RuntimeDirectory `
    -Force | Out-Null

Get-ChildItem `
    -LiteralPath $PythonHome `
    -Force | ForEach-Object {

    Copy-Item `
        -LiteralPath $_.FullName `
        -Destination $RuntimeDirectory `
        -Recurse `
        -Force
}

$BundledPython = Join-Path `
    $RuntimeDirectory "python.exe"

if (-not (Test-Path $BundledPython)) {
    throw "Bundled Python executable is missing."
}

# Stage 3: Validate the relocated interpreter.

Write-Host "`n[3/6] Validating relocated interpreter"

& $BundledPython -E -s -B --version

Assert-Success "Bundled Python cannot start"

& $BundledPython -E -s -B -c `
    "import sys; print(sys.executable); print(sys.prefix)"

Assert-Success "Runtime prefix validation failed"

# Stage 4: Validate required modules.

Write-Host "`n[4/6] Checking required modules"

& $BundledPython -E -s -B -c `
    "import tkinter, sqlite3, pytest; print('Tkinter, SQLite and pytest available')"

Assert-Success "Required runtime modules are missing"

& $BundledPython -E -s -B -c `
    "import tkinter; t = tkinter.Tcl(); print('Tcl version:', t.eval('info patchlevel'))"

Assert-Success "Tcl initialization failed"

& $BundledPython -E -s -B -c `
    "import sqlite3; c = sqlite3.connect(':memory:'); print(c.execute('SELECT 1').fetchone()); c.close()"

Assert-Success "SQLite execution failed"

# Stage 5: Execute a sample generated project.

Write-Host "`n[5/6] Testing generated code execution"

$SmokeDirectory = Join-Path `
    ([System.IO.Path]::GetTempPath()) `
    ("agent_smoke_" + [guid]::NewGuid().ToString())

New-Item `
    -ItemType Directory `
    -Path $SmokeDirectory | Out-Null

try {

    @'
def add(a, b):
    return a + b

if __name__ == "__main__":
    print(add(2, 3))
'@ | Set-Content `
        -Path "$SmokeDirectory\calculator.py" `
        -Encoding utf8

    @'
from calculator import add

def test_add():
    assert add(2, 3) == 5
'@ | Set-Content `
        -Path "$SmokeDirectory\test_calculator.py" `
        -Encoding utf8

    Push-Location $SmokeDirectory

    try {

        & $BundledPython -E -s -B -u calculator.py

        Assert-Success "Generated code execution failed"

        $env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = "1"

        & $BundledPython -E -s -B -u `
            -m pytest . -q --tb=short

        Assert-Success "Bundled pytest execution failed"

    }
    finally {
        Pop-Location
    }

}
finally {

    Remove-Item `
        $SmokeDirectory `
        -Recurse `
        -Force
}

# Stage 6: Report runtime size.

Write-Host "`n[6/6] Calculating runtime size"

$RuntimeSize = (
    Get-ChildItem `
        $RuntimeDirectory `
        -Recurse `
        -File |
    Measure-Object `
        -Property Length `
        -Sum
).Sum

$RuntimeSizeMB = [math]::Round(
    $RuntimeSize / 1MB,
    2
)

Write-Host "`n========================================"
Write-Host "PYTHON RUNTIME BUNDLED SUCCESSFULLY"
Write-Host "========================================"

Write-Host "Runtime: $RuntimeDirectory"
Write-Host "Python: $BundledPython"
Write-Host "Runtime size: $RuntimeSizeMB MB"
Write-Host "Generated code execution: PASSED"
Write-Host "Automated test execution: PASSED"
