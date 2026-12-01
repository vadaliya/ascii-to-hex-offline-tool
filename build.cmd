@echo off
setlocal
cd /d "%~dp0"

echo ==================================================
echo   ASCII to Hex - Portable & Installer Build Script
echo ==================================================
echo.

echo [1/3] Building Portable Single-File Executable...
pyinstaller "ASCII to Hex.spec" --noconfirm
if errorlevel 1 (
    echo [ERROR] Portable build failed!
    pause
    exit /b 1
)
echo.

echo [2/3] Building Installer Bundle (onedir)...
pyinstaller "ASCII to Hex Installer.spec" --noconfirm
if errorlevel 1 (
    echo [ERROR] Installer bundle build failed!
    pause
    exit /b 1
)
echo.

if not exist "release_assets" mkdir "release_assets"
copy /Y "dist\ASCII to Hex.exe" "release_assets\ascii-to-hex-windows-x64-portable.exe" >nul

echo [3/3] Compiling Non-Admin Windows Installer (Inno Setup)...
set "ISCC_CMD="
where iscc >nul 2>nul && set "ISCC_CMD=iscc"
if not defined ISCC_CMD if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" set "ISCC_CMD=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if not defined ISCC_CMD if exist "C:\Program Files\Inno Setup 6\ISCC.exe" set "ISCC_CMD=C:\Program Files\Inno Setup 6\ISCC.exe"
if not defined ISCC_CMD if exist "%LocalAppData%\Programs\Inno Setup 6\ISCC.exe" set "ISCC_CMD=%LocalAppData%\Programs\Inno Setup 6\ISCC.exe"

if not defined ISCC_CMD (
    echo [WARNING] Inno Setup 6 (ISCC.exe^) not found. Skipping setup.exe creation.
    echo           Install with: winget install JRSoftware.InnoSetup --source winget --scope user
) else (
    "%ISCC_CMD%" installer.iss
    if errorlevel 1 (
        echo [ERROR] Installer compilation failed!
        pause
        exit /b 1
    )
)

echo.
echo ==================================================
echo   Build Complete! Output files in release_assets\:
echo ==================================================
dir /b "release_assets"
echo.
pause
