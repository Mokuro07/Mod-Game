# Engine Report — PUBPET.SS (Phase 1, Toku)

Tanggal: 2026-12-26 · Status: **Phase 1 SELESAI** (belum ada file game yang diubah)

## 1. Identitas game

| Item | Nilai |
| --- | --- |
| Game dir (READ-ONLY) | `C:\Games\Hen\PUBPET.SS\` — exe `PUBPET\PUBPETS.exe` (tidak dijalankan) |
| Engine | **Unity Mono** (bukan IL2CPP): `PUBPETS_Data\Managed\Assembly-CSharp.dll` + 119 DLL |
| Company / Product | `NEKOUJI` / `PUBPETS` (`app.info`) · namespace kode: `Blackjack_Game.*` |
| Build | Unity 6-era, TextMeshPro, DOTween, Spine, Visual Scripting |
| Addressables / StreamingAssets | **TIDAK ADA** — teks ada di dalam `resources.assets` + scene `level1..5` |
| Total data | ±2.1 GB, mayoritas `.resS` (audio/tekstur 700 MB + 763 MB) — tidak dibaca |

## 2. Sumber teks (hasil scan statis UnityPy)

### 2.1 Sumber utama — skrip dialog (TextAsset di `resources.assets`)

`resources.assets` (2,6 MB) berisi **624 TextAsset** = **124 skrip × 5 bahasa**:

| Prefix | Bahasa | Jumlah | Ukuran total |
| --- | --- | --- | --- |
| `E_` | **English (SUMBER TERJEMAHAN)** | 124 | 293.278 B |
| `J_` | 日本語 | 124 | — |
| `K_` | 한국어 | 124 | — |
| `C1_` | 简体中文 | 124 | — |
| `C2_` | 繁體中文 | 124 | — |

Nama skrip: `<Lang>_<Heroine>_CG_<nn>_<part>` — `Alice_CG_01_1..10_4`, `Anto_CG_01_1..10_4`, `Hetty_CG_01_1..10_4` (3 heroine × 40 file + 4 lain = 124). Plus 2 TextAsset non-cerita (`BillingMode`, tabel line-breaking TMP).

**Format skrip** (per file, CRLF, diawali BOM `\ufeff`):
```
CG                                     <- baris token (perintah/speaker), TANPA spasi
I greeted the other adventurers...     <- baris teks (yang diterjemahin)
--------------------NEXT--------------------   <- token pemisah scene
anto
"Morning, everyone! Fancy meeting you all here!"
```
- Baris token = `^[A-Za-z0-9_\-]+$` (tanpa spasi): `BG`, `CG`, `BG_Black`, `--------------------NEXT--------------------`, lokasi (`DungeonCorridor`, `Town`, `Hetty_Home`), speaker (`anto`, `alice`, `hetty`, `Me`, `me`, `npc_1`, `NPC_1`, `Anto_02`, `Hetty_07`, `Alice_05`, `Anto_CG_01_Loop_moanLoud` …) → **tidak diterjemahin, posisi baris tidak boleh berubah**.
- Baris teks = sisanya → diterjemahin. Bisa narasi (`BG`/`NEXT`) atau dialog (speaker).
- **Statistik English**: 124 file · 6.799 baris · **3.399 baris token** · **3.400 baris teks** · 247.546 karakter · 3.372 teks unik (21 dobel) · 0 baris kosong.
- **Tidak ada placeholder/tag** (`{0}`, `<color>`, `\n` literal) di skrip naratif — cuma `♥`, `…`, `—`, kutip `" "`. Masking di Phase 2 praktis nol (tetap dijalankan buat jaga-jaga).
- ⚠️ **1 file anomali**: `E_Anto_CG_01_3` 95 baris (ganjil) — pasangan token/teks bergeser mulai baris 40 (token `anto` ada di indeks ganjil). Semua 5 bahasa punya anomali identik (95 baris), jadi ini bawaan game. **Deteksi token wajib pakai pola isi baris, bukan urutan genap/ganjil.** Teks di posisi 40 dst tetap harus diterjemahin di index yang sama.

### 2.2 Sumber sekunder — teks TMP di dalam scene (`level1..5`)

Scene berisi komponen TextMeshPro (`m_text` = string length-prefixed di data MonoBehaviour). MonoBehaviour **tidak punya type tree** (UnityPy cuma bisa baca `m_GameObject/m_Enabled/m_Script/m_Name`), jadi dibaca lewat scan string length-prefixed UTF-8:

| Scene | Kandidat string unik | EN | Isi EN |
| --- | --- | --- | --- |
| level1 | 72 | ~20 | menu/settings (`Load Game`, `Master Volume`, `Operation Setting`, `Quit Game`), nama studio (`NEKOUJI Studio`, `FT Girl Studio`), `Please enter the protagonist's name` |
| level2 | 186 | ~50 | **konten**: line dealer blackjack (`"Ngh…♡ I lost again…"`, `"Master… hold me… right now♡"`), aturan/tutorial blackjack (`Blackjack Game Steps and Betting Options…`), nama item/efek (`Divination Crystal → …`, `Magic Eye Potion → Shuffle the Deck`, `Lucky Coin → Your points +1`) |
| level3 | 25 | ~5 | `CONGRATULATIONS!`, `Dominated in {XXX} Days`, ` Alice Route Complete `, nama item (`Dragonflame Ale`, `Forest Berry Spirit`) |
| level4 | 40 | ~8 | nama minuman bar (`Wolfbane Brew`, `Rose Wine of Dusk`), `Secret Recipe Shop`, `Guests Served:` |
| level5 | 51 | ~15 | item/cheat blackjack (`White Chess Piece → Female Dealer Points +5`, `Magic Eye Stone → …`) |

