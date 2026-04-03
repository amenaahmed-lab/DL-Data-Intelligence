@echo off
echo Creating scheduled task: FridayDecisionDigest
echo This will run every Friday at 6:00 PM.
echo.

schtasks /create ^
    /tn "FridayDecisionDigest" ^
    /tr "c:\Users\HP\Desktop\DL-Data-Intelligence\run_digest.bat" ^
    /sc weekly /d FRI /st 18:00 ^
    /rl HIGHEST ^
    /f

echo.
echo Task "FridayDecisionDigest" created successfully.
echo To verify: schtasks /query /tn "FridayDecisionDigest"
echo To run manually: schtasks /run /tn "FridayDecisionDigest"
pause
