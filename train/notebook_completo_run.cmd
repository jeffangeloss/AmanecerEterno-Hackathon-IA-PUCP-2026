@echo off
rem notebook_completo_run.cmd: corre train\submission_notebook.ipynb con MODO=completo (entrena todo desde data\ y escribe train\submission_completo.csv).
rem Lo lanza train\lanzar_notebook_completo.ps1 desacoplado de SSH. Progreso en logs\notebook_completo.log y logs\entrenar\*.log;
rem logs\notebook_completo.fin aparece al terminar (con el codigo de salida de nbconvert).
rem Variables opcionales antes de lanzar: AMANECER_PY (python con torch), AMANECER_SEMILLAS, AMANECER_PROCESOS, AMANECER_EPOCAS_MAX.
cd /d %~dp0
if "%AMANECER_PY%"=="" set AMANECER_PY=python
if not exist ..\logs mkdir ..\logs
set AMANECER_MODO=completo
set AMANECER_SALIDA=submission_completo.csv
"%AMANECER_PY%" -m jupyter nbconvert --to notebook --execute submission_notebook.ipynb --output ..\logs\notebook_final_completo_ejecutado.ipynb --ExecutePreprocessor.timeout=-1 > ..\logs\nbconvert_completo.out 2>&1
echo FIN %ERRORLEVEL% > ..\logs\notebook_completo.fin
