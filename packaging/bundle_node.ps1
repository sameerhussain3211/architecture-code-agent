$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Source = Split-Path -Parent (Get-Command node.exe -CommandType Application | Select-Object -First 1).Source
$Destination = Join-Path $ProjectRoot "dist\ArchitectureCodeAgent\runtime\node"
if (-not (Test-Path "$Source\node_modules\npm\bin\npm-cli.js")) { throw "npm missing from Node installation" }
if (Test-Path $Destination) { Remove-Item $Destination -Recurse -Force }
New-Item -ItemType Directory -Path $Destination -Force | Out-Null
Get-ChildItem -LiteralPath $Source -Force | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination $Destination -Recurse -Force
}
$Node = Join-Path $Destination "node.exe"
$Npm = Join-Path $Destination "node_modules\npm\bin\npm-cli.js"
$OldPath = $env:PATH
$Smoke = Join-Path ([System.IO.Path]::GetTempPath()) ("node_smoke_" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $Smoke | Out-Null
try {
    $env:PATH = "$Destination;$env:SystemRoot\System32;$env:SystemRoot"
    & $Node --version
    if ($LASTEXITCODE -ne 0) { throw "Bundled Node failed" }
    & $Node $Npm --version
    if ($LASTEXITCODE -ne 0) { throw "Bundled npm failed" }
    @'
const test = require('node:test');
const assert = require('node:assert/strict');
test('addition', () => assert.equal(2 + 3, 5));
'@ | Set-Content -Encoding utf8 (Join-Path $Smoke "smoke.test.cjs")
    & $Node --test (Join-Path $Smoke "smoke.test.cjs")
    if ($LASTEXITCODE -ne 0) { throw "Bundled Node test failed" }
} finally {
    $env:PATH = $OldPath
    Remove-Item -LiteralPath $Smoke -Recurse -Force
}
Write-Host "Node.js and npm runtime smoke tests passed."
