import json
p = "out_c06.json"
d = json.load(open(p, encoding="utf-8"))
n = 0
for s in d["strings"]:
    if s["id"] == "E_Alice_CG_10_1::line_065":
        s["text"] = '"???"'; n += 1
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("fixed", n)
