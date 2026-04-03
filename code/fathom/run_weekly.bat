@echo off
C:\Python314\python.exe "C:\Users\HP\OneDrive\Desktop\DL-Data-Intelligence\code\fathom\fathom_actions.py" --weekly

:: Get today's date in YYYY-MM-DD format
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
set TODAY=%datetime:~0,4%-%datetime:~4,2%-%datetime:~6,2%

:: Open the results file in Cursor
"C:\Users\HP\AppData\Local\Programs\cursor\resources\app\bin\cursor.cmd" "C:\Users\HP\OneDrive\Desktop\DL-Data-Intelligence\results\%TODAY%-weekly.md"
