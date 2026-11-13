# Paste-safe NVIDIA NIM credential setup for Windows.
# The key is entered in a masked Windows dialog, never echoed by PowerShell,
# and stored in the current user's environment for Hermes child processes.
$ErrorActionPreference = 'Stop'

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$form = New-Object Windows.Forms.Form
$form.Text = 'Ved-AI NVIDIA NIM API key'
$form.Size = New-Object Drawing.Size(560, 150)
$form.StartPosition = 'CenterScreen'
$form.TopMost = $true

$label = New-Object Windows.Forms.Label
$label.Text = 'Paste the complete NVIDIA API key:'
$label.Location = New-Object Drawing.Point(12, 15)
$label.AutoSize = $true
$form.Controls.Add($label)

$input = New-Object Windows.Forms.TextBox
$input.Location = New-Object Drawing.Point(12, 42)
$input.Size = New-Object Drawing.Size(520, 24)
$input.UseSystemPasswordChar = $true
$form.Controls.Add($input)

$save = New-Object Windows.Forms.Button
$save.Text = 'Save for this Windows user'
$save.Location = New-Object Drawing.Point(12, 78)
$save.Size = New-Object Drawing.Size(190, 28)
$save.DialogResult = [Windows.Forms.DialogResult]::OK
$form.AcceptButton = $save
$form.Controls.Add($save)

$cancel = New-Object Windows.Forms.Button
$cancel.Text = 'Cancel'
$cancel.Location = New-Object Drawing.Point(212, 78)
$cancel.Size = New-Object Drawing.Size(90, 28)
$cancel.DialogResult = [Windows.Forms.DialogResult]::Cancel
$form.CancelButton = $cancel
$form.Controls.Add($cancel)

$form.Add_Shown({ $input.Select(); $input.Focus() })
$result = $form.ShowDialog()
$key = $input.Text.Trim()
$input.Clear()
$form.Dispose()

if ($result -ne [Windows.Forms.DialogResult]::OK) { exit 1 }
if ([string]::IsNullOrWhiteSpace($key) -or $key -match '\s') {
    throw 'The API key must be a single non-empty value without whitespace.'
}

[Environment]::SetEnvironmentVariable('NVIDIA_API_KEY', $key, 'User')
$env:NVIDIA_API_KEY = $key
$key = $null

$stored = [Environment]::GetEnvironmentVariable('NVIDIA_API_KEY', 'User')
if ([string]::IsNullOrWhiteSpace($stored)) { throw 'The user environment variable was not saved.' }
Write-Output 'NVIDIA_API_KEY saved for the current Windows user. Restart Hermes or Ved-AI to load it.'
