# Corre un guion de train\ con el entorno del paquete final y deja logs\<Nombre><Sufijo>.log/.err/.fin
# Uso: powershell -NoProfile -ExecutionPolicy Bypass -File train\lanzar.ps1 -Nombre exportar_final [-Extra "--gpu"] [-Sufijo _gpu]
# Rutas (parametro > variable de entorno > valor por defecto relativo al repo):
#   -Data   AMANECER_DATA  (<repo>\..\data)    carpeta con train.npz, test.npz, static.npz (data de la competencia)
#   -Work   AMANECER_WORK  (<repo>\..\work)    carpeta de trabajo con los *_test.npy de los envios
#   -Python AMANECER_PY    ('python' del PATH) interprete con numpy, pandas y torch
#   -Hilos  AMANECER_HILOS (6)                 hilos de OpenMP/BLAS
# En segundo plano: Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine='powershell -NoProfile -ExecutionPolicy Bypass -File <repo>\train\lanzar.ps1 -Nombre replay_envio7'}
param(
    [Parameter(Mandatory)][string]$Nombre, [string]$Extra = '', [string]$Sufijo = '',
    [string]$Data = $(if ($env:AMANECER_DATA) { $env:AMANECER_DATA } else { Join-Path (Split-Path -Parent $PSScriptRoot) '..\data' }),
    [string]$Work = $(if ($env:AMANECER_WORK) { $env:AMANECER_WORK } else { Join-Path (Split-Path -Parent $PSScriptRoot) '..\work' }),
    [string]$Python = $(if ($env:AMANECER_PY) { $env:AMANECER_PY } else { 'python' }),
    [int]$Hilos = $(if ($env:AMANECER_HILOS) { [int]$env:AMANECER_HILOS } else { 6 })
)
$R = Split-Path -Parent $PSScriptRoot
$env:DATA = $Data
$env:WORK = $Work
$env:REPO = $R
$env:MODELS = "$R\models\final"
$env:OMP_NUM_THREADS = "$Hilos"; $env:OPENBLAS_NUM_THREADS = "$Hilos"; $env:MKL_NUM_THREADS = "$Hilos"
Set-Location $R
New-Item -ItemType Directory -Force logs | Out-Null
$a = @('-I', '-u', '-X', 'utf8', "train\$Nombre.py") + @($Extra -split '\s+' | Where-Object { $_ })
$base = "logs\$Nombre$Sufijo"
Remove-Item "$base.fin" -ErrorAction SilentlyContinue
"INICIO $(Get-Date -Format s)" | Out-File -Encoding ascii "$base.inicio"
$p = Start-Process -FilePath $Python -ArgumentList $a -NoNewWindow -PassThru -RedirectStandardOutput "$base.log" -RedirectStandardError "$base.err"
$null = $p.Handle
$p.WaitForExit()
"FIN $($p.ExitCode) $(Get-Date -Format s)" | Out-File -Encoding ascii "$base.fin"
