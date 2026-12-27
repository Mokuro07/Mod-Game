import json, random, os
ROOT = r"C:\Ouput Shiro\Multi agent mod bahasa\work"
ex = json.load(open(os.path.join(ROOT, "extracted_strings.json"), encoding="utf-8"))["strings"]
d = {s["id"]: s["text"] for s in json.load(open(os.path.join(ROOT, "translated_draft.json"), encoding="utf-8"))["strings"]}
random.seed(7)
with open(os.path.join(ROOT, "chunks", "_sample.txt"), "w", encoding="utf-8") as f:
    for s in random.sample(ex, 25):
        f.write(f"[{s['table']}|{s['category']}] {s['id']}\n  EN: {s['masked'][:300]!r}\n  ID: {d[s['id']][:300]!r}\n\n")
    # ui samples
    ui = [s for s in ex if s["category"] == "ui"]
    f.write("=== UI samples ===\n")
    for s in random.sample(ui, 12):
        f.write(f"  {s['source']!r} -> {d[s['id']]!r} ({len(d[s['id']])}/{len(s['source'])})\n")
print("ok")
