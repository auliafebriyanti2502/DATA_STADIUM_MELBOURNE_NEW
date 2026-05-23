@echo off
echo ============================================
echo   MelbStadiumGIS - Melbourne Stadium WebGIS
echo ============================================
echo Opening in Google Chrome...
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" "%~dp0index.html"
if errorlevel 1 (
    start "" "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" "%~dp0index.html"
)
if errorlevel 1 (
    start "" "%~dp0index.html"
)
echo Done!
