# Brief — Mod Bahasa Indonesia: PUBPET.SS (target baru)

Dibuat: Shiro (orkestrator), 26 Des 2026. **Semua agent wajib baca ini dulu sebelum mulai fase-nya.**

Proyek selesai: **PUBPET.SS** (folder `PUBPET.SS\`, zip `PUBPET.SS\output\PUBPET_SS_ModBahasa_ID.zip`) dan **Peeping Office Worker** (folder `PeepingOfficeWorker\`, zip `PeepingOfficeWorker\output\PeepingOfficeWorker_ModBahasa_ID.zip`). Brief ini = brief proyek terakhir (PUBPET.SS); kalau mulai proyek baru, tulis ulang brief ini dan bikin folder proyek baru `C:\Ouput Shiro\Mod Bahasa\<NamaGame>\{input,work,output,backup}`.

## Goal

Bikin mod Bahasa Indonesia untuk **seluruh teks naratif & informasi** game PUBPET.SS: dialog, monolog batin, buku catatan/jurnal, deskripsi item, petunjuk/tutorial, teks cerita/lore. Hasil akhir = paket mod siap pasang (folder + `.zip`) di luar folder game asli, lengkap dengan panduan pasang/restore.

## Lokasi

- Game asli (READ-ONLY, jangan disentuh/ditimpa): `C:\Games\Hen\PUBPET.SS\` (exe: `PUBPET\PUBPETS.exe`)
- Root proyek: `C:\Ouput Shiro\Mod Bahasa\` (semua proyek mod bahasa di sini)
- Folder proyek aktif (`PROYEK`): `C:\Ouput Shiro\Mod Bahasa\PUBPET.SS\`
  - `work/` — file kerja JSON antar-fase (sama dengan `/workspace_mod` di task bos)
  - `backup/` — salinan file asli yang dimodifikasi (wajib sebelum ubah apa pun)
  - `input/` — hasil dump teks (bahan pipeline)
  - `output/` — folder mod + .zip final
- Kontrak data & perintah pipeline: `C:\Ouput Shiro\Mod Bahasa\docs\pipeline.md`

## Panduan Gaya Bahasa (Dewasa 18+ / Non-Baku & Alami)

1. Jangan baku/formal kaku ala buku pelajaran atau terjemahan mesin. "Apakah kamu baik-baik saja?" ❌ → "Kamu nggak apa-apa?" ✅. "Saya tidak bisa melakukannya" ❌ → "Aku nggak bisa" ✅.
2. Kosakata kasual + partikel alami: nggak/gak, aja, banget, kok, sih, deh, nih, kan, dong, ya. Kata ganti konsisten per karakter (aku/kamu, gue/lu, dst) sesuai `character_personas.json`.
3. Konten dewasa (18+) / adegan intim: terjemahkan jujur, ekspresif, luwes sesuai konteks asli. Jangan disensor kaku, jangan eufemisme aneh, jangan istilah medis/ilmiah yang merusak suasana. Pertahankan emosi + tanda baca ekspresif (`...`, `~`, `!`, `?`).
4. Susun ulang kalimat biar ritme baca luwes (hindari pasif/berbelit). Catatan/monolog = mengalir kayak pikiran/tulisan pribadi; tutorial = ringkas & jelas.

## Batasan WAJIB — JANGAN DITERJEMAHKAN

1. Menu (Main Menu, Pause, Settings/Options, Save/Load, navigasi utama).
2. Nama tempat, ruangan, gedung, konteks lokasi.
3. Nama karakter, panggilan khas, nama diri (termasuk honorifik -san/-kun/-chan/senpai kalau bagian gaya bicara asli).
4. Kode, variabel, placeholder, escape sequence (`\n`), tag styling/HTML.

## Aturan Keamanan, Performa & Metode Kerja

1. **DILARANG** computer use / kontrol GUI. **DILARANG** membuka/menjalankan file game (`.exe`). Semua kerja statis/offline via CLI/skrip.
2. Wajib backup file asli ke `backup/` sebelum mengubah apa pun. **JANGAN** menimpa `C:\Games\Hen\PUBPET.SS` — hasil cuma di `output/`.
3. ID/key struktur file tidak boleh berubah; sintaks file akhir valid 100%.
4. Hemat resource: jangan buka file biner besar (`.resS` 150-800 MB) dengan editor teks. Proses lewat UnityPy.

## Temuan awal (Shiro, recon statis)

- Engine: **Unity** — `PUBPETS.exe`, `PUBPETS_Data/` (globalgamemanagers, level0..5, resources.assets, sharedassets0..N.assets + .resS/.resource), `Managed/Assembly-CSharp.dll`, `D3D12/`.
- **TIDAK ada `StreamingAssets/` dan tidak ada Addressables** (beda dari Peeping). Teks kemungkinan ada di: `resources.assets` / `sharedassets*.assets` / `level*` (TextAsset atau field MonoBehaviour, mis. dialogue system), atau `Resources/` — Toku yang pastikan.
- Total folder data ±2.1 GB, mayoritas `.resS` (audio/tekstur) — jangan di-load semua.
- Skrip pipeline Peeping (`pipeline/toku_dump_unity.py`, `shin_repack_bundle.py`, `toku_classify.py`) khusus Addressables — **jangan dipakai mentah**, adaptasi atau tulis baru. `toku_extract.py`, `qa_gate.py`, `shin_repack.py`, `shin_pack.py`, `common.py` generik (json/csv/po/xml/txt) dan masih dipakai.
- Baca skill `unity-addressables-text-mod` untuk API UnityPy (dump/patch TextAsset, `save(packer="original")`).

## Alur gate (berurutan, jangan lompat)

| Fase | Owner | Output | Gate lanjut |
| --- | --- | --- | --- |
| 1 Inspeksi & backup | Toku | `work/engine_report.md`, `backup/` terisi | lapor engine, daftar file target, backup lengkap |
| 2 Ekstraksi & masking | Toku | `work/extracted_strings.json` + `work/placeholder_map.json` (+ `input/`) | jumlah string dilaporin |
| 3 Glosarium, persona, skip-list | Fumi | `work/do_not_translate.json`, `work/glossary.json`, `work/character_personas.json` | ketiga file selesai |
| 4 Translasi batch | Yaku | `work/translated_draft.json` | semua batch selesai |
| 5 QA | qa (Kuro) | `work/qa_gate.json`, `work/qa_result.json` | semua string APPROVED/REVISED (sisa gagal 2x retry dicatat) |
| 6 Repack + validasi sintaks | Shin | `output/` staging, `work/repack_report.json` | 0 error sintaks |
| 7 Pengemasan, panduan, laporan | Shin | `output/*.zip`, `CARA_PASANG.txt`, laporan | lapor ke Shiro |

Aturan gate:
- Setiap fase **tunggu konfirmasi + file output** sebelum nyuruh agent fase berikutnya. Jangan lompat.
- REJECTED → balik ke Yaku, **maks 2x retry per string**; masih gagal → tandai review manual, catat, lanjut.
- Kategori `ui` kena batas panjang 120% sumber (atau `max_chars`). Kategori `dialog` bebas.
- Kode error fatal (file terenkripsi penuh / format biner tanpa tool ekstraksi / teks nggak ketemu) → stop, lapor bos.
- Jangan sebar tugas sama ke dua agent. Agent yang tidak kebagian fase itu diam.
- Laporan agent bukan bukti — Shiro verifikasi file/angka sendiri.

## Pembagian agent

- **Toku** — Fase 1 & 2: scan statis, identifikasi engine + file teks, backup, dump/ekstrak + masking placeholder (`__VAR_0__`), kategori dialog/catatan/item/tutorial/ui, buang menu.
- **Fumi** — Fase 3: `do_not_translate.json`, `glossary.json` (termasuk padanan istilah kasual/dewasa 18+ yang seragam), `character_personas.json`.
- **Yaku** — Fase 4: terjemahan batch, ikut glossary + persona + panduan gaya, placeholder utuh, catat progres per batch.
- **qa (Kuro)** — Fase 5: `qa_gate.py` + review kualitas, `qa_result.json` (APPROVED/REVISED/REJECTED), hard fail = variabel/tag beda, ID berubah, UI >120%.
- **Shin** — Fase 6 & 7: unmask, repack ke format asli di staging `output/`, validasi sintaks + ID/variabel, zip, panduan `CARA_PASANG.txt`, laporan.

## Definisi selesai

`output/` berisi folder mod + `.zip` dengan struktur cermin game, panduan pasang + restore dari `backup/` ada, `work/repack_report.json` → 0 error sintaks, laporan statistik (diterjemahkan / di-skip / direvisi QA / gagal manual) ada.
