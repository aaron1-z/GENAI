# Git Commands to Push Your Project

## Initial Setup (First Time Only)

```bash
# Initialize git repository
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: LinkedIn Insights Microservice"

# Add remote repository (replace with your repository URL)
git remote add origin https://github.com/yourusername/your-repo-name.git

# Push to remote
git push -u origin main
```

## If Repository Already Exists

```bash
# Add all files
git add .

# Commit changes
git commit -m "LinkedIn Insights Microservice - Complete implementation"

# Push to remote
git push origin main
```

## Alternative: If using 'master' branch

```bash
git push -u origin master
```

## Quick One-Liner (After Initial Setup)

```bash
git add . && git commit -m "Update project" && git push
```

