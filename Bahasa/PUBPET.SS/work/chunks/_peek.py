import json
ch = json.load(open("chunk_c06.json", encoding="utf-8"))
out = {s["id"]: s["text"] for s in json.load(open("out_c06.json", encoding="utf-8"))["strings"]}
for it in ch["items"]:
    if it["id"] == "E_Alice_CG_10_1::line_065":
        print("SRC", repr(it["masked"]))
        print("OUT", repr(out[it["id"]]))
