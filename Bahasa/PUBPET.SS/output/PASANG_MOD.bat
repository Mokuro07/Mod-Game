@echo off
setlocal
set "GAME=C:\Games\Hen\PUBPET.SS\PUBPET\PUBPETS_Data"
if not exist "%GAME%\resources.assets" (
  echo [X] Folder game tidak ketemu: %GAME%
  echo     Edit baris GAME di file ini kalau lokasi game pindah.
  pause
  exit /b 1
)
echo Memasang mod Bahasa Indonesia...
copy /y "%~dp0PUBPET\PUBPETS_Data\resources.assets" "%GAME%\resources.assets" >nul
if errorlevel 1 goto fail
echo.
echo [OK] Mod terpasang. Jalanin game - teks cerita sekarang Bahasa Indonesia.
echo      Mau balik ke English? Jalanin HAPUS_MOD.bat
echo.
pause
exit /b 0
:fail
echo [X] Gagal copy. Tutup game dulu, lalu coba lagi (atau jalanin sebagai admin).
pause
exit /b 1
