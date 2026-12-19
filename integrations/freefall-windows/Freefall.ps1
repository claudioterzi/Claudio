# Freefall - avvio semplice (preparato da Claude, 19/12/2026)
# Sceglie il modello: chiave OpenAI > OpenRouter > Anthropic > OmniRoute (Gemini) > abbonamento ChatGPT (Codex) > Ollama locale.
# Uso: Freefall.ps1 [-Modello openai|openrouter|anthropic|omniroute|chatgpt|locale] [-Decisore jev|gemini|openai|locale]
# Controllore di sicurezza: Jev (TypeSafe) se la sua chiave funziona, vedi Freefall-Controllore.ps1.
param([string]$Modello = '', [string]$Decisore = '')
$FF = 'C:\Users\DELL\Freefall\PFiles64\Freefall'
$Client = Join-Path $FF 'bin\freefall-windows.exe'
$Py = Join-Path $FF 'brain\python\python.exe'
$Port = 8799
$Brain = "ws://127.0.0.1:$Port/v1/session"
foreach ($n in 'OPENAI_API_KEY','OPENROUTER_API_KEY','ANTHROPIC_API_KEY') {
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
  'openai'     { $provider = 'openai:gpt-6-luna'; $label = 'OpenAI gpt-6-luna (chiave API)' }
  'openrouter' { $provider = 'openrouter:anthropic/claude-haiku-5.5'; $label = 'Claude Haiku 5.5 via OpenRouter (chiave API)' }
  'anthropic'  { $provider = 'anthropic:claude-haiku-5-5'; $label = 'Claude Haiku 5.5 (chiave Anthropic)' }
  'omniroute'  {
    if (-not $omniOn) { Write-Host 'OmniRoute non e'' attivo sulla porta 20128 (o manca OMNIROUTE_API_KEY).' -ForegroundColor Red; Read-Host 'Invio per uscire'; exit 1 }
    $env:FREEFALL_OPENAI_COMPATIBLE_BASE_URL = 'http://127.0.0.1:20128/v1'; $env:OPENAI_COMPATIBLE_API_KEY = $omniKey
    $provider = 'openai-compatible:cinf/gemini-3.7-flash'; $env:FREEFALL_MAX_SECONDS = '180'
    $label = 'Gemini 3.7 Flash via OmniRoute (lo schermo condiviso va a Google)'
  }
  'chatgpt'    { $provider = 'chatgpt:default'; $env:FREEFALL_CODEX_BIN = $codex.FullName; $label = 'il tuo abbonamento ChatGPT (Codex)' }
  default      { $provider = 'ollama:qwen3.5:4b'; $env:FREEFALL_MAX_SECONDS = '600'; $label = 'qwen3.5:4b sul PC (lento, nulla esce dal PC)' }
}
. (Join-Path $PSScriptRoot 'Freefall-Controllore.ps1')
$ctrl = Get-FreefallControllore $Decisore $Modello $omniOn $omniKey
if (-not $ctrl) { Write-Host "Controllore '$Decisore' non disponibile (manca la chiave o OmniRoute)." -ForegroundColor Red; Read-Host 'Invio per uscire'; exit 1 }
$decider = $ctrl.Spec
if ($ctrl.Nota) { Write-Host $ctrl.Nota -ForegroundColor Yellow }
if (Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue) {
  Write-Host "Sulla porta $Port c'e' gia' un cervello Freefall: chiudilo (finestra 'Freefall brain') e riprova." -ForegroundColor Yellow
  Read-Host 'Invio per uscire'; exit 1
}
$env:FREEFALL_OWNER_TOKEN = (& $Py -I -B -c 'import secrets; print(secrets.token_hex(32))').Trim()
$env:FREEFALL_OWNER_BRAIN = $Brain
Write-Host "Avvio il cervello di Freefall con: $label ..." -ForegroundColor Cyan
$brainProc = Start-Process cmd.exe -ArgumentList '/c', "title Freefall brain && `"$FF\freefall-brain.cmd`" --provider $provider --decider $decider --port $Port --only-named-hosted" -WindowStyle Minimized -PassThru
$ok = $false
for ($i = 0; $i -lt 60; $i++) { Start-Sleep 1; if (Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue) { $ok = $true; break } }
if (-not $ok) { Write-Host "Il cervello non risponde: apri la finestra 'Freefall brain' sulla barra per vedere perche'." -ForegroundColor Red; Read-Host 'Invio per uscire'; exit 1 }
Write-Host ''
Write-Host "Freefall e' pronto ($label)." -ForegroundColor Green
Write-Host "Controllore di sicurezza: $($ctrl.Etichetta)."
Write-Host 'Esc due volte ferma tutto. Le azioni irreversibili (inviare, cancellare, pagare, password) chiedono conferma.'
while ($true) {
  Write-Host ''
  $app = Read-Host "App su cui lavorare (es. chrome, msedge, Notepad, CalculatorApp). Invio = guarda tutto lo schermo senza agire. 'esci' per chiudere"
  if ($app -eq 'esci') { break }
  $task = Read-Host 'Cosa devo fare?'
  if (-not $task) { continue }
  if ($app) {
    $m = Read-Host "1 = agisci davvero dentro $app   2 = mostra solo cosa faresti   [1]"
    $mode = if ($m -eq '2') { 'dry-run' } else { 'background' }
    & $Client --brain $Brain --private $app --mode $mode --text $task --seconds 300
  } else {
    & $Client --brain $Brain --mode dry-run --text $task --seconds 300
  }
}
$c = Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue
if ($c) { Stop-Process -Id $c.OwningProcess -ErrorAction SilentlyContinue }
if ($brainProc -and -not $brainProc.HasExited) { Stop-Process -Id $brainProc.Id -ErrorAction SilentlyContinue }
