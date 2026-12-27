import json, glob, os, re
ROOT = r"C:\Ouput Shiro\Multi agent mod bahasa\work\chunks"
n = 0
for f in sorted(glob.glob(os.path.join(ROOT, "out_c*.json"))):
    d = json.load(open(f, encoding="utf-8")); ch = False
    for s in d["strings"]:
        t2 = re.sub(r"(?i)lingeri\b", lambda m: "Lingerie" if m.group(0)[0].isupper() else "lingerie", s["text"])
        if t2 != s["text"]:
            s["text"] = t2; ch = True; n += 1
    if ch:
        json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("patched", os.path.basename(f))
print("fixes", n)
