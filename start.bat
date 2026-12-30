@echo off
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo Nie znaleziono Pythona. Zainstaluj Python 3.11 lub nowszy i uruchom start.bat ponownie.
  pause
  exit /b 1
)

if not exist .venv (
  echo Tworzenie srodowiska .venv...
  python -m venv .venv
)

.\.venv\Scripts\python.exe -c "import flask, dotenv, waitress" >nul 2>nul
if errorlevel 1 (
  echo Instalowanie zaleznosci...
  .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
)

if not exist .env (
  echo Kopiowanie .env.example do .env...
  copy .env.example .env >nul
)

echo.
echo Strona: http://127.0.0.1:8080/
echo Dziennik tras: http://127.0.0.1:8080/trasy
echo Dokumentacja API: http://127.0.0.1:8080/dokumentacja
echo Zatrzymanie: Ctrl+C
echo.

.\.venv\Scripts\python.exe run.py
pause
