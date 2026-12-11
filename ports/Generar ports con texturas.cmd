@echo off
setlocal
where py >nul 2>&1
if errorlevel 1 (
  python "%~dp0PortCraft\instalar_clasicos.py" "%~dp0PortCraft-20-texturas-originales.zip"
) else (
  py -3 "%~dp0PortCraft\instalar_clasicos.py" "%~dp0PortCraft-20-texturas-originales.zip"
)
pause
