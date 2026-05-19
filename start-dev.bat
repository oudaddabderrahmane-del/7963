@echo off
cd /d "C:\Users\FATIMA AZZAHRAE\Desktop\7963\frontend"
start /B npx next dev > "%TEMP%\next-dev.log" 2>&1
echo Server starting on http://localhost:3000
echo Log: %TEMP%\next-dev.log
