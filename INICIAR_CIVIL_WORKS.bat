@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ===============================================
echo      CIVIL WORKS ULTRA PRO - INICIADOR
echo ===============================================
where py >nul 2>nul
if %errorlevel%==0 (set PYTHON=py -3) else (set PYTHON=python)
if not exist .venv\Scripts\python.exe (
  echo [1/3] Preparando entorno virtual...
  %PYTHON% -m venv .venv
  if errorlevel 1 goto error
)
echo [2/3] Instalando / verificando dependencias...
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto error
echo [3/3] Iniciando Civil Works Ultra Pro...
.venv\Scripts\python.exe app.py
pause
exit /b 0
:error
echo.
echo No se pudo iniciar. Verifica que Python 3.10+ este instalado y que haya conexion para instalar dependencias.
pause
exit /b 1
