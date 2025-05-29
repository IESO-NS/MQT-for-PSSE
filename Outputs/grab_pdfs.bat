@echo off
setlocal enabledelayedexpansion

set "DEST=_AllPDFs"
if not exist "%DEST%" mkdir "%DEST%"

REM Get the absolute path of the destination folder
set "DESTPATH=%CD%\%DEST%\"

for /R %%F in (*.pdf) do (
    REM Check if the file is already in the destination folder
    echo %%F | findstr /I /C:"\%DEST%\" >nul
    if errorlevel 1 (
        copy "%%F" "%DEST%\"
    )
)

echo All PDF files have been copied to "%DEST%".
pause
