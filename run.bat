@echo off
setlocal enabledelayedexpansion

:: Guardar el directorio actual y cambiar al directorio del script
set "BASE_DIR=%~dp0"
cd /d "%BASE_DIR%"

echo =========================================================================
echo          INICIANDO ENTORNO VIRTUAL QGS (V2)
echo =========================================================================

:: Verificar si existe la carpeta del entorno virtual venv sin usar bloques parentizados
if exist "venv" goto ACTIVATE_VENV

echo [*] No se detecto un entorno virtual. Creando venv...
python -m venv venv
if %errorlevel% neq 0 (
    echo [!] Error: No se pudo crear el entorno virtual. Asegurate de tener Python instalado.
    pause
    exit /b 1
)

echo [*] Activando entorno virtual e instalando dependencias...
call venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [!] Error: Fallo la instalacion de dependencias.
    pause
    exit /b 1
)
echo [OK] Entorno virtual configurado correctamente.
goto RUN_APP

:ACTIVATE_VENV
echo [*] Activando entorno virtual existente...
call venv\Scripts\activate

:RUN_APP
echo =========================================================================
echo Ejecutando panel de control QGS...
python run_qgs.py

:: Desactivar el entorno virtual al finalizar
call deactivate
echo =========================================================================
pause
