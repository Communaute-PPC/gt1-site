@echo off
chcp 65001 >nul
title Radar dobsolescence PPC - exemple
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py) || (set PY=python)
echo Exemple du thermostat connecte : scenario actuel puis scenario ameliore
echo.
%PY% radar.py PPC_Radar-obsolescence_Classeur_v1.2.xlsx --carte exemple_thermostat\etapes_par_composant.csv --scenario Actuel -o exemple_thermostat\actuel
%PY% radar.py PPC_Radar-obsolescence_Classeur_v1.2.xlsx --onglet "Nomenclature amelioree" --carte exemple_thermostat\etapes_par_composant.csv --scenario Ameliore -o exemple_thermostat\ameliore
start "" "exemple_thermostat\actuel\visualiseur.html"
start "" "exemple_thermostat\ameliore\visualiseur.html"
pause
