@echo off
chcp 65001 >nul
title Radar dobsolescence PPC - cles des distributeurs
echo Les cles sont enregistrees comme variables denvironnement de votre compte Windows,
echo jamais dans le dossier du kit. Laisser vide et appuyer sur Entree pour ignorer une source.
echo Ne partagez jamais ces cles (courriel, classeur, depot de fichiers).
echo.
set "K="
set /p "K=Cle Mouser Search API : "
if not "%K%"=="" setx MOUSER_API_KEY "%K%" >nul && echo Mouser : cle enregistree.
set "K="
set /p "K=DigiKey Client ID : "
if not "%K%"=="" setx DIGIKEY_CLIENT_ID "%K%" >nul && echo DigiKey : Client ID enregistre.
set "K="
set /p "K=DigiKey Client Secret : "
if not "%K%"=="" setx DIGIKEY_CLIENT_SECRET "%K%" >nul && echo DigiKey : Client Secret enregistre.
set "K="
set /p "K=Cle Farnell (element14) Product Search API : "
if not "%K%"=="" setx FARNELL_API_KEY "%K%" >nul && echo Farnell : cle enregistree.
set "K="
echo.
echo Fermez cette fenetre puis lancez verifier_sources_windows.bat (une nouvelle fenetre est necessaire
echo pour que Windows prenne en compte les nouvelles variables).
pause
