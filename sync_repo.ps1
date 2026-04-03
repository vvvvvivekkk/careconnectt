# HealthSync Git Fix and Push Script
$ProjectDir = "C:\Users\chunk\Desktop\Viv\Proj"
Set-Location -Path $ProjectDir

# Fix root issue: Remove existing .git folder
if (Test-Path -Path ".git") {
    Write-Host "Removing existing .git folder..."
    Remove-Item -Path ".git" -Recurse -Force
}

Write-Host "Initializing Git..."
git init

Write-Host "Adding Remote..."
git remote add origin "https://github.com/vvvvvivekkk/careconnectt.git"

Write-Host "Staging Files..."
git add .

Write-Host "Committing..."
git commit -m "Initial commit — Fixed folder structure — HealthSync Comprehensive Healthcare Platform"

Write-Host "Pushing to master (force)..."
git push -u origin master --force

Write-Host "Done."
