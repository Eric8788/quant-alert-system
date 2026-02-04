#!/bin/bash

# Visual Banner
echo "🚀 Preparing to upload to GitHub..."

# 1. Initialize Git if not already
if [ ! -d ".git" ]; then
    git init
    echo "✅ Initialized empty Git repository"
fi

# 2. Add all files
git add .
echo "✅ Added all files to staging"

# 3. Commit
git commit -m "Initial commit: AI Quantitative Alert System V2"
echo "✅ Created initial commit"

# 4. Guide user
echo ""
echo "================================================"
echo "🎉 Local repository is ready!"
echo "================================================"
echo "Next steps (Copy & Paste these into terminal):"
echo "1. Go to https://github.com/new and create a repository named 'quant-alert-system'"
echo "2. Copy the command that looks like: 'git remote add origin ...'"
echo "3. Run that command here."
echo "4. Run: git push -u origin main"
echo "================================================"
