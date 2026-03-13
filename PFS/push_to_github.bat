@echo off
echo ========================================
echo GitHub Setup Script
echo AI Export Prediction System
echo ========================================
echo.

REM Check if git is installed
git --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Git is not installed!
    echo Please install Git from: https://git-scm.com/download/win
    pause
    exit /b 1
)

echo Git is installed. Proceeding...
echo.

REM Initialize git repository
echo Step 1: Initializing Git repository...
git init
if errorlevel 1 (
    echo Git repository already initialized or error occurred.
) else (
    echo Git repository initialized successfully!
)
echo.

REM Configure git user (if not already configured)
echo Step 2: Configuring Git user...
set /p USERNAME="Enter your GitHub username: "
set /p EMAIL="Enter your GitHub email: "

git config user.name "%USERNAME%"
git config user.email "%EMAIL%"
echo Git user configured!
echo.

REM Add all files
echo Step 3: Adding all files to Git...
git add .
echo Files added!
echo.

REM Create initial commit
echo Step 4: Creating initial commit...
git commit -m "Initial commit: AI-Powered Export Demand & Delivery Time Prediction System"
if errorlevel 1 (
    echo No changes to commit or error occurred.
) else (
    echo Initial commit created!
)
echo.

REM Get GitHub repository URL
echo Step 5: Setting up GitHub remote...
echo.
echo Please create a new repository on GitHub first:
echo 1. Go to https://github.com/new
echo 2. Create a new repository (DO NOT initialize with README)
echo 3. Copy the repository URL
echo.
set /p REPO_URL="Enter your GitHub repository URL (e.g., https://github.com/username/repo.git): "

git remote add origin %REPO_URL%
if errorlevel 1 (
    echo Remote already exists. Updating...
    git remote set-url origin %REPO_URL%
)
echo Remote configured!
echo.

REM Push to GitHub
echo Step 6: Pushing to GitHub...
echo.
echo You will be prompted for your GitHub credentials.
echo NOTE: Use Personal Access Token instead of password!
echo.
echo To create a token:
echo 1. Go to GitHub Settings ^> Developer settings ^> Personal access tokens
echo 2. Generate new token with 'repo' scope
echo 3. Copy and use it as your password
echo.
pause

git branch -M main
git push -u origin main

if errorlevel 1 (
    echo.
    echo ERROR: Push failed!
    echo.
    echo Common issues:
    echo 1. Authentication failed - Use Personal Access Token
    echo 2. Remote repository not empty - Force push with: git push -f origin main
    echo 3. Network issues - Check your internet connection
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================
echo SUCCESS! Project pushed to GitHub!
echo ========================================
echo.
echo Your repository is now available at:
echo %REPO_URL%
echo.
echo Next steps:
echo 1. Visit your repository on GitHub
echo 2. Add a description and topics
echo 3. Invite collaborators if needed
echo 4. Set up GitHub Pages (optional)
echo.
pause
