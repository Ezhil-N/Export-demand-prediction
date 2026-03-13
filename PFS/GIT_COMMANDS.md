# Quick GitHub Commands Reference

## First Time Setup (Run these commands in order)

### 1. Open Command Prompt or Git Bash
```bash
cd "d:/projects/PFS expo1"
```

### 2. Initialize Git
```bash
git init
```

### 3. Configure Your Identity
```bash
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

### 4. Add All Files
```bash
git add .
```

### 5. Create First Commit
```bash
git commit -m "Initial commit: AI Export Prediction System with ML predictions"
```

### 6. Create GitHub Repository
- Go to: https://github.com/new
- Repository name: `export-prediction-system`
- Description: `AI-Powered Export Demand & Delivery Time Prediction System`
- Public or Private: Choose your preference
- **DO NOT** check "Initialize with README"
- Click "Create repository"

### 7. Link to GitHub (Replace with YOUR repository URL)
```bash
git remote add origin https://github.com/YOUR_USERNAME/export-prediction-system.git
```

### 8. Push to GitHub
```bash
git branch -M main
git push -u origin main
```

**When prompted for password, use your Personal Access Token!**

---

## Creating Personal Access Token

1. Go to: https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Name: `Export Prediction System`
4. Expiration: Choose duration
5. Select scopes: ✅ `repo` (Full control of private repositories)
6. Click "Generate token"
7. **COPY THE TOKEN** (you won't see it again!)
8. Use this token as your password when pushing

---

## Daily Git Workflow

### Check Status
```bash
git status
```

### Add Changes
```bash
# Add all changes
git add .

# Or add specific files
git add filename.py
```

### Commit Changes
```bash
git commit -m "Description of what you changed"
```

### Push to GitHub
```bash
git push
```

### Pull Latest Changes
```bash
git pull
```

---

## Common Scenarios

### Scenario 1: Made changes and want to push
```bash
git add .
git commit -m "Updated prediction algorithm"
git push
```

### Scenario 2: Want to see what changed
```bash
git status
git diff
```

### Scenario 3: Undo last commit (keep changes)
```bash
git reset --soft HEAD~1
```

### Scenario 4: Discard all local changes
```bash
git reset --hard HEAD
```

### Scenario 5: Create a new branch
```bash
git checkout -b feature-name
```

### Scenario 6: Switch back to main branch
```bash
git checkout main
```

### Scenario 7: Merge branch into main
```bash
git checkout main
git merge feature-name
```

---

## Troubleshooting

### Problem: "remote origin already exists"
```bash
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/REPO.git
```

### Problem: Authentication failed
- Use Personal Access Token instead of password
- Or set up SSH keys (see GITHUB_SETUP.md)

### Problem: Push rejected (non-fast-forward)
```bash
git pull --rebase
git push
```

### Problem: Want to force push (CAREFUL!)
```bash
git push -f origin main
```

### Problem: Accidentally committed .env file
```bash
git rm --cached .env
echo ".env" >> .gitignore
git commit -m "Remove .env from tracking"
git push
```

---

## Useful Git Commands

```bash
# View commit history
git log --oneline

# View remote URL
git remote -v

# View all branches
git branch -a

# Delete local branch
git branch -d branch-name

# Delete remote branch
git push origin --delete branch-name

# Stash changes temporarily
git stash
git stash pop

# View file changes
git diff filename

# Undo changes to a file
git checkout -- filename

# Rename branch
git branch -m old-name new-name

# Tag a release
git tag -a v1.0 -m "Version 1.0"
git push origin v1.0
```

---

## Git Commit Message Best Practices

### Good commit messages:
```bash
git commit -m "Add delivery time prediction feature"
git commit -m "Fix: Resolve CSV upload validation error"
git commit -m "Update: Improve ML model accuracy"
git commit -m "Docs: Add installation instructions"
```

### Bad commit messages:
```bash
git commit -m "update"
git commit -m "fix bug"
git commit -m "changes"
```

### Commit message prefixes:
- `Add:` - New feature
- `Fix:` - Bug fix
- `Update:` - Modify existing feature
- `Remove:` - Delete code/files
- `Refactor:` - Code restructuring
- `Docs:` - Documentation changes
- `Style:` - Formatting changes
- `Test:` - Add/update tests

---

## Quick Copy-Paste Commands

### Complete First-Time Setup
```bash
cd "d:/projects/PFS expo1"
git init
git config user.name "Your Name"
git config user.email "your@email.com"
git add .
git commit -m "Initial commit: AI Export Prediction System"
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git
git branch -M main
git push -u origin main
```

### Daily Update Workflow
```bash
git add .
git commit -m "Your commit message"
git push
```

---

## Need Help?

- Git Documentation: https://git-scm.com/doc
- GitHub Guides: https://guides.github.com
- Git Cheat Sheet: https://education.github.com/git-cheat-sheet-education.pdf

---

**Remember:** Always commit and push your changes regularly!
