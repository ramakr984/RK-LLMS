@echo off
title AI Nexus - Multi-LLM Hub
echo Starting AI Nexus...
echo.
echo Checking dependencies...
pip install -r requirements.txt
echo.
echo Launching Server...
start http://localhost:5000
python server.py
pause
