import json, os, collections, re
ROOT = r"C:\Ouput Shiro\Multi agent mod bahasa\work"
g = json.load(open(os.path.join(ROOT, "qa_gate.json"), encoding="utf-8"))
flag = [r for r in g["results"] if r["status"] == "FLAG"]
gl_flag = [r for r in flag if any("glosarium" in i.lower() for i in r["issues"])]
print("glossary flags", len(gl_flag))
terms = collections.Counter()
for r in gl_flag:
    for i in r["issues"]:
        m = re.search(r"glosarium[^:]*:\s*(.*)", i, re.I)
        if m: terms[m.group(1)[:60]] += 1
for k, v in terms.most_common(25): print(v, "|", k)
with open(os.path.join(ROOT, "chunks", "_qa_gl.txt"), "w", encoding="utf-8") as f:
    for r in gl_flag:
        f.write(f"{r['id']}\n  IS {r['issues']}\n  SRC {r.get('source','')[:140]!r}\n  FIN {r.get('final_text','')[:140]!r}\n")
