param(
    [ValidateSet('Start','Stop','Restart','Status','EnableStartup','DisableStartup')]
    [string]$Action = 'Status'
)

$Root = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $Root '.venv\Scripts\python.exe'
$Service = Join-Path $Root 'tools\ved_ai_wake_service.py'
$PidPath = Join-Path $Root 'logs\ved-ai-wake.pid'
$StopPath = Join-Path $Root 'logs\ved-ai-wake.stop'
$TaskName = 'Ved-AI Wake Word'
$OllamaScript = Join-Path $Root 'tools\ved_ai_ollama_server.ps1'
$PowerShell = (Get-Command powershell.exe -ErrorAction Stop).Source
$StartupFolder = [Environment]::GetFolderPath('Startup')
$StartupShortcut = Join-Path $StartupFolder 'Ved-AI Wake Word.lnk'
$StartupArguments = "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Action Start"
$RunKey = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run'
$RunName = 'Ved-AI Wake Word'
$StartupCommand = "`"$PowerShell`" $StartupArguments"

function Get-ServiceProcess {
    if (-not (Test-Path -LiteralPath $PidPath)) { return $null }
    $pidValue = [int](Get-Content -LiteralPath $PidPath -Raw).Trim()
    try { return Get-Process -Id $pidValue -ErrorAction Stop } catch { return $null }
}

function Test-VedAiStartupShortcut {
    if (-not (Test-Path -LiteralPath $StartupShortcut -PathType Leaf)) { return $false }
    try {
        $shell = New-Object -ComObject WScript.Shell
        $shortcut = $shell.CreateShortcut($StartupShortcut)
        $target = [IO.Path]::GetFullPath($shortcut.TargetPath)
        $expected = [IO.Path]::GetFullPath($PowerShell)
        return $target -ieq $expected -and
            $shortcut.Arguments -like "*-File*`"$PSCommandPath`"*" -and
            $shortcut.Arguments -like '*-Action Start*'
    } catch { return $false }
}

function Remove-VedAiTask {
    try {
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction Stop | Out-Null
    } catch {
        & schtasks.exe /Delete /TN $TaskName /F *> $null
    }
}

