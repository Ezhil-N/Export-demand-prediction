# GitHub Setup Guide for PFS Expo1 Project

## Prerequisites
- Git installed on your system
- GitHub account created
- Project ready to push

## Step-by-Step Instructions

### 1. Initialize Git Repository (if not already done)
```bash
cd "d:/projects/PFS expo1"
git init
```

### 2. Configure Git (First Time Only)
```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

### 3. Add All Files to Git
```bash
git add .
```

### 4. Create Initial Commit
```bash
git commit -m "Initial commit: AI-Powered Export Demand & Delivery Time Prediction System"
```

### 5. Create GitHub Repository
1. Go to https://github.com
2. Click the "+" icon in the top right
3. Select "New repository"
4. Enter repository name: `export-prediction-system` (or your preferred name)
5. Add description: "AI-Powered Export Demand & Delivery Time Prediction System"
6. Choose Public or Private
7. **DO NOT** initialize with README, .gitignore, or license (we already have these)
8. Click "Create repository"

### 6. Link Local Repository to GitHub
Replace `YOUR_USERNAME` and `REPOSITORY_NAME` with your actual values:
```bash
git remote add origin https://github.com/YOUR_USERNAME/REPOSITORY_NAME.git
```

Example:
```bash
git remote add origin https://github.com/johndoe/export-prediction-system.git
```

### 7. Push to GitHub
```bash
git branch -M main
git push -u origin main
```

### 8. Enter GitHub Credentials
When prompted, enter your GitHub username and password (or personal access token).

**Note:** GitHub now requires Personal Access Tokens instead of passwords for HTTPS authentication.

#### To Create a Personal Access Token:
1. Go to GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click "Generate new token (classic)"
3. Give it a name: "Export Prediction System"
4. Select scopes: `repo` (full control of private repositories)
5. Click "Generate token"
6. **Copy the token immediately** (you won't see it again!)
7. Use this token as your password when pushing

## Alternative: Using SSH (Recommended)

### 1. Generate SSH Key (if you don't have one)
```bash
ssh-keygen -t ed25519 -C "your.email@example.com"
```
Press Enter to accept default location, optionally add a passphrase.

### 2. Add SSH Key to SSH Agent
```bash
# Start the ssh-agent
eval "$(ssh-agent -s)"

# Add your SSH key
ssh-add ~/.ssh/id_ed25519
```

### 3. Add SSH Key to GitHub
```bash
# Copy the SSH public key
cat ~/.ssh/id_ed25519.pub
```
1. Go to GitHub Settings → SSH and GPG keys
2. Click "New SSH key"
3. Paste your key and save

### 4. Use SSH Remote URL
```bash
git remote set-url origin git@github.com:YOUR_USERNAME/REPOSITORY_NAME.git
git push -u origin main
```

## Updating Your Repository

After making changes:
```bash
# Check status
git status

# Add changes
git add .

# Commit with message
git commit -m "Description of changes"

# Push to GitHub
git push
```

## Common Git Commands

```bash
# View commit history
git log

# View remote repositories
git remote -v

# Pull latest changes
git pull

# Create a new branch
git checkout -b feature-name

# Switch branches
git checkout main

# Merge branch
git merge feature-name

# View differences
git diff
```

## Troubleshooting

### Issue: "fatal: remote origin already exists"
```bash
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/REPOSITORY_NAME.git
```

### Issue: Authentication failed
- Use Personal Access Token instead of password
- Or switch to SSH authentication

### Issue: Large files error
```bash
# Remove large files from tracking
git rm --cached path/to/large/file
echo "path/to/large/file" >> .gitignore
git commit -m "Remove large file"
```

### Issue: Merge conflicts
```bash
# Pull latest changes
git pull

# Resolve conflicts in files
# Then:
git add .
git commit -m "Resolve merge conflicts"
git push
```

## Best Practices

1. **Commit Often**: Make small, focused commits
2. **Write Clear Messages**: Describe what and why, not how
3. **Use Branches**: Create feature branches for new work
4. **Pull Before Push**: Always pull latest changes before pushing
5. **Review Changes**: Use `git diff` before committing
6. **Protect Secrets**: Never commit .env files with real credentials

## Project Structure on GitHub

```
export-prediction-system/
├── .gitignore              # Files to ignore
├── .env.example            # Environment template
├── README.md               # Project documentation
├── requirements.txt        # Python dependencies
├── app.py                  # Main application
├── config/                 # Configuration files
├── models/                 # ML models
├── templates/              # HTML templates
├── static/                 # CSS, JS, images
└── uploads/                # (ignored by git)
```

## Next Steps After Pushing

1. Add repository description and topics on GitHub
2. Enable GitHub Pages (if needed)
3. Set up GitHub Actions for CI/CD (optional)
4. Add collaborators (Settings → Collaborators)
5. Create issues for future enhancements
6. Add a LICENSE file
7. Update README with deployment instructions

## Quick Reference Card

```bash
# Initial Setup
git init
git add .
git commit -m "Initial commit"
git remote add origin <URL>
git push -u origin main

# Daily Workflow
git pull                    # Get latest changes
git add .                   # Stage changes
git commit -m "message"     # Commit changes
git push                    # Push to GitHub

# Branch Workflow
git checkout -b feature     # Create branch
git checkout main           # Switch to main
git merge feature           # Merge branch
git branch -d feature       # Delete branch
```

## Support

If you encounter issues:
1. Check GitHub documentation: https://docs.github.com
2. Use `git --help` or `git <command> --help`
3. Search Stack Overflow
4. Check Git status: `git status`

---

**Ready to push? Follow steps 1-7 above!**
