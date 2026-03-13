# FIX: Git Permission Errors

## Problem
You're running Git from the wrong directory (your user home folder instead of the project folder).

## Solution

### Step 1: Open Command Prompt in the CORRECT folder

**Method A: Using File Explorer**
1. Open File Explorer
2. Navigate to: `d:\projects\PFS expo1`
3. Click in the address bar at the top
4. Type `cmd` and press Enter
5. Command Prompt will open in the correct folder

**Method B: Using Command Prompt**
```bash
cd /d "d:\projects\PFS expo1"
```

### Step 2: Verify you're in the right place
```bash
dir
```

You should see files like: `app.py`, `README.md`, `requirements.txt`

### Step 3: Now run Git commands
```bash
git init
git add .
git commit -m "Initial commit"
```

---

## If Git is Not Installed

Download and install Git first:
1. Go to: https://git-scm.com/download/win
2. Download the installer
3. Run it with default settings
4. Restart Command Prompt
5. Then follow steps above

---

## Complete Commands (Run in Project Folder)

```bash
# Make sure you're in the right folder
cd /d "d:\projects\PFS expo1"

# Initialize Git
git init

# Configure Git (replace with your info)
git config user.name "Your Name"
git config user.email "your@email.com"

# Add all files
git add .

# Commit
git commit -m "Initial commit: AI Export Prediction System"

# Create repo on GitHub first, then:
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git
git branch -M main
git push -u origin main
```

---

## Important Notes

1. **Always run Git commands from your project folder** (`d:\projects\PFS expo1`)
2. **Never run from C:\Users\YourName** (that's why you got permission errors)
3. The warnings you saw were because Git was trying to scan your entire user folder

---

## Quick Test

Run this to verify Git is working:
```bash
cd /d "d:\projects\PFS expo1"
git --version
```

If you see a version number, Git is installed correctly.
