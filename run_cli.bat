@echo off
title Antigravity CleanFlow CLI
echo =======================================================
echo          RUNNING ANTIGRAVITY CLEANFLOW CLI PIPELINE
echo =======================================================
echo.
python cli.py --input data/raw_sales_data.csv --output-dir output
echo.
echo Outputs saved to the 'output/' directory.
echo Double-click 'output/dashboard.html' to open the visual report.
echo.
pause
