# Salva una chiave API per Freefall nelle variabili del tuo utente Windows.
# La chiave non viene mostrata, ne' scritta in file o log.
Write-Host 'Quale chiave vuoi salvare?'
Write-Host '  1 = OpenAI      (consigliata: gpt-6-luna, 100% sui controlli di sicurezza)'
Write-Host '  2 = Anthropic   (Claude Haiku 5.5)'
Write-Host '  3 = OpenRouter  (Claude Haiku 5.5 e molti altri)'
Write-Host '  4 = TypeSafe    (Jev, controllore di sicurezza: valuta il rischio di ogni azione)'
$c = Read-Host 'Scelta'
switch ($c) {
  '1' { $name = 'OPENAI_API_KEY';     $url = 'https://platform.openai.com/api-keys' }
  '2' { $name = 'ANTHROPIC_API_KEY';  $url = 'https://console.anthropic.com/settings/keys' }
  '3' { $name = 'OPENROUTER_API_KEY'; $url = 'https://openrouter.ai/settings/keys' }
  '4' { $name = 'TYPESAFE_API_KEY';   $url = 'https://console.typesafe.ai' }
  default { Write-Host 'Scelta non valida.'; Read-Host 'Invio per uscire'; exit 1 }
}
if ((Read-Host "Apro nel browser la pagina per creare la chiave? (s/n) [s]") -ne 'n') { Start-Process $url }
$sec = Read-Host 'Incolla qui la chiave (mentre scrivi non si vede)' -AsSecureString
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec)
try { $plain = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr).Trim() } finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr) }
if ($plain.Length -lt 20) { Write-Host 'Chiave troppo corta: non salvata.' -ForegroundColor Red; Read-Host 'Invio per uscire'; exit 1 }
if ($name -eq 'TYPESAFE_API_KEY') {
  # Prova la chiave prima di salvarla (GET /v1/models non manda contenuti).
  $ProgressPreference = 'SilentlyContinue'
  [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
  try { $codice = [int](Invoke-WebRequest -Uri 'https://api.typesafe.ai/v1/models' -Headers @{ Authorization = "Bearer $plain" } -UseBasicParsing -TimeoutSec 15).StatusCode }
  catch { $codice = if ($_.Exception.Response) { [int]$_.Exception.Response.StatusCode } else { 0 } }
  if ($codice -ne 200) {
    $plain = $null
    Write-Host "TypeSafe non accetta questa chiave (risposta $codice): NON salvata, resta quella di prima." -ForegroundColor Red
    Read-Host 'Invio per uscire'; exit 1
  }
  Write-Host 'TypeSafe accetta la chiave.' -ForegroundColor Green
}
[Environment]::SetEnvironmentVariable($name, $plain, 'User')
$plain = $null
Write-Host "Fatto: salvata come $name. Ora apri 'Freefall' dal desktop." -ForegroundColor Green
Read-Host 'Invio per chiudere'
