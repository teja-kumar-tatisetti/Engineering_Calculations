@echo off
echo ========================================
echo Pushing to GitHub Repository
echo ========================================
echo.

REM Initialize git repository if not already initialized
if not exist .git (
    echo Initializing Git repository...
    git init
    echo.
)

REM Add remote if not already added
git remote get-url origin >nul 2>&1
if errorlevel 1 (
    echo Adding remote repository...
    git remote add origin https://github.com/teja-kumar-tatisetti/Engineering_Calculations.git
    echo.
) else (
    echo Remote already exists, updating URL...
    git remote set-url origin https://github.com/teja-kumar-tatisetti/Engineering_Calculations.git
    echo.
)

REM Create .gitignore if it doesn't exist
if not exist .gitignore (
    echo Creating .gitignore...
    (
        echo __pycache__/
        echo *.py[cod]
        echo *$py.class
        echo *.so
        echo .Python
        echo env/
        echo venv/
        echo ENV/
        echo .vscode/
        echo .pytest_cache/
        echo *.log
        echo logs/*.log
        echo *.txt
        echo *.pdf
        echo *.png
        echo !pythagoras_logo.png
        echo !pythagoras_icon.png
    ) > .gitignore
    echo.
)

REM Stage all files
echo Staging files...
git add .
echo.

REM Commit
echo Committing changes...
git commit -m "Initial commit: Pythagoras Professional - API 579-1 Plate Crack SIF Calculator"
echo.

REM Push to main branch
echo Pushing to GitHub...
git branch -M main
git push -u origin main
echo.

echo ========================================
echo Done! Check https://github.com/teja-kumar-tatisetti/Engineering_Calculations
echo ========================================
pause
