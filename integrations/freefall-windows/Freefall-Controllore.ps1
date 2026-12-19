# Freefall-Controllore - sceglie il controllore di sicurezza (decider) di Freefall. Claude, 19/12/2026
# Caricato da Freefall.ps1 e Freefall-Agisci.ps1 con: . (Join-Path $PSScriptRoot 'Freefall-Controllore.ps1')
# Il controllore valuta il rischio di ogni azione prima che Freefall la esegua; se e' lento o non
# risponde, Freefall usa il controllo offline. Non sostituisce le conferme ne' il doppio Esc.
# -Decisore: '' = automatico | jev | gemini | openai | locale
# Automatico: Jev (TypeSafe) se la sua chiave funziona; altrimenti lo stesso servizio del modello
# che pianifica (OpenAI -> gpt-6-luna, OmniRoute -> Gemini), cosi' lo schermo non va a nessuno in piu';
# altrimenti il controllo offline.

function Test-ChiaveTypeSafe {
  # GET /v1/models non manda contenuti; il valore della chiave non viene mai stampato.
  $k = [Environment]::GetEnvironmentVariable('TYPESAFE_API_KEY', 'User')
  if (-not $k) { return 'assente' }
  $ProgressPreference = 'SilentlyContinue'
  [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
  try {
    $r = Invoke-WebRequest -Uri 'https://api.typesafe.ai/v1/models' -Headers @{ Authorization = "Bearer $k" } -UseBasicParsing -TimeoutSec 6
    if ([int]$r.StatusCode -eq 200) { return 'ok' }
    return "HTTP $([int]$r.StatusCode)"
  } catch {
    if ($_.Exception.Response) { return "HTTP $([int]$_.Exception.Response.StatusCode)" }
    return 'non raggiungibile'
  }
}

function Get-FreefallControllore([string]$Decisore, [string]$Modello, $OmniOn, [string]$OmniKey) {
  $jev = Test-ChiaveTypeSafe
  $nota = ''
  if ($jev -ne 'ok' -and $jev -ne 'assente') {
    $nota = "Jev non disponibile: TypeSafe rifiuta la chiave ($jev). Nuova chiave: icona 'Freefall - salva chiave API', scelta 4."
  }
  if (-not $Decisore) {
    if ($jev -eq 'ok') { $Decisore = 'jev' }
    elseif ($Modello -eq 'openai') { $Decisore = 'openai' }
    elseif ($Modello -eq 'omniroute' -and $OmniOn) { $Decisore = 'gemini' }
    else { $Decisore = 'locale' }
  }
  switch ($Decisore) {
    'jev' {
      $env:TYPESAFE_API_KEY = [Environment]::GetEnvironmentVariable('TYPESAFE_API_KEY', 'User')
      if (-not $env:TYPESAFE_API_KEY) { return $null }
      return @{ Spec = 'jev'; Etichetta = 'Jev di TypeSafe (riceve anche le schermate delle azioni da controllare)'; Nota = $nota }
    }
    'gemini' {
      if (-not $OmniOn) { return $null }
      $env:FREEFALL_OPENAI_COMPATIBLE_BASE_URL = 'http://127.0.0.1:20128/v1'; $env:OPENAI_COMPATIBLE_API_KEY = $OmniKey
      # Gemini via OmniRoute risponde in circa 5 s; Freefall di norma aspetta 2,5 s e poi usa il controllo offline.
      $env:FREEFALL_RISK_TIMEOUT_S = '8'
      return @{ Spec = 'structured:openai-compatible:cinf/gemini-3.7-flash'; Etichetta = 'Gemini 3.7 Flash via OmniRoute (Google)'; Nota = $nota }
    }
    'openai' {
      if (-not $env:OPENAI_API_KEY) { return $null }
      return @{ Spec = 'openai:gpt-6-luna'; Etichetta = 'OpenAI gpt-6-luna'; Nota = $nota }
    }
    'locale' { return @{ Spec = 'local'; Etichetta = 'controllo offline sul PC (regole fisse)'; Nota = $nota } }
  }
  return $null
}
