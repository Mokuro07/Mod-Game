# Kontrak Pipeline Mod Bahasa

Root: `C:\Ouput Shiro\Mod Bahasa` (disingkat `ROOT` di bawah). Semua proyek mod bahasa tinggal di sini.

```
ROOT\
  docs\pipeline.md        kontrak ini
  docs\brief.md           brief proyek yang lagi jalan
  pipeline\               skrip deterministik (Toku, QA gate, Shin)
  <Proyek>\               satu folder per game, mis. PUBPET.SS\ , PeepingOfficeWorker\
    input\ work\ output\ backup\
```

Di bawah, `PROYEK` = folder proyek yang lagi dikerjain (`ROOT\<Proyek>`); path `work/...`, `input/...`, `output/...`, `backup/...` relatif ke `PROYEK`. Skrip pipeline dipanggil dengan `--work PROYEK/work --input PROYEK/input --output PROYEK/output --backup PROYEK/backup` (default skrip = `ROOT/work` dkk — jangan dipakai kalau nggak mau nyampur antar proyek).

## Alur

```
input/ ──Toku──▶ work/extracted_strings.json
                     │
                  Fumi ──▶ work/glossary.json + work/character_personas.json
                     │
                  Yaku ──▶ work/translated_draft.json
                     │
                   QA  ──▶ qa_gate.py (work/qa_gate.json) ──▶ work/qa_result.json
                     │                    └─ REJECTED ──▶ balik ke Yaku (maks 2x)
                     ▼
                  Shin ──▶ shin_repack.py ──▶ output/ + work/repack_report.json
```

## 0. Brief (Shiro)

`docs/brief.md`: goal, folder input, bahasa target, catatan gaya, batas. Semua agent baca ini dulu.

## 1. Toku — ekstraksi

```bash
python "ROOT/pipeline/toku_extract.py" --input "PROYEK/input" --work "PROYEK/work"
```

`work/extracted_strings.json`:

```json
{
  "source_files": ["ui.json", "quest.po"],
  "count": 2,
  "strings": [
    {
      "id": "ui.json::dialog.0.text",
      "file": "ui.json",
      "key": "dialog.0.text",
      "source": "Hello, {player_name}!",
      "masked": "Hello, __VAR_0__!",
      "placeholders": ["{player_name}"],
      "category": "dialog"
    }
  ],
  "failed_files": []
}
```

- `id` = `<file>::<key>` → **tidak boleh berubah** oleh agent lain.
- `placeholders[i]` ↔ token `__VAR_i__` di `masked`.
- `category`: `ui` (kena batas panjang 120% sumber) atau `dialog`. Heuristik dari nama key; boleh dikoreksi manual di file ini.
- Key yang di-skip (nama aset/ID): `id key file path icon sprite prefab asset audio sound texture image model anim tag type category lang speaker`.

## 2. Fumi — glosarium + persona

`work/glossary.json`:

```json
{"terms": [
  {"source": "Iron Sword", "target": "Pedang Besi", "keep": false},
  {"source": "Mana", "target": "Mana", "keep": true}
]}
```

`keep: true` = istilah dipertahankan apa adanya (Inggris). `keep: false` = wajib diterjemahkan jadi `target`.

`work/character_personas.json`:

```json
{"personas": [
  {"character": "Alice", "pronoun": "aku-kamu", "style": "santai, rame, sering pakai seru", "notes": ""},
  {"character": "Raja", "pronoun": "hamba-tuanku", "style": "baku kerajaan, formal", "notes": ""}
]}
```

`character` harus sama dengan nilai `speaker`/nama karakter yang muncul di teks (kalau ada).

## 3. Yaku — terjemahan

`work/translated_draft.json`:

```json
{"strings": [{"id": "ui.json::dialog.0.text", "text": "Halo, __VAR_0__!"}]}
```

Aturan keras:
1. Semua `id` dari `extracted_strings.json` wajib ada, `id` persis sama.
2. `text` **wajib masih pakai mask** `__VAR_n__` — jangan diganti jadi `{player_name}` dsb. Jumlah dan nomornya harus sama dengan `masked` di sumber.
3. Teks `category: "ui"` maksimal 120% panjang `source` (atau `max_chars` kalau ada).
4. Ikuti `glossary.json` + `character_personas.json`. Terjemahan natural buat gamer Indonesia, bukan literal.

## 4. QA — validasi

Langkah 1 (deterministik):