Total kandidat 374 unik: EN 98, KO 164, JA 77, ZH 35 (tiap teks punya objek TMP per bahasa; terdeteksi juga nama class `Blackjack_Game.UIManager`, `BarCounterManager`, `RecipeManager`, `DialogSystem`, `ImageManager` yang bukan teks terjemahan).

**Kendala**: karena tanpa type tree, edit teks scene = patch in-place di `level*.assets`; panjang UTF-8 hasil harus ≤ panjang asli (padding spasi) atau ukuran objek berubah. Belum diuji.

### 2.3 Bukan sumber teks

`sharedassets2/3/5.assets` TextAsset = data Spine (`.skel` JSON + `.atlas`) — bukan teks game. `globalgamemanagers.assets` = MonoScript (1.399 class). `Assembly-CSharp.dll` = log/error developer saja. `Resources/` = aset builtin Unity.

## 3. Backup (sebelum modifikasi apa pun)

`backup/` (di luar folder game; file asli belum disentuh):

| File | MD5 |
| --- | --- |
| `resources.assets` | `ae4ab95908abaa1f9e90ef6248dd01fb` |
| `level1` | `c67d1b6262df413505ea7fd273e72f3c` |
| `level2` | `4142b401348d9b47e33bafe444a373df` |
| `level3` | `37e9367f0d4dccfcece1ff2dfa5e425e` |
| `level4` | `439f5c537934a440e1172d1bea8d1846` |
| `level5` | `57c2ba425837e58709339aec61e3171f` |

`resources.assets.resS` / `sharedassets*.resS` / `sharedassets*.assets` tidak di-backup: tidak akan disentuh (semua teks inline di `resources.assets` + scene).

## 4. Uji round-trip patch (feasibility)

`resources.assets` → load UnityPy → ganti `m_Script` TextAsset `E_Alice_CG_01_2` (teks lebih panjang dari asli) → `obj.save()` → tulis file → load ulang: **624 TextAsset utuh, 1.011 objek utuh, teks baru kebaca, ukuran file +52 B**. Patch TextAsset dengan panjang berubah **aman**. (Tes di folder scratch, bukan di `output/`.)

## 5. Catatan buat fase berikutnya

- **Phase 2 (Toku)**: dump 124 `E_*` → `input/scripts/<Name>.json` (key = index baris teks, mis. `L0001`) + `work/script_line_map.json` (`id` → `{path_id, name, line_index, token_sebelum}`). Kategori: token speaker → `dialog`; token `BG`/`CG`/`NEXT`/lokasi → `narasi`. Placeholder map tetap dibuat (`work/placeholder_map.json`) walau nyaris kosong.
- **Keputusan buat Shiro/bos**: teks TMP di scene (98 kandidat EN, ~60 di antaranya konten: line dealer blackjack, aturan main, nama item/minuman) — mau dikejar juga atau skip dulu? Kalau dikejar, butuh patch in-place `level*.assets` (batas panjang = panjang asli) dan masuk fase terpisah setelah alur TextAsset kelar.
- **Fumi**: karakter = Alice, Anto (Amber), Hetty + NPC; lokasi = Drunken Dog Tavern, dungeon (`DungeonCorridor`), `Town`, `Hetty_Home`; istilah game = Blackjack, chips, bet, dealer, CG, dungeon, adventurer, dll.
- **Shin**: repack = patch `m_Script` TextAsset di `resources.assets` (pertahankan BOM + CRLF + jumlah baris + posisi token), lalu kirim `resources.assets` di paket mod (tanpa `catalog.bin`, tanpa CRC gate karena bukan Addressables).
