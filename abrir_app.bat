@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Directorio de Contactos
if not exist venv\Scripts\python.exe (
    echo Preparando el entorno por primera vez...
    python -m venv venv
    venv\Scripts\python -m pip install -q -r requirements.txt
)
echo Iniciando la aplicacion en http://127.0.0.1:5000
echo Usuario: admin   Contrasena: Admin123
echo.
echo Para apagar la aplicacion cierra esta ventana o pulsa Ctrl + C.
start "" cmd /c "timeout /t 3 >nul & start http://127.0.0.1:5000"
venv\Scripts\python app\app.py
