import json, os, collections

ROOT = r"C:\Ouput Shiro\Multi agent mod bahasa"
W = os.path.join(ROOT, "work")
CH = os.path.join(W, "chunks")
os.makedirs(CH, exist_ok=True)
ex = json.load(open(os.path.join(W, "extracted_strings.json"), encoding="utf-8"))["strings"]
gl = json.load(open(os.path.join(W, "glossary.json"), encoding="utf-8"))
pe = json.load(open(os.path.join(W, "character_personas.json"), encoding="utf-8"))
dnt = json.load(open(os.path.join(W, "do_not_translate.json"), encoding="utf-8"))

# dedupe by masked, urut sesuai kemunculan (asset order)
groups = collections.OrderedDict()
for s in ex:
    groups.setdefault(s["masked"], []).append(s)
print("unique", len(groups), "total", len(ex))

MAX = 180
chunks, cur = [], []
for m, lst in groups.items():
    cur.append((m, lst))
    if len(cur) >= MAX:
        chunks.append(cur); cur = []
if cur: chunks.append(cur)

manifest = []
for i, items in enumerate(chunks, 1):
    cid = f"c{i:02d}"
    assets = sorted(set(x[0]["asset"] for _, x in [(m, l) for m, l in items]))
    out = {"chunk": cid, "assets": assets, "count": len(items), "items": []}
    for m, lst in items:
        s0 = lst[0]
        out["items"].append({"id": s0["id"], "ids": [x["id"] for x in lst], "asset": s0["asset"],
                             "line": s0["line"], "token": s0["token"], "category": s0["category"], "masked": m})
    json.dump(out, open(os.path.join(CH, f"chunk_{cid}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    manifest.append({"chunk": cid, "count": len(items), "ids": sum(len(l) for _, l in items), "chars": sum(len(m) for m, _ in items), "assets": len(assets)})
json.dump(manifest, open(os.path.join(CH, "_manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("chunks", len(chunks))
for m in manifest: print(m)

keep = [t["source"] for t in gl["terms"] if t.get("keep")]
tr = [f"{t['source']} -> {t['target']}" for t in gl["terms"] if not t.get("keep")]
L = []
L.append("# GUIDE TERJEMAHAN — PUBPET.SS (Yaku STEP 4)\n")
L.append("""## Kontrak output
- Tulis file output per chunk: `work/chunks/out_<chunk>.json`, format `{"strings":[{"id":"...","text":"..."}]}`.
- `id` PERSIS sama dengan field `id` item chunk (bukan `ids`).
- `text` = terjemahan Indonesia dari `masked`. TIDAK ADA placeholder di proyek ini.
- 1 string = 1 baris: JANGAN pernah menaruh newline di `text`.
- Tanda kutip di awal/akhir baris WAJIB dipertahankan persis: kalau `masked` mulai dengan `"` maka `text` juga mulai `"`; kalau berakhir `"` maka berakhir `"`.
- Jumlah simbol ♥ dan ❤ WAJIB sama dengan `masked` (posisinya boleh menyesuaikan kalimat).
- Simbol `…`, `~`, `!`, `?`, `—` dan kapitalisasi teriakan (HAAAH, NGAAAH) dipertahankan sesuai emosi.
- Jangan tambah spasi di awal/akhir teks.
- Kategori `dialog`/`narasi` bebas panjang (nggak ada batas UI di proyek ini).

## Gaya (WAJIB)
- Indonesia kasual non-baku, natural, kayak ngobrol: nggak/gak, aja, banget, kok, sih, deh, nih, kan, dong, ya. Hindari 'apakah/tidak/tersebut/merupakan'.
- Konten 18+ diterjemahkan jujur, ekspresif, luwes; jangan disensor, jangan eufemisme aneh, jangan istilah medis.
- Onomatopoeia (Haaah, Nngh, Mmmph, Hic, *slurp*, Chuuuck, Gluck, Smack) dipertahankan apa adanya, jangan diterjemahkan.
- Narasi (token bukan nama karakter, tanpa kutip) = sudut pandang orang pertama 'gue', mengalir kayak pikiran sendiri, kasar-santai.
- Dialog berkutip: ikuti persona pembicara (token di item: `me`=protagonis gue-lu, `alice`=aku-kamu polos-malu, `anto`=gue-lu tomboy-berisik-genit manggil 'Bos', `hetty`=aku-kamu dewasa-genit, dll).
- Nama karakter/tempat/merek & istilah keep JANGAN diterjemahkan walau di tengah kalimat.
- Jangan ubah makna, jangan nambah/kurangi kalimat.

## Istilah WAJIB diterjemahkan (glossary)
""" + "\n".join("- " + x for x in tr) + """

## Istilah WAJIB tetap Inggris (keep)
""" + ", ".join(keep) + """

## Persona karakter
""" + "\n".join(f"- {p['character']}: {p['pronoun']} | {p['style']} {p.get('notes','')}" for p in pe["personas"]) + """

## Catatan
- Token `NEXT` / `BG` / `CG` / pose hanya penanda baris; abaikan, yang diterjemahkan cuma teksnya.
- Nama asset (E_Alice_*, E_Anto_*, E_Hetty_*) = rute cerita: Alice (polos, pelayan kedai), Anto (tomboy ekor binatang), Hetty (wanita bersuami).
""")
open(os.path.join(CH, "GUIDE.md"), "w", encoding="utf-8").write("\n".join(L))
print("guide bytes", os.path.getsize(os.path.join(CH, "GUIDE.md")))
