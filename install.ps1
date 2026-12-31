<#
.SYNOPSIS
  Installs claude-os on this Windows machine: links rules/skills/agents into ~/.claude,
  wires hooks into settings.json, installs every plugin in plugins.json, runs the doctor.

.USAGE
  Set-ExecutionPolicy -Scope Process Bypass
  .\install.ps1            # full install
  .\install.ps1 -SkipPlugins
  .\install.ps1 -Uninstall # removes links, hook wiring and added deny rules; leaves plugins alone

  Safe to re-run. Nothing is deleted except claude-os's own links and unchanged copies.
#>
[CmdletBinding()]
param(
  [switch]$SkipPlugins,
  [switch]$Uninstall
)
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"
$Root = (Resolve-Path $PSScriptRoot).Path
$RootFwd = $Root -replace '\\','/'
$ClaudeDir = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $HOME ".claude" }
$log = @()
function Step($m){ Write-Host "`n== $m" -ForegroundColor Cyan }
function Ok($m){ Write-Host "   OK  $m" -ForegroundColor Green }
function Warn($m){ Write-Host "   !!  $m" -ForegroundColor Yellow; $script:log += "WARN $m" }
function Fail($m){ Write-Host "   XX  $m" -ForegroundColor Red; $script:log += "FAIL $m" }

function Link-Item([string]$target, [string]$link) {
  # Directory -> junction (no admin needed). File -> hardlink, falling back to copy.
  if (Test-Path $link) {
    $item = Get-Item $link -Force
    if ($item.LinkType) { (Get-Item $link).Delete() } else { Warn "exists and is not a link, leaving alone: $link"; return }
  }
  if ((Get-Item $target).PSIsContainer) {
    New-Item -ItemType Junction -Path $link -Target $target | Out-Null
  } else {
    try { New-Item -ItemType HardLink -Path $link -Target $target | Out-Null }
    catch { Copy-Item $target $link; Warn "copied instead of linked (different drive?): $link" }
  }
  Ok "$link -> $target"
}
function Unlink-Item([string]$link, [string]$target) {
  if (-not (Test-Path $link)) { return }
  $i = Get-Item $link -Force
  # Link-Item copies files when it cannot hardlink; only an unchanged copy is safe to delete.
  $isCopy = -not $i.PSIsContainer -and (Get-FileHash $link).Hash -eq (Get-FileHash $target).Hash
  if ($i.LinkType -or $isCopy) { $i.Delete(); Ok "removed $link" }
  else { Warn "left in place, it differs from the claude-os version; delete it yourself if it is an old copy: $link" }
}

# ---------- 0. prerequisites ----------
Step "Prerequisites"
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { Fail "python not on PATH. Install Python 3.10+ (winget install Python.Python.3.12) and re-run."; exit 1 }
$pyv = (& python --version) 2>&1; Ok "python: $pyv"
$node = Get-Command node -ErrorAction SilentlyContinue
if ($node) { $nv = (& node --version); Ok "node: $nv"; if ([version]($nv.TrimStart('v')) -lt [version]"20.0.0") { Warn "Node < 20. Run: winget upgrade OpenJS.NodeJS.LTS  (fixes the PDF viewer crash too)" } }
else { Warn "node not on PATH. Run: winget install OpenJS.NodeJS.LTS" }
$claude = Get-Command claude -ErrorAction SilentlyContinue
if ($claude) { Ok "claude: $((& claude --version) 2>&1)" } else { Warn "claude CLI not on PATH; plugin installs will be skipped. Install Claude Code first." }
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Warn "git not on PATH (winget install Git.Git)" }
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { Warn "ffmpeg not on PATH (needed only for shorts-studio): winget install Gyan.FFmpeg" }
New-Item -ItemType Directory -Force -Path $ClaudeDir, "$ClaudeDir\skills", "$ClaudeDir\agents", "$ClaudeDir\rules" | Out-Null

if ($Uninstall) {
  Step "Uninstall"
  & python "$Root\scripts\merge_settings.py" $RootFwd --uninstall
  if ($LASTEXITCODE -ne 0) { Fail "settings step failed, so nothing was uninstalled. Fix the error above and re-run."; exit 1 }
  Get-ChildItem "$Root\skills" -Directory | ForEach-Object { Unlink-Item "$ClaudeDir\skills\$($_.Name)" $_.FullName }
  Get-ChildItem "$Root\agents" -File | ForEach-Object { Unlink-Item "$ClaudeDir\agents\$($_.Name)" $_.FullName }
  Get-ChildItem "$Root\rules" -File | ForEach-Object { Unlink-Item "$ClaudeDir\rules\claude-os-$($_.Name)" $_.FullName }
  $md = "$ClaudeDir\CLAUDE.md"
  if (Test-Path $md) { (Get-Content $md) | Where-Object { $_.Trim() -ne "@$RootFwd/CLAUDE.md" } | Set-Content $md; Ok "removed claude-os import from $md" }
  Write-Host "`nUninstalled. Plugins were left installed; remove with: claude plugin uninstall <name>" -ForegroundColor Cyan
  exit 0
}

# ---------- 1. hooks + env + deny rules (first: a damaged file must stop the install before anything is linked) ----------
Step "Wire hooks into settings.json"
& python "$Root\scripts\merge_settings.py" $RootFwd
if ($LASTEXITCODE -ne 0) { Fail "settings step failed, so nothing was installed. Fix the error above and re-run."; exit 1 }

# ---------- 2. link rules / skills / agents ----------
Step "Link skills, agents, rules into $ClaudeDir"
Get-ChildItem "$Root\skills" -Directory | ForEach-Object { Link-Item $_.FullName "$ClaudeDir\skills\$($_.Name)" }
Get-ChildItem "$Root\agents" -File     | ForEach-Object { Link-Item $_.FullName "$ClaudeDir\agents\$($_.Name)" }
Get-ChildItem "$Root\rules"  -File     | ForEach-Object { Link-Item $_.FullName "$ClaudeDir\rules\claude-os-$($_.Name)" }

