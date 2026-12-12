@echo off
REM Arranca el front-end demo de HORECA AI Service en http://127.0.0.1:5173
REM La API real se espera en http://127.0.0.1:8000 (si no esta, se usa el simulador).
cd /d "%~dp0"
python servidor.py %*
if errorlevel 1 py servidor.py %*
pause