function Test-VedAiTask {
    try {
        $task = Get-ScheduledTask -TaskName $TaskName -ErrorAction Stop
        $action = @($task.Actions) | Where-Object {
            ([IO.Path]::GetFullPath($_.Execute) -ieq [IO.Path]::GetFullPath($PowerShell)) -and
            $_.Arguments -like "*-File*`"$PSCommandPath`"*" -and
            $_.Arguments -like '*-Action Start*'
        }
        return $null -ne $action
    } catch { return $false }
}

function Test-VedAiRunEntry {
    try {
        $value = (Get-ItemProperty -Path $RunKey -Name $RunName -ErrorAction Stop).$RunName
        return [string]$value -eq $StartupCommand
    } catch { return $false }
}

function Enable-VedAiStartup {
    $taskRegistered = $false
    try {
        $action = New-ScheduledTaskAction -Execute $PowerShell -Argument $StartupArguments -ErrorAction Stop
        $trigger = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME" -ErrorAction Stop
        $principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Limited -ErrorAction Stop
        Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Principal $principal -Force -ErrorAction Stop | Out-Null
        $taskRegistered = Test-VedAiTask
    } catch { $taskRegistered = $false }

    if ($taskRegistered) {
        if (Test-Path -LiteralPath $StartupShortcut) { Remove-Item -LiteralPath $StartupShortcut -Force }
        Write-Output 'STARTUP_ENABLED METHOD=TASK'
        return
    }

    # Task Scheduler can be unavailable or deny registration in managed Windows
    # environments. A user's Startup folder is still least-privilege and does
    # not require changing any other startup entry.
    if (-not (Test-Path -LiteralPath $StartupFolder -PathType Container)) {
        New-Item -ItemType Directory -Path $StartupFolder -Force | Out-Null
    }
    try {
        $shell = New-Object -ComObject WScript.Shell
        $shortcut = $shell.CreateShortcut($StartupShortcut)
        $shortcut.TargetPath = $PowerShell
        $shortcut.Arguments = $StartupArguments
        $shortcut.WorkingDirectory = $Root
        $shortcut.Description = 'Ved-AI offline wake-word service'
        $shortcut.Save()
        if (Test-VedAiStartupShortcut) {
            Write-Output 'STARTUP_ENABLED METHOD=STARTUP_FOLDER'
            return
        }
    } catch { }

    # Last-resort current-user registration. This is still non-elevated and is
    # used only when the profile's Startup folder is ACL-blocked.
    try {
        if (-not (Test-Path -LiteralPath $RunKey)) { New-Item -Path $RunKey -Force | Out-Null }
        New-ItemProperty -Path $RunKey -Name $RunName -Value $StartupCommand -PropertyType String -Force -ErrorAction Stop | Out-Null
        if (Test-VedAiRunEntry) {
            Write-Output 'STARTUP_ENABLED METHOD=HKCU_RUN'
            return
        }
    } catch { }
    throw "Unable to register Ved-AI startup for the current user. Tried Scheduled Task, Startup folder, and HKCU Run."
}

switch ($Action) {
    'Start' {
        $existing = Get-ServiceProcess
        if ($existing) { Write-Output "RUNNING PID=$($existing.Id)"; break }
        Remove-Item -LiteralPath $StopPath -Force -ErrorAction SilentlyContinue
        if (-not (Test-Path -LiteralPath $Python)) { throw "Python environment not found: $Python" }
        & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $OllamaScript -Action Start | Out-Null
        $env:VED_AI_OLLAMA_HOST = 'http://127.0.0.1:11435'
        $proc = Start-Process -FilePath $Python -ArgumentList @($Service) -WorkingDirectory $Root -WindowStyle Hidden -PassThru
        New-Item -ItemType Directory -Path (Split-Path $PidPath) -Force | Out-Null
        Set-Content -LiteralPath $PidPath -Value $proc.Id -NoNewline
        Write-Output "STARTED PID=$($proc.Id)"
    }
    'Stop' {
        $proc = Get-ServiceProcess
        if (-not $proc) { Remove-Item -LiteralPath $PidPath -Force -ErrorAction SilentlyContinue; Write-Output 'STOPPED'; break }
        New-Item -ItemType Directory -Path (Split-Path $StopPath) -Force | Out-Null
        New-Item -ItemType File -Path $StopPath -Force | Out-Null
        if (-not $proc.WaitForExit(5000)) { throw "Service did not stop gracefully; PID $($proc.Id) remains active." }
        Remove-Item -LiteralPath $PidPath -Force -ErrorAction SilentlyContinue
        Write-Output 'STOPPED'
    }
    'Restart' { & $PSCommandPath -Action Stop; & $PSCommandPath -Action Start }
    'Status' {
        $proc = Get-ServiceProcess
        if ($proc) { Write-Output "RUNNING PID=$($proc.Id)" } else { Write-Output 'STOPPED' }
        if (Test-VedAiTask) { Write-Output 'STARTUP=TASK' }
        elseif (Test-VedAiStartupShortcut) { Write-Output 'STARTUP=STARTUP_FOLDER' }
        elseif (Test-VedAiRunEntry) { Write-Output 'STARTUP=HKCU_RUN' }
        else { Write-Output 'STARTUP=DISABLED' }
    }
    'EnableStartup' {
        Enable-VedAiStartup
    }
    'DisableStartup' {
        if (Test-VedAiTask) { Remove-VedAiTask }
        if (Test-VedAiStartupShortcut) { Remove-Item -LiteralPath $StartupShortcut -Force }
        if (Test-VedAiRunEntry) { Remove-ItemProperty -Path $RunKey -Name $RunName -ErrorAction Stop }
        Write-Output 'STARTUP_DISABLED'
    }
}
