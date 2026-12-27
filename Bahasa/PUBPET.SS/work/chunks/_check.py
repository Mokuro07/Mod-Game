"""Check output terjemahan 1 chunk PUBPET. Usage: python _check.py chunk_c01.json out_c01.json"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EX = json.load(open(os.path.join(ROOT, "work", "extracted_strings.json"), encoding="utf-8"))["strings"]
SRC = {s["id"]: s for s in EX}

def check(chunk_path, out_path):
    ch = json.load(open(chunk_path, encoding="utf-8"))
    out = json.load(open(out_path, encoding="utf-8"))
    strs = out["strings"] if isinstance(out, dict) else out
    got = {}
    for s in strs:
        got.setdefault(s.get("id"), s.get("text"))
    errs = []
    warns = []
    for it in ch["items"]:
        i = it["id"]
        if i not in got:
            errs.append(f"MISSING {i}"); continue
        t = got[i]
        if not isinstance(t, str) or not t.strip():
            errs.append(f"EMPTY {i}"); continue
        m = it["masked"]
        if "\n" in t or "\r" in t: errs.append(f"NEWLINE {i}")
        if m.startswith('"') != t.startswith('"'): errs.append(f"QUOTE_START {i}")
        if m.endswith('"') != t.endswith('"'): errs.append(f"QUOTE_END {i}")
        if m != m.strip() or t != t.strip(): errs.append(f"WS {i}")
        for sym in ("♥", "❤"):
            if m.count(sym) != t.count(sym): errs.append(f"SYM {sym} {i}: {m.count(sym)}!={t.count(sym)}")
        if m == t and len(m) > 25 and any(c.isalpha() for c in m):
            warns.append(f"IDENTIK {i}: {m[:60]!r}")
    return errs, warns, len(ch["items"]), len(strs)

if __name__ == "__main__":
    e, w, n, nout = check(sys.argv[1], sys.argv[2])
    print(f"items={n} out={nout} errors={len(e)} warns={len(w)}")
    for x in e[:40]: print("  ERR", x)
    for x in w[:10]: print("  WARN", x)
    sys.exit(1 if e else 0)
