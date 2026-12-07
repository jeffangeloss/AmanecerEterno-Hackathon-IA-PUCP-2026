# lanzar_notebook_completo.ps1 : lanza desacoplado de SSH train\notebook_completo_run.cmd (submission_notebook.ipynb en MODO=completo)
# Uso (IA LAB): powershell -NoProfile -ExecutionPolicy Bypass -File train\lanzar_notebook_completo.ps1 [-Python C:\ruta\python.exe]
param([string]$Python = 'python')
$R = Split-Path -Parent $PSScriptRoot
$cmd = Join-Path $PSScriptRoot 'notebook_completo_run.cmd'
Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
    CommandLine = "cmd /c set `"AMANECER_PY=$Python`" && `"$cmd`""; CurrentDirectory = $R } | Select-Object ReturnValue, ProcessId
