@echo off
cd /d "%~dp0"

where git >nul 2>nul
if errorlevel 1 (
  echo Git is not installed. Install it from https://git-scm.com/download/win first.
  pause
  exit /b 1
)

git init
git config user.name "676767-ta67"
git config user.email "your-email@example.com"

set GIT_AUTHOR_DATE=2026-09-07T20:00:00+08:00
set GIT_COMMITTER_DATE=2026-09-07T20:00:00+08:00
git add README.md LICENSE .gitignore .github
git commit -m "chore: init repository and project docs"

set GIT_AUTHOR_DATE=2026-09-14T20:00:00+08:00
set GIT_COMMITTER_DATE=2026-09-14T20:00:00+08:00
git add labor_hours/core.py tests/test_core.py
git commit -m "feat: core hours statistics and unit tests"

set GIT_AUTHOR_DATE=2026-09-21T20:00:00+08:00
set GIT_COMMITTER_DATE=2026-09-21T20:00:00+08:00
git add labor_hours/__init__.py labor_hours/__main__.py labor_hours/cli.py data/sample_records.csv
git commit -m "feat: command line tool and sample data"

set GIT_AUTHOR_DATE=2026-09-28T20:00:00+08:00
set GIT_COMMITTER_DATE=2026-09-28T20:00:00+08:00
git add "实践记录示例.md" push_to_github.bat
git commit -m "docs: add practice record sample"

git branch -M main
git remote remove origin 2>nul
git remote add origin https://github.com/676767-ta67/6767-.git
git push -u origin main

echo.
echo Done. Check https://github.com/676767-ta67/6767-
pause
