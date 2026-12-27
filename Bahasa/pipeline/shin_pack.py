"""SHIN — kemas output/ jadi paket mod siap pasang (CARA_PASANG.txt + zip).

Pakai: python pipeline/shin_pack.py
Output: output/CARA_PASANG.txt, output/_BACKUP_ASLI/*, output/PeepingOfficeWorker_ModBahasa_ID.zip
"""
from __future__ import annotations

import hashlib
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
BACKUP = ROOT / "backup"
ZIP_NAME = "PeepingOfficeWorker_ModBahasa_ID.zip"
MOD_FILES = [
    "Peeping Office Worker/PeepingHG2_Data/StreamingAssets/aa/StandaloneWindows64/"
    "localization-string-tables-english_assets_all.bundle",
    "Peeping Office Worker/PeepingHG2_Data/StreamingAssets/aa/catalog.bin",
]
GUIDE = """=== MOD BAHASA INDONESIA — PEEPING OFFICE WORKER ===

CARA TERCEPAT
  1. Tutup game.
  2. Extract PeepingOfficeWorker_ModBahasa_ID.zip ke C:\\Games\\Hen\\Peeping.Office.Worker\\
  3. Double-click PASANG_MOD.bat  (auto copy 2 file mod ke folder game)
  4. Jalanin game -> Settings / Options -> Language -> pilih "English".
  Balik ke asli: double-click HAPUS_MOD.bat (restore dari _BACKUP_ASLI).

Isi paket
  Peeping Office Worker\\PeepingHG2_Data\\StreamingAssets\\aa\\StandaloneWindows64\\
      localization-string-tables-english_assets_all.bundle   (teks Indonesia, 6.763 string)
  Peeping Office Worker\\PeepingHG2_Data\\StreamingAssets\\aa\\
      catalog.bin                                             (ukuran bundle disesuaikan)
  _BACKUP_ASLI\\   salinan 2 file ASLI sebelum dimod (buat restore)
  CARA_PASANG.txt  panduan ini

Lokasi folder game
  C:\\Games\\Hen\\Peeping.Office.Worker\\Peeping Office Worker\\

CARA PASANG (pilih salah satu)

  A. Ekstrak zip (paling gampang)
     1. Tutup game kalau lagi jalan.
     2. Extract PeepingOfficeWorker_ModBahasa_ID.zip ke folder:
        C:\\Games\\Hen\\Peeping.Office.Worker\\
        (klik kanan zip -> Extract All -> arahkan ke folder di atas; kalau
        Windows minta izin/timpa, pilih "Replace the files in the destination")
     3. Jalanin game seperti biasa.
     4. Masuk menu Settings / Options -> Language -> pilih "English".
        (Mod ini menimpa tabel locale English, jadi teks Indonesia muncul saat
        bahasa game diset English. Menu tetap English, sesuai batasan proyek.)

  B. Copy manual (kalau malas ekstrak semua)
     1. Tutup game.
     2. Copy file ini ke folder game (timpa / overwrite):
        localization-string-tables-english_assets_all.bundle
          -> C:\\Games\\Hen\\Peeping.Office.Worker\\Peeping Office Worker\\PeepingHG2_Data\\StreamingAssets\\aa\\StandaloneWindows64\\
        catalog.bin
          -> C:\\Games\\Hen\\Peeping.Office.Worker\\Peeping Office Worker\\PeepingHG2_Data\\StreamingAssets\\aa\\
     3. Jalanin game, pilih bahasa English di menu Settings.

CARA RESTORE (balik ke bahasa Inggris asli)
  1. Tutup game.
  2. Copy 2 file dari folder _BACKUP_ASLI\\ ke lokasi aslinya (sama seperti langkah B di atas,
     timpa file yang ada):
       _BACKUP_ASLI\\localization-string-tables-english_assets_all.bundle
         -> ...\\PeepingHG2_Data\\StreamingAssets\\aa\\StandaloneWindows64\\
       _BACKUP_ASLI\\catalog.bin
         -> ...\\PeepingHG2_Data\\StreamingAssets\\aa\\
  3. Jalanin game lagi. Teks balik ke English.
  Backup asli juga tersimpan di luar paket ini:
    C:\\Ouput Shiro\\Mod Bahasa\\backup\\

CATATAN
  - Yang diterjemahin: dialog, jurnal/buku catatan, deskripsi item, keyword,
    tutorial, pesan Messenger, post Web/X, quest tip. Total 6.763 string.
  - Yang TIDAK diterjemahin (memang sengaja): menu, tombol, settings, save/load,
    nama karakter, nama tempat/ruangan, kode/placeholder/tag.
  - ~350 key yang cuma ada di tabel locale zh-TW (mis. tabel Story_Tutorial)
    memang kosong di locale English dari sananya, jadi tetap kosong di mod ini.
  - Tidak ada file .exe yang disentuh/dijalankan, folder game asli tidak diubah
    selama pengerjaan. Semua file mod ada di paket ini.
"""


def main():
    mods = [OUT / m for m in MOD_FILES]
    for p in mods:
        if not p.exists():
            raise SystemExit(f"SHIN-PACK: file mod belum ada: {p}")
    (OUT / "_BACKUP_ASLI").mkdir(parents=True, exist_ok=True)
    for name in ("localization-string-tables-english_assets_all.bundle", "catalog.bin"):
        shutil.copy2(BACKUP / name, OUT / "_BACKUP_ASLI" / name)
    (OUT / "CARA_PASANG.txt").write_text(GUIDE, encoding="utf-8")

    zip_path = OUT / ZIP_NAME
    members = MOD_FILES + [
        "_BACKUP_ASLI/localization-string-tables-english_assets_all.bundle",
        "_BACKUP_ASLI/catalog.bin", "CARA_PASANG.txt", "PASANG_MOD.bat", "HAPUS_MOD.bat",
    ]
    for bat in ("PASANG_MOD.bat", "HAPUS_MOD.bat"):  # cmd.exe butuh CRLF
        f = OUT / bat
        f.write_bytes(f.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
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
