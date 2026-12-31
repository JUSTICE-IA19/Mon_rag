@echo off
cd /d "C:\Users\DELL\Documents\projet_ia"
call .venv\Scripts\activate
streamlit run scripts\app_rag.py
pause