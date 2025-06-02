@echo off
setlocal enabledelayedexpansion

set "DEST=_AllOUTs"
if not exist "%DEST%" mkdir "%DEST%"

REM Get the absolute path of the destination folder
set "DESTPATH=%CD%\%DEST%\"

for /R %%F in (*.out) do (
    REM Check if the file is already in the destination folder
    echo %%F | findstr /I /C:"\%DEST%\" >nul
    if errorlevel 1 (
        copy "%%F" "%DEST%\"
    )
)

echo All OUT files have been copied to "%DEST%".
pause
