@echo off
cd /d "%~dp0"
set PORT=3000
set ITRAGE_PREVIEW=modular

where node >nul 2>nul
if %errorlevel%==0 (
  echo Запуск сервера Node.js на http://localhost:3000/modular-lab.html ...
  start "" "http://localhost:3000/modular-lab.html"
  node server.js
  if errorlevel 1 pause
  exit /b
)

where py >nul 2>nul
if %errorlevel%==0 (
  echo Node.js не найден, запуск через Python HTTP server на http://localhost:3000/modular-lab.html ...
  start "" "http://localhost:3000/modular-lab.html"
  py -m http.server 3000
  if errorlevel 1 pause
  exit /b
)

where python >nul 2>nul
if %errorlevel%==0 (
  echo Node.js не найден, запуск через Python HTTP server на http://localhost:3000/modular-lab.html ...
  start "" "http://localhost:3000/modular-lab.html"
  python -m http.server 3000
  if errorlevel 1 pause
  exit /b
)

echo Не найден ни Node.js (https://nodejs.org/), ни Python.
echo Для запуска модульного стенда нужен локальный HTTP-сервер (прямое открытие file:// браузером блокируется).
pause
