@echo off
pip install pipenv
pipenv install
pipenv run pyinstaller --onefile --noconsole --icon="./assets/favicon.ico" main.py
pause
exit