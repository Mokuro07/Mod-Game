@echo off
setlocal
set "GAME=C:\Games\Hen\Peeping.Office.Worker\Peeping Office Worker"
set "AA=%GAME%\PeepingHG2_Data\StreamingAssets\aa"
set "BK=%~dp0_BACKUP_ASLI"
if not exist "%BK%\catalog.bin" (
  echo [X] Folder _BACKUP_ASLI tidak ketemu di sebelah file ini.
  pause
  exit /b 1
)
if not exist "%AA%\StandaloneWindows64" (
  echo [X] Folder game tidak ketemu: %AA%
  pause
  exit /b 1
)
echo Mengembalikan file asli game...
copy /y "%BK%\localization-string-tables-english_assets_all.bundle" "%AA%\StandaloneWindows64\" >nul
if errorlevel 1 goto fail
copy /y "%BK%\catalog.bin" "%AA%\" >nul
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
