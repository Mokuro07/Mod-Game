# Engine Report — Peeping Office Worker (Phase 1 & 2, Toku)

Tanggal: 2026-12-19 · Status: **Phase 1 & 2 SELESAI**

## 1. Identitas game

| Item | Nilai |
| --- | --- |
| Game dir (READ-ONLY) | `C:\Games\Hen\Peeping.Office.Worker\Peeping Office Worker\` |
| Executable | `PeepingHG2.exe` (tidak dijalankan, tidak disentuh) |
| Engine | **Unity** — Mono (bukan IL2CPP), `PeepingHG2_Data\Managed\Assembly-CSharp.dll` + 211 DLL |
| Company / Product | `Horny Doge` / `PeepingHG2` (`app.info`) |
| Addressables | v2.7.3, `PeepingHG2_Data\StreamingAssets\aa\` (catalog.bin, catalog.hash, settings.json, 129 bundle di `StandaloneWindows64\`) |
| Sistem teks | **Unity Localization package** — StringTable + SharedTableData (bukan Naninovel, bukan file teks lepas) |
| Audio | FMOD (`Master.bank`, `Voice_ja.bank`, `Voice_zh-TW.bank`) — bukan teks |

Tidak ada teks naratif hardcode di `Assembly-CSharp.dll` (dicek: 70 string UTF-16 berspasi, semuanya log/error developer).

## 2. File sumber teks

| Bundle | Isi | Ukuran |
| --- | --- | --- |
| `localization-string-tables-english_assets_all.bundle` | **18 StringTable `_en`** (sumber terjemahan) | 224.958 B |
| `localization-assets-shared_assets_all.bundle` | 22 SharedTableData (peta `m_Id` → nama key) + sprite/tekstur | 131.634 B |
| `localization-asset-tables-english_assets_all.bundle` | AssetTable (Logo, TutorialPic, MessengerStickers, MessengerPortraits) — isinya referensi sprite, **bukan teks** | 3.756 B |
| `localization-locales_assets_all.bundle` | daftar locale (en, ja, ko, zh-CN, zh-TW) | 2.539 B |

Locale lain (`日本語`, `한국어`, `简体中文`, `繁體中文`) ada tapi **tidak dipakai** — strategi: timpa locale **English** dengan teks Indonesia, user pilih "English" di menu bahasa.

## 3. Backup (sebelum apa pun diubah)

`backup/` (di luar folder game, file asli TIDAK disentuh):

| File | MD5 |
| --- | --- |
| `localization-string-tables-english_assets_all.bundle` | `a6184846f282e6a9e8522de3088b2277` |
| `catalog.bin` | `0da87eb081107c833b824d8d4e63919a` |
| `catalog.hash` | `2d3eb0077919f2aa2c081307fe55801a` |
| `settings.json` | `cfbf317b251d81ca9b5e613caae1a91c` |

## 4. Dump → input/

Skrip: `pipeline/toku_dump_unity.py` (UnityPy, `uv run --with UnityPy python ...`).

- `input/string_tables/<Table>.json` — 18 file, `{"<key>": "<teks English>"}`, total **7.194 entri**.
- `work/string_table_map.json` — peta `id` → `{table, key, m_Id}` (7.194 entri) **wajib buat Shin** (patch `m_Localized` per `m_Id`).

Struktur asset: `MonoBehaviour` StringTable `{m_Name, m_LocaleId, m_SharedData, m_TableData[{m_Id, m_Localized}]}`; nama key diambil dari SharedTableData `{m_Id, m_Key}`.

Entri per tabel (English): `0_001` 1688 · `Ichika` 894 · `Rin` 887 · `Himari` 836 · `UI` 626 · `Messenger` 558 · `Web` 510 · `FinalEpisode` 273 · `Keyword` 224 · `Tasks` 168 · `Item` 152 · `QuestTip` 142 · `X` 138 · `Skill` 54 · `CharacterDataSetting` 24 · `PromotionParty` 20 · `Story_Prologue` 0 · `ClozeNote` 0.

## 5. Ekstraksi & masking → work/extracted_strings.json

Perintah: `python pipeline/toku_extract.py` lalu `python pipeline/toku_classify.py`.

| Angka | Nilai |
| --- | --- |
| Entri dump mentah | 7.194 |
| Terbaca pipeline (`toku_extract.py`) | 7.124 (70 dibuang: tanpa huruf — "???", "1.", angka — atau kosong) |
| **`strings` (diterjemahkan)** | **6.763** — `dialog` 6.679 · `ui` 84 |
| **`skipped_strings` (menu / do-not-translate)** | **361** |
| Gagal | 0 (`failed_files: []`) |
| String dengan placeholder | 426 |
| Total karakter sumber | 370.635 |

Rincian skip: menu/tombol/navigasi/opsi/HUD **243** · label navigasi X (Home, Explore, Follow, dll) **49** · nama karakter **28** (UI) + **23** (tabel CharacterDataSetting) · label menu skill **17** · tombol `tutorial-nextPage` **1**.

Keep/skip per tabel: `0_001` 1672/0 · `Ichika` 894/0 · `Rin` 880/0 · `Himari` 835/0 · `Messenger` 548/0 · `Web` 509/0 · `UI` 326/272 · `FinalEpisode` 271/0 · `Keyword` 224/0 · `Tasks` 166/0 · `Item` 151/0 · `QuestTip` 142/0 · `X` 88/49 · `Skill` 37/17 · `PromotionParty` 20/0 · `CharacterDataSetting` 0/23.

Aturan skip (`pipeline/toku_classify.py`): menu, tombol, tab, settings, save/load, navigasi, nama karakter, judul galeri, label HUD, label menu skill. Yang **diterjemahin** dari tabel UI cuma konten: tutorial, jurnal/lore (`Magnetic_*`, `check_*`, `diagnosis_*`, `Contract_Content_*`), hint galeri, toast, pesan sistem, prompt interaksi.

### Kategori

- `ui` = string tabel UI dengan panjang ≤ 32 char (84 string) → kena batas QA 120%.
- `dialog` = sisanya (6.679) — narasi, dialog, chat Messenger, jurnal, tutorial panjang, deskripsi item, keyword, tip, post X.

### Placeholder

Ke-mask semua jadi `__VAR_n__`, 0 sisa token mentah. Contoh: `{ProtagonistName}` → `__VAR_0__`; `<link=Key_Iori_Name1>Iori Sato</link>` → `__VAR_0__Iori Sato__VAR_1__`; `<color=#8FFCFB>{0}</color>` → 2 token; `\n` → token. **Teks di antara tag tetap diterjemahin** (mis. "cute coworker" di antara `__VAR_0__`/`__VAR_1__`).

