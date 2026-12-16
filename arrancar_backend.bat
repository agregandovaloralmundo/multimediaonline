@echo off
chcp 65001 >nul
title AVM_MultimediaOnline - Activador Rapido

echo [*] Activando AVM_MultimediaOnline en http://127.0.0.1:5000 ...
python "%~dp0avm_multimediaonline.py"
pause