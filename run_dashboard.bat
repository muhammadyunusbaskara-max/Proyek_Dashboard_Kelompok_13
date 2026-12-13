@echo off
title Database Analytics Dashboard - Kelompok 13
cd /d "%~dp0CLASSICMODELS_PROJECT UAS BDS - Copy (2)\source_code"
if exist "%~dp0.venv\Scripts\python.exe" (
    "%~dp0.venv\Scripts\python.exe" -m streamlit run app.py
) else (
    python -m streamlit run app.py
)
pause