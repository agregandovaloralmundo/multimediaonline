@echo off
chcp 65001 >nul
title AVM_MultimediaOnline - Activador Rapido

set "DEST_DIR=C:\AVM_MultimediaOnline"

echo [*] Activando AVM_MultimediaOnline en http://127.0.0.1:5000 ...
python "%DEST_DIR%\avm_multimediaonline.py"
pause