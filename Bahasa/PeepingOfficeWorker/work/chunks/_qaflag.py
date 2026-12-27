import json, os, collections
ROOT = r"C:\Ouput Shiro\Multi agent mod bahasa\work"
g = json.load(open(os.path.join(ROOT, "qa_gate.json"), encoding="utf-8"))
print(g.get("summary"))
res = g["results"]
flag = [r for r in res if r["status"] == "FLAG"]
print("flag", len(flag))
c = collections.Counter()
for r in flag:
    for i in r.get("issues", []):
        c[i.split(":")[0][:40]] += 1
for k, v in c.most_common(20): print(v, k)
with open(os.path.join(ROOT, "chunks", "_qa_flag.txt"), "w", encoding="utf-8") as f:
    for r in flag:
        f.write(f"{r['id']} | {r['issues']}\n  SRC {r.get('source','')[:160]!r}\n  FIN {r.get('final_text','')[:160]!r}\n")
