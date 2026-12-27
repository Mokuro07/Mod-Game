import json, glob, os, re
ROOT = r"C:\Ouput Shiro\Multi agent mod bahasa\work\chunks"
EXACT = {
    "string_tables/0_001.json::0_MeetRin_50": [("__VAR_0__supervisor__VAR_1__", "__VAR_0__atasan__VAR_1__")],
    "string_tables/Keyword.json::Key_Rin_Job": [("__VAR_0__Supervisor__VAR_1__", "__VAR_0__atasan__VAR_1__")],
    "string_tables/Rin.json::rin_sale_competitionfinal_033": [("menekan tokeknya", "menekan toketnya")],
    "string_tables/Rin.json::life_connection_035": [("Ditekan kayak gitu enak banget...", "Toketku ditekan kayak gitu enak banget...")],
    "string_tables/0_001.json::got_UnderWear": [("celana dalam", "pakaian dalam")],
    "string_tables/Ichika.json::Ichika_footjob_53": [("bergairahnya", "bernafsunya")],
}
n = 0
for f in sorted(glob.glob(os.path.join(ROOT, "out_c*.json"))):
    d = json.load(open(f, encoding="utf-8")); ch = False
    for s in d["strings"]:
        t = s["text"]
        for a, b in EXACT.get(s["id"], []):
            if a in t:
                t = t.replace(a, b); ch = True; n += 1
        t2 = re.sub(r"\bLingeri\b", "Lingerie", t)
        if t2 != t: ch = True; n += 1; t = t2
        s["text"] = t
    if ch:
        json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("patched", os.path.basename(f))
print("fixes", n)
