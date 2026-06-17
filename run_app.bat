@echo off
title Antigravity CleanFlow Web UI
echo =======================================================
echo          STARTING ANTIGRACITY CLEANFLOW WEB SERVER
echo =======================================================
echo.
echo Launching local development server...
echo Access the application in your browser at:
echo http://127.0.0.1:5000/
echo.
echo Press Ctrl+C in this terminal window to stop the server.
echo.
python src/web_app.py
pause
