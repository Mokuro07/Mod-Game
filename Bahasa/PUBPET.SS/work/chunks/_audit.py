import json, os, re, collections
W = r"C:\Ouput Shiro\Multi agent mod bahasa\work"
ex = json.load(open(os.path.join(W, "extracted_strings.json"), encoding="utf-8"))["strings"]
gl = json.load(open(os.path.join(W, "glossary.json"), encoding="utf-8"))
d = {s["id"]: s["text"] for s in json.load(open(os.path.join(W, "translated_draft.json"), encoding="utf-8"))["strings"]}
def w(t): return re.compile(r"(?<![A-Za-z])" + re.escape(t) + r"(?![A-Za-z])", re.I)
miss = collections.defaultdict(list)
for s in ex:
    t = d.get(s["id"], "")
    for term in gl["terms"]:
        if term.get("keep"): continue
        if w(term["source"]).search(s["masked"]) and term["target"].lower() not in t.lower():
            miss[term["source"]].append((s["id"], s["masked"][:110], t[:110]))
with open(os.path.join(W, "chunks", "_audit.txt"), "w", encoding="utf-8") as f:
    for k, v in sorted(miss.items(), key=lambda kv: -len(kv[1])):
        tg = [t["target"] for t in gl["terms"] if t["source"] == k][0]
        f.write(f"\n## {k} -> {tg} ({len(v)})\n")
        for i, a, b in v[:6]:
            f.write(f"  {i}\n    SRC {a!r}\n    OUT {b!r}\n")
print("terms", len(miss), "total", sum(len(v) for v in miss.values()))
for k, v in sorted(miss.items(), key=lambda kv: -len(kv[1])): print(len(v), k)
