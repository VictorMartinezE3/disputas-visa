$env:PYTHONPATH="."
$process = Start-Process -FilePath "D:\ProyectoFinal\.venv\Scripts\python.exe" -ArgumentList "D:\ProyectoFinal\run_mcp.py" -WorkingDirectory "D:\ProyectoFinal" -PassThru -WindowStyle Normal
Write-Host "MCP Server started with PID: $($process.Id)"