## 6. Temuan yang perlu diputuskan (Shiro)

1. **English kurang ~350 key** dibanding SharedTableData / locale zh-TW: `Story_Tutorial` 231 (tabel English kosong total), `ClozeNote` 59 (kosong), plus ~50 tersebar (`UI` 4, `Keyword` 11, `0_001` 10, `Rin` 6, `QuestTip` 4, `Item` 4, `FinalEpisode` 3, `Web` 3, `Himari` 2, `Messenger` 5, `CharacterDataSetting` 1). Di zh-TW tabel `Story_Prologue` (234) dan `ClozeNote` (59) terisi penuh. Opsi: (a) skip — tetap kosong di locale English; (b) tambah entri baru ke StringTable English pakai sumber zh-TW (butuh Yaku terjemah dari Mandarin, di luar scope English sekarang). Default sekarang: **(a) skip**, tidak masuk extracted_strings.
2. **16 entri yatim** di tabel English yang tidak ada di SharedTableData (14 tutorial content di UI + 2 post X) — tetap diekstrak dengan key sintetis `__id_<m_Id>`, bisa di-patch lewat `m_Id`.
3. **`\\n` ganda literal** di `UI::Computer_NoResult` (teks sumber memang berisi dua backslash + n). Di-mask normal; Yaku jangan ubah jumlahnya.

## 7. Catatan buat fase berikutnya

- **Fumi**: daftar nama yang wajib konsisten (dari `skipped_strings` + `CharacterDataSetting`): Iori Sato, Rin Nakano, Himari Kimura, Ichika Takahashi, Ann Shimizu, Taren Saikyuu, Griefer Nolife, Yuki Watanabe, Itsuki Kimura, Ting-Ting, Dr. Wang, Dr. Shiba Inu, Yajuu Senpai, Chairman/CEO, Yorozumi (perusahaan), Guangxin Bank, Society of Sacred Sisters, Gentlemen's Club, Performance System, Investigation Records, dll. Nama tempat juga ada di `FastTravel_Point_*` / `elevator_button_*` / `Monitor_*_Room` (sudah di-skip, tetap English).
- **Yaku**: `text` wajib masih `__VAR_n__`, jumlah & nomor sama persis dengan `masked`. 84 string `category: ui` max 120% panjang `source` (median 19 char → batas ketat, ringkas!). Jangan sentuh `skipped_strings`.
- **QA**: `qa_gate.py` cuma iterasi `extracted_strings.json["strings"]` (6.763) — `skipped_strings` tidak ikut dinilai.
- **Shin**: repack lewat `work/string_table_map.json` (`id` → `table`, `m_Id`); patch `m_Localized` di StringTable asset `localization-string-tables-english_assets_all.bundle` (`save(packer="original")`), lalu patch `catalog.bin` (CRC bundle = 0 + update `m_BundleSize`) dan kirim bundle + `catalog.bin` di paket mod. `catalog.hash` tidak perlu diubah.
