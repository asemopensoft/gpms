<#
.SYNOPSIS
    One-way Drop-In Sync Script: GPMS (Single Source of Truth) -> UMS Backend + ums_system_frontend.
.DESCRIPTION
    Copies ONLY GPMS-owned files from gpms-backend/ and gpms-frontend/ into the local UMS workspace.
    Never modifies any other UMS subsystem, OpenSoftCoreV41, or shared-project-v4.
    Always edit GPMS code inside gpms-backend/ or gpms-frontend/ and re-run this script.
#>
[CmdletBinding()]
param(
    [string]$RootDir = ""
)

$ErrorActionPreference = "Stop"

if ([string]::IsNullOrWhiteSpace($RootDir)) {
    $RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
}

# Resolve UMS backend directory safely on both PowerShell 5.1 (ANSI) and PowerShell 7 (UTF-8)
$UmsBackendDirName = -join ([char[]]@(0x0646, 0x0638, 0x0627, 0x0645, 0x0020, 0x0627, 0x0644, 0x062C, 0x0627, 0x0645, 0x0639, 0x0627, 0x062A))
$UmsBackendRoot = Join-Path $RootDir $UmsBackendDirName
if (-not (Test-Path $UmsBackendRoot)) {
    throw "UMS backend directory not found at: $UmsBackendRoot"
}

$GpmsBackendSrc  = Join-Path $RootDir "gpms-backend\gpms"
$UmsBackendDst   = Join-Path $UmsBackendRoot "gpms"

$GpmsFrontendSrc = Join-Path $RootDir "gpms-frontend\src"
$UmsFrontendDst  = Join-Path $RootDir "ums_system_frontend\src"

function Invoke-RobocopyMirror {
    param(
        [string]$Source,
        [string]$Dest,
        [string[]]$ExcludeDirs = @("__pycache__")
    )
    if (-not (Test-Path $Source)) {
        throw "Source directory not found: $Source"
    }
    New-Item -ItemType Directory -Force -Path $Dest | Out-Null
    $rcArgs = @($Source, $Dest, "/MIR", "/NFL", "/NDL", "/NJH", "/NJS", "/NP", "/XF", "*.pyc")
    if ($ExcludeDirs.Count -gt 0) {
        $rcArgs += "/XD"
        $rcArgs += $ExcludeDirs
    }
    & robocopy @rcArgs | Out-Null
    if ($LASTEXITCODE -ge 8) {
        throw "robocopy failed ($LASTEXITCODE): $Source -> $Dest"
    }
}

Write-Host "==> [1/2] Syncing GPMS Backend app -> UMS Backend\gpms" -ForegroundColor Cyan
Invoke-RobocopyMirror -Source $GpmsBackendSrc -Dest $UmsBackendDst

Write-Host "==> [2/2] Syncing GPMS Frontend owned modules -> ums_system_frontend\src" -ForegroundColor Cyan
Invoke-RobocopyMirror -Source (Join-Path $GpmsFrontendSrc "pages\GPMS") -Dest (Join-Path $UmsFrontendDst "pages\GPMS")
Invoke-RobocopyMirror -Source (Join-Path $GpmsFrontendSrc "components\gpms") -Dest (Join-Path $UmsFrontendDst "components\gpms")

New-Item -ItemType Directory -Force -Path (Join-Path $UmsFrontendDst "styles\components") | Out-Null
Copy-Item -Force (Join-Path $GpmsFrontendSrc "styles\components\gpms.css") (Join-Path $UmsFrontendDst "styles\components\gpms.css")

foreach ($utilFile in @("gpmsI18n.js", "gpmsStatus.js", "DataAutoListGPMS.js")) {
    Copy-Item -Force (Join-Path $GpmsFrontendSrc "utils\$utilFile") (Join-Path $UmsFrontendDst "utils\$utilFile")
}

foreach ($localeFile in @("ar_gpms.json", "en_gpms.json")) {
    Copy-Item -Force (Join-Path $GpmsFrontendSrc "locales\$localeFile") (Join-Path $UmsFrontendDst "locales\$localeFile")
}

Write-Host "OK: GPMS synced cleanly into UMS (zero edits to other UMS apps or Core)." -ForegroundColor Green
