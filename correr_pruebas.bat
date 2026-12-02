@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Pruebas automatizadas - Selenium
if not exist venv\Scripts\python.exe (
    echo Preparando el entorno por primera vez...
    python -m venv venv
    venv\Scripts\python -m pip install -q -r requirements.txt
)
echo Ejecutando las pruebas con Selenium (modo demostracion, mas lento)...
echo.
set DEMO_PAUSA=0.7
venv\Scripts\python -m pytest
echo.
echo Abriendo el reporte HTML...
start "" "%~dp0reports\reporte.html"
pause
