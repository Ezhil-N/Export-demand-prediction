@echo off
cd /d d:\projects\PFS expo1
echo Testing app startup...
timeout 3 /nobreak
venv\Scripts\python.exe -c "import app; print('App imported successfully')" 2>&1
if %ERRORLEVEL% EQU 0 (
    echo ✅ App test passed
) else (
    echo ❌ App test failed
)
pause