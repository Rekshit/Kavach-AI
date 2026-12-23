@echo off
cd /d "%~dp0"
python run.py >> run.log 2>&1
git add web/data.js Data
git commit -m "Update feed" && git push
