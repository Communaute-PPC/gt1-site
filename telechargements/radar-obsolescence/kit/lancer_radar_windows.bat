@echo off
chcp 65001 >nul
title Radar dobsolescence PPC
rem Glisser un classeur (.xlsx) ou une nomenclature (.csv) sur ce fichier, ou double-cliquer pour choisir.
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py) || (set PY=python)
set "FICHIER=%~1"
if "%FICHIER%"=="" set /p "FICHIER=Chemin du classeur a analyser (glisser le fichier dans cette fenetre) : "
set "FICHIER=%FICHIER:"=%"
set "ONGLET="
set /p "ONGLET=Onglet a analyser (Entree = Nomenclature) : "
set "CARTE="
set /p "CARTE=Fichier etapes_par_composant.csv de la carte de demontage (Entree = aucun) : "
set "CARTE=%CARTE:"=%"
set "OPTS="
if not "%ONGLET%"=="" set OPTS=--onglet "%ONGLET%"
if not "%CARTE%"=="" set OPTS=%OPTS% --carte "%CARTE%"
for %%F in ("%FICHIER%") do set "SORTIE=%%~dpFresultats_%%~nF"
if not "%ONGLET%"=="" set "SORTIE=%SORTIE%_%ONGLET: =_%"
%PY% radar.py "%FICHIER%" %OPTS% -o "%SORTIE%"
if not errorlevel 1 start "" "%SORTIE%\visualiseur.html"
pause
