import json, os, re, collections
ROOT = r"C:\Ouput Shiro\Multi agent mod bahasa"
W = os.path.join(ROOT, "work")
ex = json.load(open(os.path.join(W, "extracted_strings.json"), encoding="utf-8"))["strings"]
gl = json.load(open(os.path.join(W, "glossary.json"), encoding="utf-8"))
draft = {s["id"]: s["text"] for s in json.load(open(os.path.join(W, "translated_draft.json"), encoding="utf-8"))["strings"]}

def word_re(t):
    return re.compile(r"(?<![A-Za-z])" + re.escape(t) + r"(?![A-Za-z])", re.I)

miss = collections.defaultdict(list)
for s in ex:
    t = draft.get(s["id"], "")
    stripped = s["source"]
    for p in s["placeholders"]:
        stripped = stripped.replace(p, "")
    for term in gl["terms"]:
        if term.get("keep"): continue
        src, tgt = term["source"], term["target"]
        if not word_re(src).search(stripped): continue
        if tgt.lower() in t.lower(): continue
        miss[src].append((s["id"], s["source"][:120], t[:120]))
rows = sorted(miss.items(), key=lambda kv: -len(kv[1]))
with open(os.path.join(W, "chunks", "_audit.txt"), "w", encoding="utf-8") as f:
    f.write(f"real miss total {sum(len(v) for v in miss.values())} terms {len(miss)}\n")
    for k, v in rows:
        tg = [t["target"] for t in gl["terms"] if t["source"] == k][0]
        f.write(f"\n## {k} -> {tg} ({len(v)})\n")
        for i, s, t in v[:8]:
            f.write(f"  {i}\n    SRC {s!r}\n    OUT {t!r}\n")
print("done", sum(len(v) for v in miss.values()), "terms", len(miss))