# ---------- 3. user CLAUDE.md import ----------
Step "User-level CLAUDE.md"
$md = "$ClaudeDir\CLAUDE.md"
$importLine = "@$RootFwd/CLAUDE.md"
if (-not (Test-Path $md)) { Set-Content $md "# Personal instructions`n`n$importLine`n"; Ok "created $md with import" }
elseif ((Get-Content $md -Raw) -notmatch [regex]::Escape($importLine)) { Add-Content $md "`n$importLine`n"; Ok "appended import to $md" }
else { Ok "import already present" }

# ---------- 4. memory scaffold ----------
Step "Memory scaffold"
foreach ($d in "memory\audit","memory\state","memory\projects","memory\proposals") { New-Item -ItemType Directory -Force -Path "$Root\$d" | Out-Null }
if (-not (Test-Path "$Root\memory\lessons.md")) {
@"
# Lessons (claude-os)
Format: - <situation> -> <do this instead> (<date>, <project or general>) ×N

## Active
- about to state an API/flag/column you did not check -> run --help / read the DDL first, then quote it (2026-12-30, general) ×1
- "done" before tests re-ran -> re-run, paste real output, then say done (2026-12-30, general) ×1

## Archive
"@ | Set-Content "$Root\memory\lessons.md"; Ok "created memory/lessons.md"
}
if (-not (Test-Path "$Root\memory\creative-moves.md")) { "# Creative moves log`n" | Set-Content "$Root\memory\creative-moves.md" }

# ---------- 5. hook self-test ----------
Step "Hook self-test"
& python "$Root\tests\test_hooks.py" | Select-Object -Last 1
if ($LASTEXITCODE -ne 0) { Fail "hook tests failed; see output above" } else { Ok "hooks pass" }

# ---------- 6. plugins ----------
if (-not $SkipPlugins) {
  Step "Plugins (each one is a separate try; failures are reported, not fatal)"
  if (-not $claude) { Warn "skipping plugins: claude CLI missing" }
  else {
    $manifest = Get-Content "$Root\plugins.json" -Raw | ConvertFrom-Json
    # official marketplace may not be registered on a machine that never ran an interactive session
    try { & claude plugin marketplace add anthropics/claude-plugins-official 2>&1 | Out-Null } catch {}
    $ErrorActionPreference = "Continue"   # native tools write progress to stderr; that is not an error
    foreach ($p in $manifest.plugins) {
      Write-Host "-- $($p.id): $($p.role)"
      if ($p.interactive) { Write-Host "   >> this step asks questions in the terminal (Ctrl+A then Enter selects all)." -ForegroundColor Yellow }
      $global:LASTEXITCODE = 0
      try {
        if ($p.kind -eq "script") {
          if (-not $node) { Warn "$($p.id): needs node; skipped"; continue }
          if (Test-Path "$env:TEMP\shorts-studio") { Remove-Item "$env:TEMP\shorts-studio" -Recurse -Force }
        }
        if ($p.kind -eq "mcp" -and $p.install -match 'CONTEXT7_API_KEY' -and -not $env:CONTEXT7_API_KEY) {
          Warn "$($p.id): set CONTEXT7_API_KEY in your user environment (free key at context7.com), then re-run install.ps1. Skipped."; continue
        }
        if ($p.pre) { Invoke-Expression $p.pre 2>&1 | ForEach-Object { "      $_" } }
        if ($p.kind -eq "pip") {
          $scripts = (& python -c "import sysconfig;print(sysconfig.get_path('scripts', 'nt_user'))") 2>$null
          if ($scripts -and (Test-Path $scripts) -and ($env:Path -notlike "*$scripts*")) { $env:Path = "$env:Path;$scripts"; Warn "added $scripts to PATH for this session; add it permanently if 'scrapling' is not found later" }
          Invoke-Expression $p.install 2>&1 | Select-Object -Last 3 | ForEach-Object { "      $_" }
        } elseif ($p.kind -eq "script") {
          Invoke-Expression $p.install 2>&1 | Select-Object -Last 5 | ForEach-Object { "      $_" }
        } else {
          Invoke-Expression $p.install 2>&1 | ForEach-Object { "      $_" }
        }
        if ($LASTEXITCODE -and $LASTEXITCODE -ne 0) { throw "exit $LASTEXITCODE" }
        Ok "$($p.id)"
      } catch {
        if ("$_" -match 'already exists|already installed') { Ok "$($p.id) (already present)"; continue }
        if ($p.kind -eq "mcp") { & claude mcp get $p.id *> $null; if ($LASTEXITCODE -eq 0) { Ok "$($p.id) (already configured)"; continue } }
        if ($p.fallback) { Warn "$($p.id) failed ($_). Fallback: $($p.fallback)" }
        else { Warn "$($p.id) failed ($_). Install by hand: $($p.install)  (repo: $($p.repo))" }
      }
    }
  }
}

$ErrorActionPreference = "Stop"

# ---------- 7. doctor ----------
Step "Doctor"
& python "$Root\scripts\doctor.py"

Write-Host "`n== Done. Next:" -ForegroundColor Cyan
Write-Host "   1. Open a NEW Claude Code session (hooks and plugins load at start)."
Write-Host "   2. Run /setup-doctor, then /task <anything> to see the router work."
Write-Host "   3. Register your repos: /project-onboard <id> <path>."
if ($log.Count) { Write-Host "`nWarnings/failures:" -ForegroundColor Yellow; $log | ForEach-Object { "   $_" } }
