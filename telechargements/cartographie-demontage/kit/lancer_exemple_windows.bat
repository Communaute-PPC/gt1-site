@echo off
chcp 65001 >nul
title Cartographie de demontage PPC
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py) || (where python >nul 2>nul && (set PY=python) || (set PY=))
if "%PY%"=="" (
  echo Python n'est pas installe sur cet ordinateur.
  echo Installez-le depuis https://www.python.org/downloads/ en cochant "Add python.exe to PATH",
  echo puis relancez ce fichier. Le visualiseur de l'exemple reste consultable : exemple_lampe\visualiseur.html
  pause
  exit /b 1
)
%PY% -c "import openpyxl" 2>nul || %PY% -m pip install --user openpyxl
set CLASSEUR=%~1
if "%CLASSEUR%"=="" set CLASSEUR=PPC-GT1_Cartographie-demontage_Classeur_v2.1.xlsx
set SORTIE=%~dpn1_cartes
if "%~1"=="" set SORTIE=exemple_lampe
echo Classeur : %CLASSEUR%
echo Sortie   : %SORTIE%
echo.
%PY% carto_demontage.py "%CLASSEUR%" -o "%SORTIE%"
if errorlevel 1 ( echo. & echo La generation a echoue : lire le message ci-dessus. & pause & exit /b 1 )
start "" "%SORTIE%\visualiseur.html"
