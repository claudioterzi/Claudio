# Freefall-Agisci - comando non interattivo per agenti (Codex, Claude Code, Raffaello) - Claude, 19/12/2026
# Esegue UN compito dentro UNA app (modalita' Private), con un cervello Freefall proprio e verificato,
# poi chiude tutto. Esempio:
#   powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\DELL\Freefall\Freefall-Agisci.ps1 -App CalculatorApp -Compito "calcola 12 per 7"
# -Modo background (agisce, predefinito) | dry-run (solo piano) | guide
# -Modello come Freefall.ps1: openai|openrouter|anthropic|omniroute|chatgpt|locale (vuoto = scelta automatica)
# -Decisore controllore di sicurezza: jev|gemini|openai|locale (vuoto = automatico, Jev se la chiave TypeSafe funziona)
# Codice di uscita: quello del client Freefall (0 = compito finito), 2 = errore di avvio.
param(
  [Parameter(Mandatory = $true)][string]$App,
  [Parameter(Mandatory = $true)][string]$Compito,
  [ValidateSet('background', 'dry-run', 'guide')][string]$Modo = 'background',
  [int]$Secondi = 300,
  [string]$Modello = '',
  [string]$Decisore = ''
)
$ErrorActionPreference = 'Continue'
$FF = 'C:\Users\DELL\Freefall\PFiles64\Freefall'
$Client = Join-Path $FF 'bin\freefall-windows.exe'
$Py = Join-Path $FF 'brain\python\python.exe'
foreach ($n in 'OPENAI_API_KEY', 'OPENROUTER_API_KEY', 'ANTHROPIC_API_KEY') {
  $v = [Environment]::GetEnvironmentVariable($n, 'User'); if ($v) { Set-Item "Env:$n" $v }
}
$omniKey = [Environment]::GetEnvironmentVariable('OMNIROUTE_API_KEY', 'User')
$omniOn = $omniKey -and (Get-NetTCPConnection -State Listen -LocalPort 20128 -ErrorAction SilentlyContinue)
$codex = Get-ChildItem "$env:LOCALAPPDATA\OpenAI\Codex\bin\*\codex.exe" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if (-not $Modello) {
  if ($env:OPENAI_API_KEY) { $Modello = 'openai' }
  elseif ($env:OPENROUTER_API_KEY) { $Modello = 'openrouter' }
  elseif ($env:ANTHROPIC_API_KEY) { $Modello = 'anthropic' }
  elseif ($omniOn) { $Modello = 'omniroute' }
  elseif ($codex) { $Modello = 'chatgpt' }
  else { $Modello = 'locale' }
}
switch ($Modello) {
  'openai'     { $provider = 'openai:gpt-6-luna' }
  'openrouter' { $provider = 'openrouter:anthropic/claude-haiku-5.5' }
  'anthropic'  { $provider = 'anthropic:claude-haiku-5-5' }
  'omniroute'  {
    if (-not $omniOn) { Write-Output 'errore: OmniRoute non e'' attivo sulla porta 20128 (o manca OMNIROUTE_API_KEY)'; exit 2 }
    $env:FREEFALL_OPENAI_COMPATIBLE_BASE_URL = 'http://127.0.0.1:20128/v1'; $env:OPENAI_COMPATIBLE_API_KEY = $omniKey
    $provider = 'openai-compatible:cinf/gemini-3.7-flash'
  }
  'chatgpt'    {
    if (-not $codex) { Write-Output 'errore: Codex CLI non trovata'; exit 2 }
    $provider = 'chatgpt:default'; $env:FREEFALL_CODEX_BIN = $codex.FullName
  }
  'locale'     { $provider = 'ollama:qwen3.5:4b' }
  default      { Write-Output "errore: modello sconosciuto '$Modello'"; exit 2 }
}
. (Join-Path $PSScriptRoot 'Freefall-Controllore.ps1')
$ctrl = Get-FreefallControllore $Decisore $Modello $omniOn $omniKey
if (-not $ctrl) { Write-Output "errore: controllore '$Decisore' non disponibile (manca la chiave o OmniRoute)"; exit 2 }
$decider = $ctrl.Spec
if ($ctrl.Nota) { Write-Output "nota: $($ctrl.Nota)" }
$env:FREEFALL_MAX_SECONDS = [string][Math]::Max(60, $Secondi - 10)
# Porta libera scelta dal sistema, cosi' piu' agenti possono lavorare insieme.
$Port = [int](& $Py -I -B -c "import socket; s=socket.socket(); s.bind(('127.0.0.1', 0)); print(s.getsockname()[1])").Trim()
$Brain = "ws://127.0.0.1:$Port/v1/session"
$env:FREEFALL_OWNER_TOKEN = (& $Py -I -B -c 'import secrets; print(secrets.token_hex(32))').Trim()
$env:FREEFALL_OWNER_BRAIN = $Brain
$log = Join-Path $env:TEMP "freefall-agisci-$Port.log"
$brainProc = Start-Process cmd.exe -ArgumentList '/c', "`"`"$FF\freefall-brain.cmd`" --provider $provider --decider $decider --port $Port --only-named-hosted > `"$log`" 2>&1`"" -WindowStyle Hidden -PassThru
$code = 2
try {
  $ok = $false
  for ($i = 0; $i -lt 60; $i++) {
    Start-Sleep 1
    if (Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue) { $ok = $true; break }
    if ($brainProc.HasExited) { break }
  }
  if (-not $ok) { Write-Output "errore: il cervello Freefall non si e' avviato. Ultime righe del suo registro:"; Get-Content $log -ErrorAction SilentlyContinue | Select-Object -Last 5; exit 2 }
  Write-Output "freefall-agisci: modello $Modello ($provider), controllore $($ctrl.Etichetta), app $App, modo $Modo"
  Get-Content $log -ErrorAction SilentlyContinue | Where-Object { $_ -match '^(brain listening|note:)' } | ForEach-Object { "cervello: $_" }
  & $Client --brain $Brain --private $App --mode $Modo --text $Compito --seconds $Secondi --yes 2>&1 | ForEach-Object { "$_" }
  $code = $LASTEXITCODE
} finally {
  Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue }
  if ($brainProc -and -not $brainProc.HasExited) { Stop-Process -Id $brainProc.Id -ErrorAction SilentlyContinue }
  Remove-Item $log -ErrorAction SilentlyContinue
}
Write-Output "freefall-agisci: fine (codice $code)"
exit $code
