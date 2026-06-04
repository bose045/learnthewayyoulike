param(
    [string]$HostName = "127.0.0.1",
    [int]$Port = 8765
)

Set-Location (Split-Path -Parent $PSScriptRoot)
python -m ltwyl.cli serve --host $HostName --port $Port
