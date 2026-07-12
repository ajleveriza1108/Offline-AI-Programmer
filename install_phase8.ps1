param(
    [string]$ProjectRoot = "D:\Dropbox\Python\Projects\Uncensored-Local-Programming"
)

$ErrorActionPreference = "Stop"

$sourceModule = Join-Path $PSScriptRoot "Skills\Developer Assistant"
$sourceLoader = Join-Path $PSScriptRoot "loader"
$project = [System.IO.Path]::GetFullPath($ProjectRoot)
$skillsRoot = Join-Path $project "Skills"
$destinationModule = Join-Path $skillsRoot "Developer Assistant"
$destinationLoader = Join-Path $project "loader"
$backupRoot = Join-Path $project ".phase-backups"
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$backup = Join-Path $backupRoot "phase8-$stamp"
$backupModule = Join-Path $backup "Developer Assistant"
$backupLoader = Join-Path $backup "loader"

$loaderFiles = @(
    "intent_classifier.py",
    "skill_ranker.py",
    "skill_router.py",
    "persona_loader.py",
    "workflow_loader.py",
    "prompt_builder.py"
)

function Restore-Phase8Backup {
    Write-Host ""
    Write-Host "Restoring the files from before Phase 8..." -ForegroundColor Yellow

    if (Test-Path $destinationModule) {
        Remove-Item $destinationModule -Recurse -Force
    }
    if (Test-Path $backupModule) {
        Copy-Item $backupModule $destinationModule -Recurse -Force
    }

    foreach ($name in $loaderFiles) {
        $target = Join-Path $destinationLoader $name
        $saved = Join-Path $backupLoader $name

        if (Test-Path $saved) {
            Copy-Item $saved $target -Force
        }
        elseif (Test-Path $target) {
            Remove-Item $target -Force
        }
    }

    Get-ChildItem $destinationLoader -Directory -Recurse -Filter "__pycache__" -ErrorAction SilentlyContinue |
        Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

    Write-Host "Restore completed from:" -ForegroundColor Yellow
    Write-Host "  $backup"
}

if (-not (Test-Path $project)) {
    throw "Project folder was not found: $project"
}
if (-not (Test-Path $skillsRoot)) {
    throw "Project Skills folder was not found: $skillsRoot"
}
if (-not (Test-Path $destinationLoader)) {
    throw "Project loader folder was not found: $destinationLoader"
}
if (-not (Test-Path (Join-Path $destinationLoader "skill_registry.py"))) {
    throw "The selected folder does not look like Offline AI Programmer: $project"
}
if (-not (Test-Path $sourceModule)) {
    throw "Phase 8 module source was not found: $sourceModule"
}

foreach ($name in $loaderFiles) {
    $sourceFile = Join-Path $sourceLoader $name
    if (-not (Test-Path $sourceFile)) {
        throw "Phase 8 loader source was not found: $sourceFile"
    }
}

New-Item -ItemType Directory -Path $backupLoader -Force | Out-Null

$gitignore = Join-Path $project ".gitignore"
$ignoreRules = @(
    ".phase-backups/",
    "Skills/Developer Assistant/Test/__pycache__/",
    "loader/__pycache__/"
)

if (-not (Test-Path $gitignore)) {
    Set-Content -Path $gitignore -Value "# Local generated and backup files"
}

foreach ($ignoreRule in $ignoreRules) {
    $hasRule = Select-String -Path $gitignore -SimpleMatch $ignoreRule -Quiet
    if (-not $hasRule) {
        Add-Content -Path $gitignore -Value $ignoreRule
        Write-Host "Added to .gitignore: $ignoreRule" -ForegroundColor Green
    }
}

Write-Host "Project:" -ForegroundColor Cyan
Write-Host "  $project"
Write-Host "Backup:" -ForegroundColor Cyan
Write-Host "  $backup"
Write-Host ""

try {
    if (Test-Path $destinationModule) {
        Copy-Item $destinationModule $backupModule -Recurse -Force
    }

    foreach ($name in $loaderFiles) {
        $target = Join-Path $destinationLoader $name
        if (Test-Path $target) {
            Copy-Item $target (Join-Path $backupLoader $name) -Force
        }
    }

    if (Test-Path $destinationModule) {
        Remove-Item $destinationModule -Recurse -Force
    }
    Copy-Item $sourceModule $destinationModule -Recurse -Force

    foreach ($name in $loaderFiles) {
        Copy-Item (Join-Path $sourceLoader $name) (Join-Path $destinationLoader $name) -Force
        Write-Host "Installed loader\$name" -ForegroundColor Green
    }

    Get-ChildItem $destinationLoader -Directory -Recurse -Filter "__pycache__" -ErrorAction SilentlyContinue |
        Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

    foreach ($name in $loaderFiles) {
        python -m py_compile (Join-Path $destinationLoader $name)
        if ($LASTEXITCODE -ne 0) {
            throw "Python syntax validation failed for loader\$name"
        }
    }

    python (Join-Path $destinationModule "Test\validate_phase8.py")
    if ($LASTEXITCODE -ne 0) {
        throw "Phase 8 validation failed."
    }
}
catch {
    $failure = $_
    Restore-Phase8Backup
    throw $failure
}

Write-Host ""
Write-Host "Git status:" -ForegroundColor Cyan
Set-Location $project
git status --short

Write-Host ""
Write-Host "Phase 8 installation and validation completed." -ForegroundColor Green
Write-Host "Backup retained at:" -ForegroundColor Yellow
Write-Host "  $backup"
