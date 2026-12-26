@echo off
rem build.bat [data [niveau]] : compile -^> kotsujin.bin avec le SGDK du projet
setlocal
cd /d "%~dp0"
set GDK=%~dp0..\outils\sgdk
set GDK=%GDK:\=/%
if "%1"=="data" python gen\decor.py %2 || exit /b 1
"%GDK%/bin/make.exe" -f "%GDK%/makefile.gen" -j8 release
if errorlevel 1 exit /b 1
copy /y out\rom.bin kotsujin.bin >nul
