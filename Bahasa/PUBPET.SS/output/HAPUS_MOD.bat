@echo off
setlocal
set "GAME=C:\Games\Hen\PUBPET.SS\PUBPET\PUBPETS_Data"
set "BK=%~dp0_BACKUP_ASLI"
if not exist "%BK%\resources.assets" (
  echo [X] Folder _BACKUP_ASLI tidak ketemu di sebelah file ini.
  pause
  exit /b 1
)
if not exist "%GAME%\resources.assets" (
  echo [X] Folder game tidak ketemu: %GAME%
  pause
  exit /b 1
)
echo Mengembalikan file asli game...
copy /y "%BK%\resources.assets" "%GAME%\resources.assets" >nul
if errorlevel 1 goto fail
echo.
echo [OK] File asli balik lagi. Jalanin game - teks kembali English.
echo.
pause
exit /b 0
:fail
echo [X] Gagal restore. Tutup game dulu, lalu coba lagi (atau jalanin sebagai admin).
pause
exit /b 1
