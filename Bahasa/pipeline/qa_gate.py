"""QA GATE — validasi deterministik hasil terjemahan (aturan keras PRD bagian 3A + flag glosarium).

Jalanin:  python "C:/Ouput Shiro/Mod Bahasa/pipeline/qa_gate.py"
Input : work/extracted_strings.json, work/translated_draft.json, work/glossary.json (opsional)
Output: work/qa_gate.json  (status PASS / FLAG / REJECT per string)
Exit  : 1 kalau ada REJECT (biar agent/CI gampang cek)
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import MASKTOK_RE, TOKEN_RE, unmask  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MAX_UI_RATIO = 1.2


def load_draft(path: Path):
    d = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(d, dict) and isinstance(d.get("strings"), list):
        rows = d["strings"]
    elif isinstance(d, list):
        rows = d
    elif isinstance(d, dict):
        return {k: v for k, v in d.items() if isinstance(v, str)}
    else:
        rows = []
    return {r["id"]: r.get("text", "") for r in rows if isinstance(r, dict) and "id" in r}


def load_glossary(work: Path):
    p = work / "glossary.json"
    if not p.exists():
        return []
    g = json.loads(p.read_text(encoding="utf-8"))
    return g.get("terms", []) if isinstance(g, dict) else g


def check(s, draft_text, glossary):
    """-> (status, issues, final_text_unmasked)"""
    issues, hard = [], False
    ph = s["placeholders"]
    want = sorted(f"__VAR_{i}__" for i in range(len(ph)))
    got = sorted(MASKTOK_RE.findall(draft_text))
    if got != want:
        hard = True
        issues.append(f"placeholder beda: hilang={sorted(set(want) - set(got))} lebih={sorted(set(got) - set(want))}")
    final = unmask(draft_text, ph)
    if sorted(TOKEN_RE.findall(final)) != sorted(TOKEN_RE.findall(s["source"])):
        hard = True
        issues.append("token/variabel di teks final beda dari sumber (tag diubah/ditambah?)")
    if final.strip() == s["source"].strip():
        issues.append("masih sama dengan teks sumber (belum diterjemahkan)")
    if s.get("category") == "ui":
        lim = s.get("max_chars") or math.ceil(len(s["source"]) * MAX_UI_RATIO)
        if len(final) > lim:
            hard = True
            issues.append(f"UI kepanjangan: {len(final)} > {lim} char (maks {int(MAX_UI_RATIO * 100)}% sumber)")
    for term in glossary:
        src, tgt = term.get("source", ""), term.get("target", "")
        if not src or not re.search(r"(?i)\b" + re.escape(src) + r"\b", s["source"]):
            continue
        need = src if term.get("keep") else tgt
        if need and need.lower() not in final.lower():
            issues.append(f"glosarium: '{src}' -> '{need}'")
    return ("REJECT" if hard else ("FLAG" if issues else "PASS")), issues, final


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default=str(ROOT / "work"))
    a = ap.parse_args()
    work = Path(a.work)
    ext_p, draft_p = work / "extracted_strings.json", work / "translated_draft.json"
    if not ext_p.exists():
        print(f"QA GATE: {ext_p} belum ada — Toku belum jalan.")
        return 2
    if not draft_p.exists():
        print(f"QA GATE: {draft_p} belum ada — Yaku belum jalan.")
        return 2
    ext = json.loads(ext_p.read_text(encoding="utf-8"))
    draft = load_draft(draft_p)
    glossary = load_glossary(work)
    results, n = [], {"PASS": 0, "FLAG": 0, "REJECT": 0}
    for s in ext["strings"]:
        if s["id"] not in draft:
            st, issues, final = "REJECT", ["id tidak ada di translated_draft.json"], None
        else:
            st, issues, final = check(s, draft[s["id"]], glossary)
        n[st] += 1
        results.append({"id": s["id"], "status": st, "issues": issues,
                        "final_text": final, "source": s["source"], "category": s.get("category")})
    out = {"generated": datetime.now().isoformat(timespec="seconds"), "summary": {"total": len(results), **n},
           "glossary_terms": len(glossary), "results": results}
    (work / "qa_gate.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"QA GATE: total={len(results)} pass={n['PASS']} flag={n['FLAG']} reject={n['REJECT']} -> {work / 'qa_gate.json'}")
    for r in results:
        if r["status"] == "REJECT":
            print(f"  REJECT {r['id']}: {'; '.join(r['issues'])}")
    return 1 if n["REJECT"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
