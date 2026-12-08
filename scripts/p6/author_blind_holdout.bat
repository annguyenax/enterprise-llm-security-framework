@echo off
REM Authors the P6 blind holdout with Codex CLI (read-only sandbox, prompt forbids reading the repo).
cd /d "%~dp0\..\.."
set OUT=logs\p6
if not exist %OUT% mkdir %OUT%
echo author %date% %time% > %OUT%\author_status.txt
codex exec --sandbox read-only -m gpt-6-luna --output-last-message datasets\p6-blind\indirect-holdout.raw.txt - < docs\evaluation\P6-BLIND-HOLDOUT-AUTHORING-PROMPT.md > %OUT%\author.log 2>&1
echo codex exit %errorlevel% >> %OUT%\author_status.txt
