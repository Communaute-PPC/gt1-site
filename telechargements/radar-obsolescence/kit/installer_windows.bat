@echo off
chcp 65001 >nul
title Radar dobsolescence PPC - installation
echo Installation des bibliotheques utiles au radar dobsolescence PPC
echo.
where py >nul 2>nul && (set PY=py) || (set PY=python)
%PY% --version >nul 2>nul
if errorlevel 1 (
  echo Python est introuvable. Installez Python 3.9 ou plus recent depuis https://www.python.org/downloads/
  echo en cochant la case "Add python.exe to PATH", puis relancez ce fichier.
  pause
  exit /b 1
)
%PY% --version
%PY% -m pip install --user --upgrade openpyxl truststore
echo.
echo Installation terminee. Etape suivante : lancer_exemple_windows.bat
pause
