# PUSH TO GITHUB - COMPLETE GUIDE

## ⚠️ IMPORTANT: Git is not installed on your system

### Step 1: Install Git

1. Download Git for Windows from: https://git-scm.com/download/win
2. Run the installer
3. Use default settings (just keep clicking "Next")
4. Restart your command prompt after installation

### Step 2: Verify Git Installation

Open Command Prompt and run:
```bash
git --version
```

You should see something like: `git version 2.x.x`

---

## Step 3: Push Your Project to GitHub

### Option A: Using the Automated Script (EASIEST)

1. Double-click `push_to_github.bat` in your project folder
2. Follow the prompts
3. Done!

### Option B: Manual Commands (RECOMMENDED)

Open Command Prompt in your project folder and run these commands ONE BY ONE:

#### 1. Navigate to project folder
```bash
cd "d:\projects\PFS expo1"
```

#### 2. Initialize Git repository
```bash
git init
```

#### 3. Configure your Git identity (REPLACE WITH YOUR INFO)
```bash
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

#### 4. Add all files to Git
```bash
git add .
```

#### 5. Create first commit
```bash
git commit -m "Initial commit: AI Export Prediction System"
```

#### 6. Create GitHub Repository
- Open browser and go to: https://github.com/new
- Repository name: `export-prediction-system` (or any name you want)
- Description: `AI-Powered Export Demand & Delivery Time Prediction System`
- Choose Public or Private
- **DO NOT** check "Initialize this repository with a README"
- Click "Create repository"

#### 7. Copy the repository URL from GitHub
It will look like: `https://github.com/YOUR_USERNAME/export-prediction-system.git`

#### 8. Link your local repository to GitHub (REPLACE WITH YOUR URL)
```bash
git remote add origin https://github.com/YOUR_USERNAME/export-prediction-system.git
```

Example:
```bash
git remote add origin https://github.com/johndoe/export-prediction-system.git
```

#### 9. Push to GitHub
```bash
git branch -M main
git push -u origin main
```

#### 10. Enter credentials when prompted
- Username: Your GitHub username
- Password: **USE PERSONAL ACCESS TOKEN** (not your GitHub password)

---

## Creating Personal Access Token (Required for Step 10)

GitHub no longer accepts passwords for Git operations. You need a Personal Access Token:

1. Go to: https://github.com/settings/tokens
2. Click "Generate new token" → "Generate new token (classic)"
3. Note: `Export Prediction System`
4. Expiration: Choose 90 days or No expiration
5. Select scopes: Check ✅ **repo** (Full control of private repositories)
6. Scroll down and click "Generate token"
7. **COPY THE TOKEN IMMEDIATELY** (green text starting with `ghp_...`)
8. Save it somewhere safe - you won't see it again!
9. Use this token as your password when pushing to GitHub

---

## After Successful Push

Your project will be live on GitHub at:
```
https://github.com/YOUR_USERNAME/export-prediction-system
```

### What's Included in Your Repository:

✅ All Python code (app.py, models, config)
✅ HTML templates
✅ Static files (CSS, JS)
✅ README.md with full documentation
✅ requirements.txt for dependencies
✅ .gitignore to exclude sensitive files
✅ .env.example as environment template

### What's NOT Included (Protected by .gitignore):

❌ .env file (contains your secrets)
❌ uploads/ folder
❌ logs/ folder
❌ __pycache__/ folders
❌ Virtual environment (venv/)

---

## Future Updates

After making changes to your code:

```bash
# 1. Check what changed
git status

# 2. Add changes
git add .

# 3. Commit with message
git commit -m "Description of changes"

# 4. Push to GitHub
git push
```

---

## Quick Reference

### First Time Setup (Copy-Paste All)
```bash
cd "d:\projects\PFS expo1"
git init
git config user.name "Your Name"
git config user.email "your@email.com"
git add .
git commit -m "Initial commit: AI Export Prediction System"
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git
git branch -M main
git push -u origin main
```

### Daily Updates (Copy-Paste All)
```bash
cd "d:\projects\PFS expo1"
git add .
git commit -m "Updated features"
git push
```

---

## Troubleshooting

### Error: "git is not recognized"
- Git is not installed. Install from: https://git-scm.com/download/win
- Restart Command Prompt after installation

### Error: "remote origin already exists"
```bash
git remote remove origin
git remote add origin YOUR_GITHUB_URL
```

### Error: "Authentication failed"
- Use Personal Access Token instead of password
- Create token at: https://github.com/settings/tokens

### Error: "Updates were rejected"
```bash
git pull --rebase origin main
git push
```

---

## Need Help?

1. Check `GIT_COMMANDS.md` for detailed command reference
2. Check `GITHUB_SETUP.md` for comprehensive guide
3. Visit: https://docs.github.com/en/get-started

---

## Summary Checklist

- [ ] Install Git for Windows
- [ ] Open Command Prompt in project folder
- [ ] Run `git init`
- [ ] Configure user name and email
- [ ] Add and commit files
- [ ] Create GitHub repository (on website)
- [ ] Create Personal Access Token
- [ ] Link local repo to GitHub
- [ ] Push to GitHub
- [ ] Verify on GitHub website

**You're ready to push! Follow the steps above.**
