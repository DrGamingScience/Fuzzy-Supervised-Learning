@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================================
echo   Khoi dong Ung dung Phan cum Mo Ban giam sat (Offline)
echo   Trinh duyet se tu mo tai http://127.0.0.1:8501
echo   Nhan Ctrl+C trong cua so nay de dung ung dung.
echo ============================================================
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
) else (
    python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
)
pause
