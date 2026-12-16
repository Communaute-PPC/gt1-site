@echo off
chcp 65001 >nul
title Radar dobsolescence PPC - verification des sources
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py) || (set PY=python)
%PY% radar.py --verifier-sources
pause
