# Mod Bahasa — Lokalisasi Game (Bahasa Indonesia)

Semua proyek mod bahasa ada di sini. Root: `C:\Ouput Shiro\Mod-Game\Bahasa` (di repo GitHub: folder `Bahasa/`).
Shortcut lama `C:\Ouput Shiro\Mod Bahasa` masih jalan (junction ke folder ini).

## Struktur

```
Mod-Game\
  Bahasa\
    docs\pipeline.md     kontrak data + perintah pipeline (shared)
    docs\brief.md        brief proyek yang lagi dikerjain
    pipeline\            skrip deterministik (Toku extract, QA gate, Shin repack/pack)
    PUBPET.SS\           proyek 1 — Unity Mono, resources.assets  ✅ selesai
    PeepingOfficeWorker\ proyek 2 — Unity Addressables            ✅ selesai
```

Isi tiap folder proyek: `input\` (bahan), `work\` (JSON antar-fase), `output\` (folder mod + .zip), `backup\` (file asli).

## Proyek selesai

| Proyek | Game asli | Zip siap pasang |
| --- | --- | --- |
| PUBPET.SS | `C:\Games\Hen\PUBPET.SS` | `PUBPET.SS\output\PUBPET_SS_ModBahasa_ID.zip` |
| Peeping Office Worker | `C:\Games\Hen\Peeping.Office.Worker\Peeping Office Worker` | `PeepingOfficeWorker\output\PeepingOfficeWorker_ModBahasa_ID.zip` |

## Mulai proyek baru

1. Bikin folder `C:\Ouput Shiro\Mod-Game\Bahasa\<NamaGame>\` + subfolder `input`, `work`, `output`, `backup`.
2. Tulis ulang `docs\brief.md`: goal, path game asli, panduan gaya, batasan, langkah 1-7.
3. Di ruang Bot Mode `Mod Bahasa Indo`: sebut Shiro + path brief. Alur gate tetap: Toku → Fumi → Yaku → QA → Shin.
4. Skrip pipeline dipanggil dengan `--work "<NamaGame>\work"` dll (lihat `docs\pipeline.md`); skrip khusus game (Unity/Addressables) contohnya `pipeline\toku_extract_pubpet.py`, `shin_repack_assets.py`, `shin_pack_pubpet.py`.

## Tim (ruang Bot Mode: **Mod Bahasa Indo**)

| Agent | Profil | Tugas | Output |
| --- | --- | --- | --- |
| Shiro | `default` | orkestrator, gatekeeping, lapor bos | `docs\brief.md` |
| Toku (解) | `toku` | ekstrak string + masking placeholder | `work\extracted_strings.json` |
| Fumi (文) | `fumi` | glosarium + persona karakter | `work\glossary.json`, `work\character_personas.json` |
| Yaku (訳) | `yaku` | terjemahan Indonesia | `work\translated_draft.json` |
| QA (Kuro) | `qa` | QA (aturan lokalisasi) | `work\qa_result.json` |
| Shin (真) | `shin` | unmask, repack, validasi sintaks, zip | `output\` + `work\repack_report.json` |

Urutan: **Toku → Fumi → Yaku → QA → Shin**. REJECTED balik ke Yaku, maksimal 2 putaran.

Kontrak data lengkap: `docs\pipeline.md`.
