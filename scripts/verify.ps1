#!/usr/bin/env pwsh
# Single verification entry point (Windows): same checks as verify.sh.
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

# Prefer a real Python 3. On Windows, `python3` may be the Microsoft Store
# stub (exits 9009), so probe candidates and check the version banner.
$py = $null
foreach ($cand in @("python", "python3", "py")) {
    $cmd = Get-Command $cand -ErrorAction SilentlyContinue
    if (-not $cmd) { continue }
    $ver = & $cmd.Source --version 2>&1
    if ($LASTEXITCODE -eq 0 -and "$ver" -match "^Python 3\.") { $py = $cmd.Source; break }
}
if (-not $py) {
    Write-Host "verify: FAIL - no working Python 3.10+ found (python/python3/py all probed)"
    exit 1
}
& $py scripts/harness_checks.py verify @args
exit $LASTEXITCODE
