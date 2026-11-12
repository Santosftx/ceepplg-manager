# Tracker PLG - Configuracao da tarefa agendada
# Executar somente pela implantacao autorizada da escola.

$nomeTarefa = "Tracker PLG Agent"
$executavel = "C:\Program Files (x86)\Tracker PLG\TrackerPLGAgent.exe"

if (-not (Test-Path $executavel)) {
    Write-Error "Executavel do Tracker PLG nao encontrado."
    exit 1
}

$argumentos = '-NoProfile -NonInteractive -Command "$env:TRACKER_AUTO=1; & ''C:\Program Files (x86)\Tracker PLG\TrackerPLGAgent.exe''"'
$acao = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $argumentos

$gatilho = New-ScheduledTaskTrigger -AtStartup
$gatilho.Delay = "PT30S"

$principal = New-ScheduledTaskPrincipal `
    -UserId "SYSTEM" `
    -LogonType ServiceAccount `
    -RunLevel Limited

$configuracoes = New-ScheduledTaskSettingsSet `
    -ExecutionTimeLimit (New-TimeSpan -Seconds 0) `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 1)

Register-ScheduledTask `
    -TaskName $nomeTarefa `
    -Action $acao `
    -Trigger $gatilho `
    -Principal $principal `
    -Settings $configuracoes `
    -Force