"""SHIN — unmask placeholder, masukkan teks final ke file asli, validasi sintaks, tulis ke output/.

Jalanin:  python "C:/Ouput Shiro/Mod Bahasa/pipeline/shin_repack.py"
Input : input/<file game>, work/extracted_strings.json, work/qa_result.json (dari QA agent)
Output: output/<file game> + work/repack_report.json
Exit  : 1 kalau ada file yang gagal ditulis / gagal validasi
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HANDLERS, MASKTOK_RE, TOKEN_RE, unmask  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MAX_UI_RATIO = 1.2


def load_qa(path: Path):
    d = json.loads(path.read_text(encoding="utf-8"))
    rows = d.get("results") if isinstance(d, dict) else d
    if rows is None and isinstance(d, dict):
        rows = d.get("strings", [])
    return {r["id"]: r for r in rows if isinstance(r, dict) and "id" in r}


def valid(s, masked_text: str):
    """Cek ulang aturan keras sebelum masuk file output. -> (ok, unmasked_text|None, alasan)"""
    ph = s["placeholders"]
    want = sorted(f"__VAR_{i}__" for i in range(len(ph)))
    got = sorted(MASKTOK_RE.findall(masked_text))
    if got != want:
        return False, None, f"placeholder beda (hilang={sorted(set(want) - set(got))})"
    final = unmask(masked_text, ph)
    if sorted(TOKEN_RE.findall(final)) != sorted(TOKEN_RE.findall(s["source"])):
        return False, None, "token/variabel final beda dari sumber"
    if s.get("category") == "ui":
        lim = s.get("max_chars") or math.ceil(len(s["source"]) * MAX_UI_RATIO)
        if len(final) > lim:
            return False, None, f"UI kepanjangan {len(final)} > {lim}"
    return True, final, ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(ROOT / "input"))
    ap.add_argument("--work", default=str(ROOT / "work"))
    ap.add_argument("--output", default=str(ROOT / "output"))
    a = ap.parse_args()
    inp, work, outd = Path(a.input), Path(a.work), Path(a.output)
    ext_p, qa_p = work / "extracted_strings.json", work / "qa_result.json"
    if not ext_p.exists():
        print(f"SHIN: {ext_p} belum ada — Toku belum jalan.")
        return 2
    if not qa_p.exists():
        print(f"SHIN: {qa_p} belum ada — QA belum kasih hasil (work/qa_result.json).")
        return 2
    ext, qa = json.loads(ext_p.read_text(encoding="utf-8")), load_qa(qa_p)
    mapping, skipped = defaultdict(dict), []
    for s in ext["strings"]:
        r = qa.get(s["id"])
        if not r or r.get("status") not in ("APPROVED", "REVISED") or not r.get("final_text"):
            skipped.append({"id": s["id"], "reason": (r or {}).get("status", "TIDAK ADA di qa_result")})
            continue
        ok, final, why = valid(s, r["final_text"])
        if ok:
            mapping[s["file"]][s["key"]] = final
        else:
            skipped.append({"id": s["id"], "reason": why})

    outd.mkdir(parents=True, exist_ok=True)
    report, bad = [], 0
    for rel in ext.get("source_files", []):
        src = inp / rel
        dst = outd / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        load, rebuild, verify = HANDLERS[src.suffix.lower()]
        try:
            rebuild(src, mapping.get(rel, {}), dst)
            got = dict(verify(dst))
            miss = [k for k, v in mapping.get(rel, {}).items() if got.get(k) != v]
            if miss:
                raise ValueError(f"verifikasi baca-ulang gagal: {miss[:3]}")
            report.append({"file": rel, "ok": True, "strings": len(mapping.get(rel, {}))})
        except Exception as e:
            bad += 1
            report.append({"file": rel, "ok": False, "error": str(e)})
            if dst.exists():
                dst.unlink()
    # file non-teks (gambar, audio, dll) disalin apa adanya biar folder output lengkap
    copied = 0
    if inp.exists():
        for f in inp.rglob("*"):
            if f.is_file() and f.suffix.lower() not in HANDLERS:
                rel = f.relative_to(inp)
                (outd / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, outd / rel)
                copied += 1

    res = {
        "generated": datetime.now().isoformat(timespec="seconds"),
        "summary": {"files_ok": sum(1 for r in report if r["ok"]), "files_failed": bad,
                    "strings_written": sum(len(v) for v in mapping.values()),
                    "strings_skipped": len(skipped), "non_text_copied": copied},
        "files": report, "skipped": skipped,
    }
    (work / "repack_report.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"SHIN: files_ok={res['summary']['files_ok']} failed={bad} "
          f"strings_written={res['summary']['strings_written']} skipped={len(skipped)} -> {outd}")
    for r in report:
        if not r["ok"]:
            print(f"  GAGAL {r['file']}: {r['error']}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
