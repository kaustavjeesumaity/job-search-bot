@echo off
echo 🤖 Post Fetcher Bot - Windows Launcher
echo ======================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

REM Check if requirements are installed
echo 📦 Checking dependencies...
python -c "import requests" >nul 2>&1
if errorlevel 1 (
    echo 📥 Installing dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ Failed to install dependencies
        pause
        exit /b 1
    )
)

echo ✅ Dependencies OK

echo.
echo Choose an option:
echo 1. Run interactive bot (command line)
echo 2. Run web interface
echo 3. Run examples
echo 4. Search for specific keyword
echo 5. Exit
echo.

set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" (
    echo 🔍 Starting interactive bot...
    python post_bot.py
) else if "%choice%"=="2" (
    echo 🌐 Starting web interface...
    echo Visit http://localhost:5000 in your browser
    python enhanced_bot.py --web
) else if "%choice%"=="3" (
    echo 📚 Running examples...
    python examples.py
) else if "%choice%"=="4" (
    set /p keyword="Enter keyword to search: "
    echo 🔍 Searching for "%keyword%"...
    python enhanced_bot.py --keyword "%keyword%" --sources demo reddit hackernews
) else if "%choice%"=="5" (
    echo 👋 Goodbye!
    exit /b 0
) else (
    echo ❌ Invalid choice
)

echo.
pause