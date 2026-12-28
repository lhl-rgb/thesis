param(
    [string]$Message = ""
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $RepoRoot

$stamp = Get-Date -Format "yyyy-MM-dd_HHmmss"
if ([string]::IsNullOrWhiteSpace($Message)) {
    $Message = "backup: thesis snapshot $stamp"
}

$docxName = "对海监视雷达回波模拟器的设计与实现.docx"
$docxPath = Join-Path $RepoRoot $docxName
$backupDir = Join-Path $RepoRoot "backups"
if (-not (Test-Path -LiteralPath $backupDir)) {
    New-Item -ItemType Directory -Path $backupDir | Out-Null
}

# 1. Check whether Word currently holds an exclusive lock on the main .docx
$docxReadable = $true
try {
    $fs = [System.IO.File]::Open($docxPath, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
    $fs.Close()
} catch {
    $docxReadable = $false
}

if ($docxReadable) {
    $dst = Join-Path $backupDir ("对海监视雷达回波模拟器的设计与实现_" + $stamp + ".docx")
    Copy-Item -LiteralPath $docxPath -Destination $dst -Force
    Write-Host "[OK] Saved dated Word snapshot: $dst"
} else {
    Write-Warning "[WARN] $docxName is currently locked by Word; skipping dated copy & staging for .docx (close Word and re-run to include it)."
}

# 2. Stage & commit in local Git repo
git add -A -- ":!$docxName"
if ($docxReadable) {
    git add -- $docxName
}

$staged = git diff --cached --name-only
if ([string]::IsNullOrWhiteSpace(($staged -join ""))) {
    Write-Host "[INFO] No new changes to commit in Git."
} else {
    git commit -m $Message
    Write-Host "[OK] Git commit created: $Message"
}

# 3. Push to remote origin if configured
$originUrl = git remote get-url origin 2>$null
if (-not [string]::IsNullOrWhiteSpace($originUrl)) {
    $env:GIT_TERMINAL_PROMPT = "0"
    git push -u origin main
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] Pushed to remote: $originUrl"
    } else {
        Write-Warning "[WARN] Local Git commit succeeded, but push to $originUrl failed (check network/auth and run 'git push' later)."
    }
}

git status -s
