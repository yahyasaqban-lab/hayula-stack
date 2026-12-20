# Hayula Stack One-Command Installer for Windows (PowerShell)
# Usage:
#   irm https://raw.githubusercontent.com/yahyasaqban-lab/hayula-stack/main/install.ps1 | iex

$ErrorActionPreference = 'Stop'

$StackHome = if ($env:HAYULA_STACK_HOME) { $env:HAYULA_STACK_HOME } else { Join-Path $HOME '.hayula-stack' }
$BinDir    = Join-Path $StackHome 'bin'
New-Item -ItemType Directory -Force -Path $StackHome, $BinDir | Out-Null

Write-Host '🐉 Hayula Stack — All-in-One Local AI Installer (Windows)' -ForegroundColor Cyan

# 1. Install Uta
Write-Host '1/4 · Installing Uta...'
irm https://raw.githubusercontent.com/yahyasaqban-lab/uta/main/install.ps1 | iex

# 2. Install Hayula Agents (with mcp extra so `uta integrate` works out of the box)
Write-Host '2/4 · Installing Hayula Agents...'
if (-not $env:HAYULA_EXTRAS) { $env:HAYULA_EXTRAS = 'mcp' }
irm https://raw.githubusercontent.com/yahyasaqban-lab/hayula-agents/main/install.ps1 | iex

# 3. Install hayula-stack CLI
Write-Host '3/4 · Installing hayula-stack orchestrator...'
$StackPy = Join-Path $StackHome 'stack.py'
foreach ($f in 'stack.py', 'policy.py') {
    Invoke-WebRequest -Uri "https://raw.githubusercontent.com/yahyasaqban-lab/hayula-stack/main/$f" -OutFile (Join-Path $StackHome $f) -UseBasicParsing
}

$Wrapper = Join-Path $BinDir 'hayula-stack.cmd'
Set-Content -Path $Wrapper -Value "@echo off`r`npython `"$StackPy`" %*"

$UserPath = [Environment]::GetEnvironmentVariable('Path', 'User')
if ($UserPath -notlike "*$BinDir*") {
    [Environment]::SetEnvironmentVariable('Path', "$BinDir;$UserPath", 'User')
    $env:Path = "$BinDir;$env:Path"
}

# 4. Zero-config auto-setup (Ollama + best model + Uta/Hayula integration + launch)
Write-Host '4/4 · Running zero-config auto-setup...'
if ($env:HAYULA_SKIP_AUTO -eq '1') {
    if (Get-Command uta -ErrorAction SilentlyContinue) { uta integrate }
    python $StackPy doctor
} else {
    python $StackPy auto
}

Write-Host '✅ Hayula Stack is ready! Just type: uta' -ForegroundColor Green
