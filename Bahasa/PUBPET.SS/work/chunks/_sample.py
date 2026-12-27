import json, random, os
W = r"C:\Ouput Shiro\Multi agent mod bahasa\work"
ex = json.load(open(os.path.join(W, "extracted_strings.json"), encoding="utf-8"))["strings"]
d = {s["id"]: s["text"] for s in json.load(open(os.path.join(W, "translated_draft.json"), encoding="utf-8"))["strings"]}
random.seed(11)
with open(os.path.join(W, "chunks", "_sample.txt"), "w", encoding="utf-8") as f:
    for s in random.sample(ex, 18):
        f.write(f"[{s['category']}|{s['token']}] {s['id']}\n  EN: {s['masked'][:240]!r}\n  ID: {d[s['id']][:240]!r}\n\n")
print("ok")
