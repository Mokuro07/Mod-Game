import json, os, collections

ROOT = r"C:\Ouput Shiro\Multi agent mod bahasa"
ex = json.load(open(os.path.join(ROOT,"work","extracted_strings.json"),encoding="utf-8"))["strings"]
gl = json.load(open(os.path.join(ROOT,"work","glossary.json"),encoding="utf-8"))
pe = json.load(open(os.path.join(ROOT,"work","character_personas.json"),encoding="utf-8"))

# dedupe by masked
groups = collections.OrderedDict()
for s in ex:
    groups.setdefault(s["masked"], []).append(s)
print("unique", len(groups), "total", len(ex))

# chunk per table, max ~200 unique per chunk
by_table = collections.OrderedDict()
for m, lst in groups.items():
    by_table.setdefault(lst[0]["table"], []).append((m, lst))

MAX = 200
chunks = []
for t, items in by_table.items():
    cur = []
    for it in items:
        cur.append(it)
        if len(cur) >= MAX:
            chunks.append((t, cur)); cur = []
    if cur: chunks.append((t, cur))

manifest = []
for i, (t, items) in enumerate(chunks, 1):
    cid = f"c{i:02d}"
    out = {"chunk": cid, "table": t, "count": len(items), "items": []}
    for m, lst in items:
        cats = sorted(set(x["category"] for x in lst))
        out["items"].append({
            "id": lst[0]["id"],
            "ids": [x["id"] for x in lst],
            "key": lst[0]["key"],
            "category": cats[0] if len(cats)==1 else "/".join(cats),
            "masked": m,
        })
    json.dump(out, open(os.path.join(ROOT,"work","chunks",f"chunk_{cid}.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
    manifest.append({"chunk": cid, "table": t, "count": len(items), "ids": sum(len(l) for _,l in items), "chars": sum(len(m) for m,_ in items)})

json.dump(manifest, open(os.path.join(ROOT,"work","chunks","_manifest.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("chunks", len(chunks), "total unique", sum(m["count"] for m in manifest))
for m in manifest: print(m)

# guide
keep = [f"{t['source']}" for t in gl["terms"] if t.get("keep")]
tr = [f"{t['source']} -> {t['target']}" for t in gl["terms"] if not t.get("keep")]
lines = []
lines.append("# GUIDE TERJEMAHAN (Yaku Phase 4) — WAJIB DIBACA SEBELUM MENERJEMAHKAN\n")
lines.append("""## Kontrak output
- File output per chunk: `work/chunks/out_<chunk>.json`, format `{"strings":[{"id":"...","text":"..."}]}`.
- `id` PERSIS sama dengan `id` item (field `id` di chunk, bukan `ids`).
- `text` = terjemahan Indonesia dari `masked`, MASIH PAKAI MASK `__VAR_n__` — jangan diganti `{...}`/`<...>`/`\\n`.
- Jumlah & nomor `__VAR_n__` WAJIB sama persis dengan yang ada di `masked` (termasuk urutan).
- Jangan tambah/hapus baris newline asli (U+000A) — kalau `masked` multi-baris, terjemahan juga harus punya jumlah newline sama.
- Kategori `ui`: panjang `text` maksimal 120% panjang `masked` (hitung pakai len() python) — ringkas.
- Kategori `dialog`: bebas panjang, tapi jangan bertele-tele.
- Field `ids` di chunk = semua id yang memakai teks yang sama; cukup terjemahkan `id` utama, nanti di-expand otomatis.

## Gaya
- Indonesia santai-natural buat gamer; BUKAN terjemahan literal. Idiom disesuaikan ("Piece of cake" -> "Gampang banget").
- Teks berkutip `"..."` = dialog; tanpa kutip = narasi (protagonis orang pertama, pakai 'aku').
- Umpatan: fuck/fucking -> 'bangsat'/'keparat'/'ngentot' sesuai konteks; jangan dilunakkan.
- Onomatopoeia erotis (Hyaaah, Mmmph, Gnnnh, *slurp*, *squelch*, *moan* dll): PERTAHANKAN apa adanya, jangan diterjemahkan.
- Sapaan rekan kerja 'aku-kamu'; Griefer & Rin 'gue-lu'/'aku-kamu' sesuai persona; atasan formal 'saya-Anda'.
- Teks placeholder `__VAR_0__` kadang berisi nama/tag/nilai — biarkan apa adanya, jangan diterjemahkan.

## Istilah WAJIB diterjemahkan (glossary)
""" + "\n".join("- " + x for x in tr) + """

## Istilah WAJIB tetap Inggris (keep)
""" + ", ".join(keep) + """

## Persona karakter (ringkas)
""" + "\n".join(f"- {p['character']}: {p['pronoun']} | {p['style']} {p.get('notes','')}" for p in pe["personas"]) + """

## Catatan tabel
- `0_001` = cerita utama/awal; `Ichika`, `Rin`, `Himari`, `FinalEpisode` = rute karakter; `Messenger` = chat; `Web` = situs web in-game; `X` = postingan medsos; `Item`, `Skill`, `Tasks`, `QuestTip`, `Keyword`, `PromotionParty`, `UI` = informasi game.
- Jangan menerjemahkan: nama karakter/tempat/merek (lihat daftar keep), label menu/tombol.
""")
open(os.path.join(ROOT,"work","chunks","GUIDE.md"),"w",encoding="utf-8").write("\n".join(lines))
print("guide chars", os.path.getsize(os.path.join(ROOT,"work","chunks","GUIDE.md")))
