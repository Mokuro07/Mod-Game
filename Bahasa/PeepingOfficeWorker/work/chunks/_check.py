"""Check output terjemahan 1 chunk. Usage: python _check.py chunk_c01.json out_c01.json"""
import json, re, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EX = json.load(open(os.path.join(ROOT, "work", "extracted_strings.json"), encoding="utf-8"))["strings"]
SRC = {s["id"]: s for s in EX}
VAR = re.compile(r"__VAR_\d+__")
BAD = re.compile(r"\{[^}]*\}|%[sdif]|<[^>]+>|\[/?[a-zA-Z][^\]]*\]|\$\{?[A-Za-z_]")

def check(chunk_path, out_path):
    ch = json.load(open(chunk_path, encoding="utf-8"))
    out = json.load(open(out_path, encoding="utf-8"))
    strs = out["strings"] if isinstance(out, dict) else out
    got = {}
    for s in strs:
        got.setdefault(s.get("id"), s.get("text"))
    errs, warns = [], []
    for it in ch["items"]:
        i = it["id"]
        if i not in got:
            errs.append(f"MISSING {i}")
            continue
        t = got[i]
        if not isinstance(t, str) or not t.strip():
            errs.append(f"EMPTY {i}")
            continue
        m = it["masked"]
        if VAR.findall(t) != VAR.findall(m):
            errs.append(f"VAR {i}: src={VAR.findall(m)} got={VAR.findall(t)}")
        if BAD.search(VAR.sub("", t)):
            errs.append(f"BADTOKEN {i}: {BAD.search(VAR.sub('', t)).group(0)!r}")
        if t.count("\n") != m.count("\n"):
            errs.append(f"NEWLINE {i}: src={m.count(chr(10))} got={t.count(chr(10))}")
        cat = SRC.get(i, {}).get("category", it.get("category"))
        if cat == "ui":
            lim = len(SRC.get(i, {}).get("source", m)) * 1.2
            if len(t) > lim:
                errs.append(f"UILONG {i}: {len(t)} > {lim:.0f}")
    return errs, warns, len(ch["items"]), len(strs)

if __name__ == "__main__":
    e, w, n, nout = check(sys.argv[1], sys.argv[2])
    print(f"items={n} out={nout} errors={len(e)}")
    for x in e[:40]:
        print("  ERR", x)
    sys.exit(1 if e else 0)
