"""Merge work/chunks/out_c*.json -> work/translated_draft.json (expand id duplikat) + laporan validasi."""
import json, os, re, glob, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, "work")
ex = json.load(open(os.path.join(W, "extracted_strings.json"), encoding="utf-8"))["strings"]
gl = json.load(open(os.path.join(W, "glossary.json"), encoding="utf-8"))
VAR = re.compile(r"__VAR_\d+__")
BAD = re.compile(r"\{[^}]*\}|%[sdif]|<[^>]+>|\[/?[a-zA-Z][^\]]*\]|\$\{?[A-Za-z_]")

# kumpulkan output
trans = {}
for f in sorted(glob.glob(os.path.join(W, "chunks", "out_c*.json"))):
    try:
        d = json.load(open(f, encoding="utf-8"))
    except Exception as e:
        print("BAD JSON", f, e); continue
    for s in (d["strings"] if isinstance(d, dict) else d):
        if s.get("id") and isinstance(s.get("text"), str):
            trans[s["id"]] = s["text"]

# expand duplikat: id yang belum ada tapi masked-nya sama dengan id lain yang sudah diterjemah
by_masked = {}
for s in ex:
    by_masked.setdefault(s["masked"], []).append(s["id"])
filled = 0
for m, ids in by_masked.items():
    hit = next((trans[i] for i in ids if i in trans), None)
    if hit is None: continue
    for i in ids:
        if i not in trans:
            trans[i] = hit; filled += 1

missing = [s["id"] for s in ex if s["id"] not in trans]
print("translated ids", len(trans), "filled dup", filled, "missing", len(missing))

errs = {"VAR": [], "BADTOKEN": [], "NEWLINE": [], "UILONG": [], "EMPTY": []}
keep_false = [t for t in gl["terms"] if not t.get("keep")]
gl_miss = []
for s in ex:
    t = trans.get(s["id"])
    if t is None: continue
    i, m = s["id"], s["masked"]
    if not t.strip():
        errs["EMPTY"].append(i); continue
    if VAR.findall(t) != VAR.findall(m):
        errs["VAR"].append((i, VAR.findall(m), VAR.findall(t)))
    b = BAD.search(VAR.sub("", t))
    if b: errs["BADTOKEN"].append((i, b.group(0)))
    if t.count("\n") != s["source"].count("\n"):
        errs["NEWLINE"].append((i, s["source"].count("\n"), t.count("\n")))
    if s["category"] == "ui" and len(t) > 1.2 * len(s["source"]):
        errs["UILONG"].append((i, len(t), round(1.2 * len(s["source"]))))
    low = s["source"].lower(); tl = t.lower()
    for term in keep_false:
        src = term["source"]
        if len(src) > 3 and src.lower() in low and term["target"].lower() not in tl:
            gl_miss.append((i, src, term["target"]))

for k, v in errs.items():
    print(k, len(v), v[:5])
print("GLOSSARY_MISS", len(gl_miss), gl_miss[:15])

out = {"strings": [{"id": s["id"], "text": trans[s["id"]]} for s in ex if s["id"] in trans]}
json.dump(out, open(os.path.join(W, "translated_draft.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("written translated_draft.json", len(out["strings"]))
json.dump({"missing": missing, "errors": errs, "glossary_miss": gl_miss[:300]},
          open(os.path.join(W, "chunks", "_merge_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