```bash
python "ROOT/pipeline/qa_gate.py" --work "PROYEK/work"     # exit 1 = ada REJECT
```

`work/qa_gate.json`: `{"summary": {...}, "results": [{"id", "status": "PASS|FLAG|REJECT", "issues": [...], "final_text": <unmasked>, "source", "category"}]}`

Langkah 2 (QA agent): putuskan tiap string, tulis `work/qa_result.json`:

```json
{"results": [
  {"id": "dialog_042", "status": "APPROVED", "final_text": "Halo, __VAR_0__!", "issues_found": []},
  {"id": "ui.json::ui.btn_start", "status": "REVISED", "final_text": "Mulai", "issues_found": ["UI kepanjangan 34 > 12 char, dipendekin"]},
  {"id": "ui.json::dialog.3.text", "status": "REJECTED", "final_text": "", "issues_found": ["__VAR_1__ hilang"]}
]}
```

- `final_text` **wajib versi MASKED** (masih ada `__VAR_n__`), bukan `final_text` unmasked dari `qa_gate.json`.
- `status`: `APPROVED` (lulus apa adanya) / `REVISED` (QA perbaiki sendiri) / `REJECTED` (harus diterjemahin ulang Yaku).
- Semua `id` dari `extracted_strings.json` wajib ada di `results`.

### Aturan QA (dari PRD bagian 3)

**A. Integritas teknis — hard fail (`REJECTED`):**
1. Jumlah & jenis variabel/tag (`{0}`, `{name}`, `\n`, `<color=red>`, `[b]`, `%s`, `%d`, `$var`) hasil terjemahan **sama persis** dengan sumber.
2. ID string / struktur key tidak berubah sama sekali.
3. Teks `ui` maksimal 120% panjang sumber (atau `max_chars`).

**B. Kualitas — soft (`REVISED`):**
4. Patuh `glossary.json`.
5. Konsistensi persona/gaya bicara (`aku/kamu`, `gue/lu`, `saya/Anda`, `hamba/tuanku`) sesuai `character_personas.json`.
6. Natural & idiom: tolak terjemahan literal kaku ("Piece of cake" ≠ "Sepotong kue" → "Gampang banget").

**C. Loop:** ada `REJECTED` → handoff ke Yaku dengan daftar `id` + alasan. Maksimal **2 putaran**. Masih gagal → lapor bos, jangan loop.

## 5. Shin — repack + validasi

```bash
python "ROOT/pipeline/shin_repack.py" --input "PROYEK/input" --work "PROYEK/work" --output "PROYEK/output"
# game Unity/Addressables: skrip khusus per game (lihat pipeline/toku_extract_pubpet.py, shin_repack_assets.py, shin_pack_pubpet.py)
```

- Baca `extracted_strings.json` + `qa_result.json`; ambil `APPROVED`/`REVISED`; cek ulang aturan keras; unmask `__VAR_n__` → placeholder asli; tulis file asli ke `output/<path sama>`.
- File non-teks di `input/` disalin apa adanya.
- Validasi sintaks: file hasil di-parse ulang dan tiap string dibandingkan dengan teks final (`verify`), plus `json.loads`/XML parser/csv reader sesuai format.
- `work/repack_report.json`: `{"summary": {"files_ok", "files_failed", "strings_written", "strings_skipped", "non_text_copied"}, "files": [...], "skipped": [...]}`.
- Sukses = `files_failed == 0` dan `strings_skipped == 0`.

## Format yang didukung

`.json` (nested, semua string leaf), `.csv` (kolom 1 = key), `.po` (msgid/msgstr satu baris), `.xml` (text node elemen), `.txt` (satu string per baris).

Placeholder yang dilindungi: `{...}`, `{{...}}`, `%s %d %i %f %1$s %%`, `\n \t \r`, `<tag ...>`, `[b] [i] [color=..] [size=..] [url] ...`, `$var ${var}`.

## File kerja

| File | Dibuat oleh | Dipakai oleh |
| --- | --- | --- |
| `docs/brief.md` | Shiro | semua |
| `work/extracted_strings.json` | Toku | Fumi, Yaku, QA, Shin |
| `work/glossary.json` | Fumi | Yaku, QA |
| `work/character_personas.json` | Fumi | Yaku, QA |
| `work/translated_draft.json` | Yaku | QA |
| `work/qa_gate.json` | `qa_gate.py` | QA |
| `work/qa_result.json` | QA | Shin |
| `work/repack_report.json` | `shin_repack.py` | Shiro, bos |
