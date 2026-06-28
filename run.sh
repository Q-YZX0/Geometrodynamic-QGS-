#!/bin/bash

# Obtener la ruta del directorio del script
BASE_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$BASE_DIR"

echo "========================================================================="
echo "          INICIANDO ENTORNO VIRTUAL QGS (V2)"
echo "========================================================================="

# Verificar si existe la carpeta del entorno virtual venv
if [ ! -d "venv" ]; then
    echo "[*] No se detecto un entorno virtual. Creando venv en: $BASE_DIR/venv"
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "[!] Error: No se pudo crear el entorno virtual. Asegurate de tener python3-venv instalado."
        exit 1
    fi
    
    echo "[*] Activando entorno virtual e instalando dependencias..."
    source venv/bin/activate
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "[!] Error: Fallo la instalacion de dependencias."
        exit 1
    fi
    echo "[OK] Entorno virtual configurado correctamente."
else
    echo "[*] Activando entorno virtual existente..."
    source venv/bin/activate
fi

echo "========================================================================="
echo "Ejecutando panel de control QGS..."
python run_qgs.py

# Desactivar el entorno virtual al finalizar
deactivate
echo "========================================================================="
