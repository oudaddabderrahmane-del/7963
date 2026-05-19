@echo off
setlocal enabledelayedexpansion
for /f "tokens=1-2 delims=:." %%a in ("%TIME%") do set /a "h=%%a, m=%%b+1"
if %m% geq 60 set /a "h=h+1, m=m-60"
if %h% geq 24 set h=0
if %m% lss 10 set m=0%m%
if %h% lss 10 set h=0%h%
set TIME_FUTURE=%h%:%m%:00
echo Scheduling at %TIME_FUTURE%
schtasks /Create /SC ONCE /TN "NextDev7963" /TR "cmd.exe /c cd /d \"C:\Users\FATIMA AZZAHRAE\Desktop\7963\frontend\" && npx next dev" /ST %TIME_FUTURE% /F
schtasks /Run /TN "NextDev7963"
schtasks /Delete /TN "NextDev7963" /F
echo Server started on http://localhost:3000
