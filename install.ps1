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

# 2. Install Hayula Agents
Write-Host '2/4 · Installing Hayula Agents...'
irm https://raw.githubusercontent.com/yahyasaqban-lab/hayula-agents/main/install.ps1 | iex

# 3. Install hayula-stack CLI
Write-Host '3/4 · Installing hayula-stack orchestrator...'
$StackPy = Join-Path $StackHome 'stack.py'
Invoke-WebRequest -Uri 'https://raw.githubusercontent.com/yahyasaqban-lab/hayula-stack/main/stack.py' -OutFile $StackPy -UseBasicParsing

$Wrapper = Join-Path $BinDir 'hayula-stack.cmd'
Set-Content -Path $Wrapper -Value "@echo off`r`npython `"$StackPy`" %*"

$UserPath = [Environment]::GetEnvironmentVariable('Path', 'User')
if ($UserPath -notlike "*$BinDir*") {
    [Environment]::SetEnvironmentVariable('Path', "$BinDir;$UserPath", 'User')
    $env:Path = "$BinDir;$env:Path"
}

# 4. Integrate Uta MCP into Hayula Agents
Write-Host '4/4 · Integrating Uta ↔ Hayula Agents...'
if (Get-Command uta -ErrorAction SilentlyContinue) {
    uta integrate
}

Write-Host '✅ Hayula Stack installed!' -ForegroundColor Green
python $StackPy doctor
