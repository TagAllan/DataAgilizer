@echo off
echo ========================================
echo    Agilizador SQL - Iniciando...
echo ========================================
echo.

cd /d "%~dp0"

python run.py

if errorlevel 1 (
    echo.
    echo ========================================
    echo    ERRO ao executar o programa!
    echo ========================================
    echo.
    echo Verifique se:
    echo 1. Python esta instalado
    echo 2. As dependencias foram instaladas (pip install -r requisitos.txt)
    echo.
    pause
)


