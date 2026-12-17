@echo off
chcp 65001 >nul
title AVM_MultimediaOnline - Organizador, Instalador y Activador

set "DEST_DIR=C:\AVM_MultimediaOnline"
set "DL_DIR=%USERPROFILE%\Downloads"

echo ====================================================
echo   AVM_MultimediaOnline - PREPARANDO CARPETA Y ENTORNO
echo ====================================================
echo.

if not exist "%DEST_DIR%" (
    echo [*] Creando carpeta %DEST_DIR% ...
    mkdir "%DEST_DIR%"
)

for %%F in (avm_multimediaonline.py instalar_y_arrancar.bat arrancar_backend.bat) do (
    if exist "%DL_DIR%\%%F" (
        copy /Y "%DL_DIR%\%%F" "%DEST_DIR%\%%F" >nul
        echo [OK] Copiado %%F desde Descargas hacia %DEST_DIR%
    )
)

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

if not exist "%DEST_DIR%\avm_multimediaonline.py" (
    echo [ERROR] No se encontro avm_multimediaonline.py en %DEST_DIR%.
    echo         Asegurate de descargarlo desde la pagina y guardarlo en %DEST_DIR%.
    pause
    exit /b
)

echo.
echo [*] Activando AVM_MultimediaOnline en http://127.0.0.1:5000 ...
python "%DEST_DIR%\avm_multimediaonline.py"
pause