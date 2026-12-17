# Launch a dedicated Chrome that Claude can drive (Windows PowerShell).
# Lance un Chrome dédié que Claude peut piloter (Windows PowerShell).
#
# Usage:  .\launch_chrome.ps1 [-ProfileDir "$HOME\.youtube-channel\chrome-profile"]
#
# Then sign in to your YouTube channel yourself, in that window.
# The session stays in the profile folder: you only sign in once.
# Never give Claude your password or verification code.
param([string]$ProfileDir = "$HOME\.youtube-channel\chrome-profile")

$chrome = @(
  "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
  "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
  "$env:LocalAppData\Google\Chrome\Application\chrome.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if (-not $chrome) { throw "Chrome not found / Chrome introuvable" }
New-Item -ItemType Directory -Force $ProfileDir | Out-Null
Start-Process $chrome -ArgumentList "--remote-debugging-port=9222", "--user-data-dir=`"$ProfileDir`"", "https://studio.youtube.com"
