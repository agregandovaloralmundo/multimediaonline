@echo off
chcp 65001 >nul
title AVM_MultimediaOnline - Instalador y Activador

echo ====================================================
echo   AVM_MultimediaOnline - PREPARANDO ENTORNO LOCAL
echo ====================================================
echo.

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [!] Python no esta instalado en esta maquina.
    echo [*] Intentando instalar Python 3 con winget...
    winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
    echo.
    echo [!] Si acaba de instalarse Python, cierra esta ventana y abrela de nuevo
    echo     para que reconozca el comando "python".
    pause
    exit /b
)

echo [OK] Python detectado:
python --version
echo.

echo [*] Instalando / actualizando dependencias (flask, flask-cors, yt-dlp)...
python -m pip install --upgrade pip
python -m pip install flask flask-cors yt-dlp
if %errorlevel% neq 0 (
    echo [ERROR] Hubo un problema instalando los paquetes con pip.
    pause
    exit /b
)

echo.
echo [*] Activando AVM_MultimediaOnline en http://127.0.0.1:5000 ...
python "%~dp0avm_multimediaonline.py"
pause