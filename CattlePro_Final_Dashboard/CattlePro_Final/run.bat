@echo off
title CattlePro Advanced Farm Management
cd /d "%~dp0"
python main.py
if errorlevel 1 pause
