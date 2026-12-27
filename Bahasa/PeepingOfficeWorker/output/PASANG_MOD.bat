@echo off
setlocal
set "GAME=C:\Games\Hen\Peeping.Office.Worker\Peeping Office Worker"
set "AA=%GAME%\PeepingHG2_Data\StreamingAssets\aa"
if not exist "%AA%\StandaloneWindows64" (
  echo [X] Folder game tidak ketemu: %AA%
  echo     Edit baris GAME di file ini kalau lokasi game pindah.
  pause
  exit /b 1
)
echo Memasang mod Bahasa Indonesia...
copy /y "%~dp0Peeping Office Worker\PeepingHG2_Data\StreamingAssets\aa\StandaloneWindows64\localization-string-tables-english_assets_all.bundle" "%AA%\StandaloneWindows64\" >nul
if errorlevel 1 goto fail
copy /y "%~dp0Peeping Office Worker\PeepingHG2_Data\StreamingAssets\aa\catalog.bin" "%AA%\" >nul
if errorlevel 1 goto fail
echo.
echo [OK] Mod terpasang. Jalanin game, masuk Settings - Language - pilih English.
echo      Teks dialog/jurnal/item sekarang Bahasa Indonesia.
echo      Mau balik ke asli? Jalanin HAPUS_MOD.bat
echo.
pause
exit /b 0
:fail
echo [X] Gagal copy. Tutup game dulu, lalu coba lagi (atau jalanin sebagai admin).
pause
exit /b 1
