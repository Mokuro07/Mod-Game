"""Merge work/chunks/out_c*.json -> work/translated_draft.json (PUBPET) + laporan validasi."""
import json, os, glob, re, collections

ROOT = r"C:\Ouput Shiro\Multi agent mod bahasa"
W = os.path.join(ROOT, "work")
ex = json.load(open(os.path.join(W, "extracted_strings.json"), encoding="utf-8"))["strings"]
gl = json.load(open(os.path.join(W, "glossary.json"), encoding="utf-8"))

trans = {}
for f in sorted(glob.glob(os.path.join(W, "chunks", "out_c*.json"))):
    try:
        d = json.load(open(f, encoding="utf-8"))
    except Exception as e:
        print("BAD JSON", f, e); continue
    for s in (d["strings"] if isinstance(d, dict) else d):
        if s.get("id") and isinstance(s.get("text"), str):
            trans[s["id"]] = s["text"]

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

errs = collections.defaultdict(list)
def word_re(t): return re.compile(r"(?<![A-Za-z])" + re.escape(t) + r"(?![A-Za-z])", re.I)
for s in ex:
    t = trans.get(s["id"])
    if t is None: continue
    i, m = s["id"], s["masked"]
    if not t.strip(): errs["EMPTY"].append(i); continue
    if "\n" in t or "\r" in t: errs["NEWLINE"].append(i)
    if m.startswith('"') != t.startswith('"'): errs["QUOTE_START"].append(i)
    if m.endswith('"') != t.endswith('"'): errs["QUOTE_END"].append(i)
    if t != t.strip(): errs["WS"].append(i)
    for sym in ("♥", "❤"):
        if m.count(sym) != t.count(sym): errs["SYM"].append((i, sym, m.count(sym), t.count(sym)))
    if t == m and len(m) > 25: errs["IDENTIK"].append(i)
    for term in gl["terms"]:
        if term.get("keep"): continue
        if word_re(term["source"]).search(m) and term["target"].lower() not in t.lower():
            errs["GLOSSARY"].append((i, term["source"], term["target"]))

for k, v in errs.items(): print(k, len(v), v[:4])
out = {"strings": [{"id": s["id"], "text": trans[s["id"]]} for s in ex if s["id"] in trans]}
json.dump(out, open(os.path.join(W, "translated_draft.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("written translated_draft.json", len(out["strings"]))
json.dump({"missing": missing, "errors": {k: v[:400] for k, v in errs.items()}},
          open(os.path.join(W, "chunks", "_merge_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
