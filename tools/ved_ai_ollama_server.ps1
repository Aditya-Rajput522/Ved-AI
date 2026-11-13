param([ValidateSet('Start','Stop','Status')][string]$Action = 'Status')
$Root = Split-Path -Parent $PSScriptRoot
$Models = 'D:\Ved-AI\storage\ollama\models'
$HostValue = '127.0.0.1:11435'
$PidPath = Join-Path $Root 'logs\ved-ai-ollama.pid'
$Ollama = (Get-Command ollama.exe -ErrorAction Stop).Source
function Get-Server { if (-not (Test-Path $PidPath)) { return $null }; try { Get-Process -Id ([int](Get-Content $PidPath -Raw).Trim()) -ErrorAction Stop } catch { return $null } }
switch ($Action) {
  'Start' {
    if (Get-Server) { Write-Output 'RUNNING'; break }
    $env:OLLAMA_MODELS=$Models
    $env:OLLAMA_HOST=$HostValue
    $p=Start-Process -FilePath $Ollama -ArgumentList 'serve' -WindowStyle Hidden -PassThru
    New-Item -ItemType Directory -Path (Split-Path $PidPath) -Force | Out-Null
    Set-Content -LiteralPath $PidPath -Value $p.Id -NoNewline
    Write-Output "STARTED PID=$($p.Id)"
  }
  'Stop' {
    $p=Get-Server
    if (-not $p) { Remove-Item $PidPath -Force -ErrorAction SilentlyContinue; Write-Output 'STOPPED'; break }
    if ((ollama ps | Select-String -Pattern '\S').Count -gt 1) { throw 'Active Ollama model session; refusing stop.' }
    Stop-Process -Id $p.Id
    Remove-Item $PidPath -Force -ErrorAction SilentlyContinue
    Write-Output 'STOPPED'
  }
  'Status' { if (Get-Server) { Write-Output 'RUNNING' } else { Write-Output 'STOPPED' } }
}
