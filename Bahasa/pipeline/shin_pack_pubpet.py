"""SHIN — STEP 7 PUBPET.SS: panduan + .bat pasang/restore + zip paket mod.

Pakai: python pipeline/shin_pack_pubpet.py
Output: output/CARA_PASANG.txt, output/_BACKUP_ASLI/resources.assets,
        output/PASANG_MOD.bat, output/HAPUS_MOD.bat, output/PUBPET_SS_ModBahasa_ID.zip
"""
from __future__ import annotations

import hashlib
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
BACKUP = ROOT / "backup"
ZIP_NAME = "PUBPET_SS_ModBahasa_ID.zip"
MOD_FILES = ["PUBPET/PUBPETS_Data/resources.assets"]

GUIDE = """=== MOD BAHASA INDONESIA — PUBPET.SS ===

CARA TERCEPAT
  1. Tutup game.
  2. Extract PUBPET_SS_ModBahasa_ID.zip ke C:\\Games\\Hen\\PUBPET.SS\\
  3. Double-click PASANG_MOD.bat  (auto copy resources.assets ke folder game)
  4. Jalanin game seperti biasa. Balik ke asli: double-click HAPUS_MOD.bat

Isi paket
  PUBPET\\PUBPETS_Data\\resources.assets     file mod (124 skrip cerita E_*, 3.400 baris teks Indonesia)
  _BACKUP_ASLI\\resources.assets            salinan ASLI sebelum dimod (buat restore)
  PASANG_MOD.bat / HAPUS_MOD.bat            pemasang & pemulih otomatis
  CARA_PASANG.txt                           panduan ini

Lokasi file di folder game
  C:\\Games\\Hen\\PUBPET.SS\\PUBPET\\PUBPETS_Data\\resources.assets

CARA PASANG MANUAL (kalau nggak mau pakai .bat)
  1. Tutup game.
  2. Copy resources.assets dari folder ini ke:
     C:\\Games\\Hen\\PUBPET.SS\\PUBPET\\PUBPETS_Data\\
     pilih timpa / "Replace the files in the destination".
  3. Jalanin game.

CARA RESTORE (balik ke English asli)
  1. Tutup game.
  2. Copy _BACKUP_ASLI\\resources.assets ke:
     C:\\Games\\Hen\\PUBPET.SS\\PUBPET\\PUBPETS_Data\\  (timpa)
     -- atau double-click HAPUS_MOD.bat.
  3. Jalanin game. Teks balik ke English.
  Backup asli di luar paket: C:\\Ouput Shiro\\Mod Bahasa\\backup\\

CATATAN PENTING
  - Yang diterjemahin: 3.400 baris teks naratif dari 124 skrip cerita (dialog, monolog batin,
    narasi, adegan CG). Baris perintah/token (BG, CG, nama pose, narrator, speaker) TIDAK disentuh.
  - Menu, Settings, Save/Load, nama karakter & nama tempat tetap English (sengaja, sesuai batasan).
  - Teks TMP di dalam scene level1..5 (line dealer blackjack, aturan main, nama item/minuman,
    tulisan "route complete", label UI) SENGAJA BELUM diterjemahin. Jadi kalau masih ada teks
    Inggris di menu / UI / layar scene, itu alasannya — bukan gagal pasang.
  - File .exe tidak disentuh dan tidak dijalankan; folder game asli tidak diubah selama pengerjaan.
"""

PASANG_BAT = """@echo off
setlocal
set "GAME=C:\\Games\\Hen\\PUBPET.SS\\PUBPET\\PUBPETS_Data"
if not exist "%GAME%\\resources.assets" (
  echo [X] Folder game tidak ketemu: %GAME%
  echo     Edit baris GAME di file ini kalau lokasi game pindah.
  pause
  exit /b 1
)
echo Memasang mod Bahasa Indonesia...
copy /y "%~dp0PUBPET\\PUBPETS_Data\\resources.assets" "%GAME%\\resources.assets" >nul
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
"""

HAPUS_BAT = """@echo off
setlocal
set "GAME=C:\\Games\\Hen\\PUBPET.SS\\PUBPET\\PUBPETS_Data"
set "BK=%~dp0_BACKUP_ASLI"
if not exist "%BK%\\resources.assets" (
  echo [X] Folder _BACKUP_ASLI tidak ketemu di sebelah file ini.
  pause
  exit /b 1
)
if not exist "%GAME%\\resources.assets" (
  echo [X] Folder game tidak ketemu: %GAME%
  pause
  exit /b 1
)
echo Mengembalikan file asli game...
copy /y "%BK%\\resources.assets" "%GAME%\\resources.assets" >nul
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
"""


def main():
    for m in MOD_FILES:
        p = OUT / m
        if not p.exists():
            raise SystemExit(f"SHIN-PACK: file mod belum ada: {p}")
    (OUT / "_BACKUP_ASLI").mkdir(parents=True, exist_ok=True)
    shutil.copy2(BACKUP / "resources.assets", OUT / "_BACKUP_ASLI" / "resources.assets")
    (OUT / "CARA_PASANG.txt").write_text(GUIDE, encoding="utf-8")
    for name, text in (("PASANG_MOD.bat", PASANG_BAT), ("HAPUS_MOD.bat", HAPUS_BAT)):
        (OUT / name).write_bytes(text.replace("\n", "\r\n").encode("ascii"))

    zip_path = OUT / ZIP_NAME
    members = MOD_FILES + ["_BACKUP_ASLI/resources.assets", "CARA_PASANG.txt",
                           "PASANG_MOD.bat", "HAPUS_MOD.bat"]
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for m in members:
            z.write(OUT / m, m)
    with zipfile.ZipFile(zip_path) as z:
        bad = z.testzip()
        names = z.namelist()
    print(f"SHIN-PACK: {zip_path} ({zip_path.stat().st_size} B) members={len(names)} "
          f"testzip={'ok' if bad is None else bad}")
    for m in names:
        print("  -", m)
    print("  md5 zip:", hashlib.md5(zip_path.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
