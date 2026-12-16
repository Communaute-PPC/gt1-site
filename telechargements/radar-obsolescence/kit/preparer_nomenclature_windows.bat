@echo off
chcp 65001 >nul
title Preparation de nomenclature PPC
rem Glisser un ou plusieurs exports sur ce fichier : nomenclature KiCad ou Altium, tableau SolidWorks ou Onshape,
rem SBOM CycloneDX ou SPDX (JSON), ou tout tableau CSV ou Excel. Prepare la nomenclature, lance le radar,
rem puis ouvre le tableau de bord (ACV, radar, enrichissement) dans le navigateur.
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py) || (set PY=python)
%PY% --version >nul 2>nul || (
  echo Python n est pas installe. Installez-le depuis https://www.python.org/downloads/ en cochant
  echo "Add python.exe to PATH", puis relancez.
  pause
  exit /b 1
)
%PY% -c "import openpyxl" 2>nul || %PY% -m pip install --quiet openpyxl
if "%~1"=="" (
  echo Glissez un ou plusieurs fichiers sur ce lanceur.
  echo Exemple fourni : dossier exemple_preparation_GW-1 (trois fichiers a glisser ensemble)
  pause
  exit /b 1
)
set "SORTIE=%~dp1resultats_preparation"
%PY% radar.py %* -o "%SORTIE%"
if not errorlevel 1 start "" "%SORTIE%\tableau_de_bord.html"
pause
