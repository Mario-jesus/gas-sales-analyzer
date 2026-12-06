@echo off
where uv >nul 2>nul || pip install uv
uv sync
uv run pyinstaller --onefile --noconsole --icon="./assets/favicon.ico" main.py
pause
exit
