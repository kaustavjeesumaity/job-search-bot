@echo off
echo 💼 Job Search Bot - LinkedIn Social Media Scraper
echo ================================================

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
python -c "import requests, json" >nul 2>&1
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
echo 🚀 Choose your job search method:
echo ================================
echo 1. 🌐 Web Interface (Recommended) - Professional job search portal
echo 2. 💻 Interactive CLI - Command line job search
echo 3. 🔍 Quick Search - Direct search with keyword
echo 4. 📚 View Examples - See usage examples
echo 5. 📄 Open Documentation - View README files
echo 6. ❌ Exit
echo.

set /p choice="Enter your choice (1-6): "

if "%choice%"=="1" (
    echo 🌐 Starting professional web interface...
    echo 📱 Opening browser to http://localhost:5000
    echo ⏹️  Press Ctrl+C to stop the server
    start http://localhost:5000
    python job_search_web.py
) else if "%choice%"=="2" (
    echo 💻 Starting interactive job search...
    echo 🔍 You can search for jobs by entering keywords
    python job_search_bot.py
) else if "%choice%"=="3" (
    set /p keyword="🔍 Enter job title/skills (e.g., 'python developer'): "
    set /p location="📍 Enter location (optional, press Enter for any): "
    echo.
    echo 🔍 Searching for "%keyword%" jobs...
    if "%location%"=="" (
        python -c "from job_search_bot import JobSearchBot; bot = JobSearchBot(); results = bot.search_jobs('%keyword%', limit=5); bot.print_jobs(results)"
    ) else (
        python -c "from job_search_bot import JobSearchBot; bot = JobSearchBot(); results = bot.search_jobs('%keyword%', '%location%', limit=5); bot.print_jobs(results)"
    )
) else if "%choice%"=="4" (
    echo 📚 Running job search examples...
    python -c "from job_search_bot import JobSearchBot; bot = JobSearchBot(); print('💼 Demo: Software Engineer Jobs'); results = bot.search_jobs('software engineer', 'remote', limit=3); bot.print_jobs(results); print('\n💼 Demo: Data Scientist Jobs'); results = bot.search_jobs('data scientist', 'San Francisco', limit=2); bot.print_jobs(results)"
) else if "%choice%"=="5" (
    echo 📄 Opening documentation...
    if exist "JOB_SEARCH_README.md" (
        start notepad "JOB_SEARCH_README.md"
    ) else (
        start notepad "README.md"
    )
    if exist "PROJECT_SUMMARY.md" (
        start notepad "PROJECT_SUMMARY.md"
    )
) else if "%choice%"=="6" (
    echo 👋 Good luck with your job search!
    exit /b 0
) else (
    echo ❌ Invalid choice. Please run the script again.
)

echo.
echo 💡 Tips for better job searches:
echo   • Use specific keywords like "python developer" or "data scientist"
echo   • Include location for targeted results: "remote", "San Francisco", etc.
echo   • Try the web interface for advanced filtering options
echo   • Save your search results for later reference
echo.
pause