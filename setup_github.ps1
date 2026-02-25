# Git and GitHub Setup Script

Write-Host "Setting up Git and GitHub repository..." -ForegroundColor Cyan
Write-Host ""

# Step 1: Configure Git user
Write-Host "Step 1: Configure Git user" -ForegroundColor Yellow
$username = Read-Host "Enter your name (e.g., John Doe)"
$email = Read-Host "Enter your email"

git config --global user.name "$username"
git config --global user.email "$email"

Write-Host "Git user configured: $username <$email>" -ForegroundColor Green
Write-Host ""

# Step 2: Create commit
Write-Host "Step 2: Creating commit..." -ForegroundColor Yellow
git commit -m "Initial commit: Spatial analysis project with CWA temperature API and visualization"

Write-Host "Commit created successfully!" -ForegroundColor Green
Write-Host ""

# Step 3: Check GitHub CLI status
Write-Host "Step 3: Checking GitHub CLI authentication..." -ForegroundColor Yellow
$authStatus = gh auth status 2>&1

if ($authStatus -like "*not logged into*") {
    Write-Host "You need to login to GitHub first." -ForegroundColor Red
    Write-Host "Please run: gh auth login" -ForegroundColor Yellow
    Write-Host ""
    $login = Read-Host "Do you want to login now? (y/n)"
    
    if ($login -eq "y") {
        gh auth login
    } else {
        Write-Host "Skipping GitHub login. You can run 'gh auth login' later." -ForegroundColor Yellow
        exit
    }
}

Write-Host "GitHub authentication confirmed!" -ForegroundColor Green
Write-Host ""

# Step 4: Create GitHub repository
Write-Host "Step 4: Creating GitHub repository..." -ForegroundColor Yellow
$visibility = Read-Host "Repository visibility? (public/private)"

if ($visibility -eq "private") {
    gh repo create my_spatial_analysis_w1 --private --source=. --push
} else {
    gh repo create my_spatial_analysis_w1 --public --source=. --push
}

Write-Host ""
Write-Host "Repository created successfully!" -ForegroundColor Green
Write-Host "Opening repository in browser..." -ForegroundColor Cyan
gh repo view --web
