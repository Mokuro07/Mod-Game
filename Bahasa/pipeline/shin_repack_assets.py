"""SHIN — STEP 6 PUBPET.SS: patch teks final QA ke TextAsset `m_Script` di resources.assets.

Pakai: uv run --with UnityPy python pipeline/shin_repack_assets.py
Input : backup/resources.assets, work/extracted_strings.json, work/qa_result.json,
        work/string_table_map.json
Output: output/PUBPET/PUBPETS_Data/resources.assets + work/repack_report.json
Exit  : 1 kalau ada mismatch / file gagal
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import UnityPy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import MASKTOK_RE, TOKEN_RE, unmask  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
GAME_REL = Path("PUBPET/PUBPETS_Data/resources.assets")


def load_final(work: Path):
    ext = json.loads((work / "extracted_strings.json").read_text(encoding="utf-8"))
    qa_raw = json.loads((work / "qa_result.json").read_text(encoding="utf-8"))
    rows = qa_raw.get("results") if isinstance(qa_raw, dict) else qa_raw
    qa = {r["id"]: r for r in rows if isinstance(r, dict) and "id" in r}
    smap = json.loads((work / "string_table_map.json").read_text(encoding="utf-8"))

    per_asset = defaultdict(dict)  # asset -> {line: text}
    skipped = []
    for s in ext["strings"]:
        r = qa.get(s["id"])
        if not r or r.get("status") not in ("APPROVED", "REVISED") or not r.get("final_text"):
            skipped.append({"id": s["id"], "reason": (r or {}).get("status", "tidak ada di qa_result")})
            continue
        masked, ph = r["final_text"], s.get("placeholders") or []
        want = sorted(f"__VAR_{i}__" for i in range(len(ph)))
        if sorted(MASKTOK_RE.findall(masked)) != want:
            skipped.append({"id": s["id"], "reason": "placeholder beda dari sumber"})
            continue
        final = unmask(masked, ph)
        if sorted(TOKEN_RE.findall(final)) != sorted(TOKEN_RE.findall(s["source"])):
            skipped.append({"id": s["id"], "reason": "token/tag final beda dari sumber"})
            continue
        if "\r" in final or "\n" in final:
            skipped.append({"id": s["id"], "reason": "final_text mengandung newline (1 id = 1 baris)"})
            continue
        m = smap.get(s["id"])
        if not m:
            skipped.append({"id": s["id"], "reason": "tidak ada di string_table_map"})
            continue
        per_asset[m["asset"]][int(m["line"])] = final
    return ext, per_asset, skipped


def patch_assets(src: Path, dst: Path, ext, per_asset):
    env = UnityPy.load(str(src))
    fmeta = ext["files_meta"]
    patched, seen, report_assets = 0, set(), {}
    for _pid, o in env.file.objects.items():
        if o.type.name != "TextAsset":
            continue
        d = o.read()
        name = d.m_Name
        if name not in per_asset:
            continue
        tt = o.read_typetree()
        lines = tt["m_Script"].split("\r\n")
        meta = fmeta[name]
        if len(lines) != meta["lines"]:
            raise ValueError(f"{name}: jumlah baris {len(lines)} != meta {meta['lines']}")
        tlines = set(meta["text_lines"])
        for ln, txt in per_asset[name].items():
            if ln not in tlines:
                raise ValueError(f"{name}: line {ln} bukan baris teks menurut files_meta")
            lines[ln] = txt
        tt["m_Script"] = "\r\n".join(lines)
        o.save_typetree(tt)
        patched += len(per_asset[name])
        seen.add(name)
        report_assets[name] = len(per_asset[name])
    missing = sorted(set(per_asset) - seen)
    if missing:
        raise ValueError(f"asset tidak ketemu di resources.assets: {missing[:5]}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(env.file.save())
    return patched, report_assets


def verify(dst: Path, src: Path, ext, per_asset):
    """Baca ulang hasil: cek teks final, baris token, jumlah baris, asset lain utuh."""
    env_o, env_s = UnityPy.load(str(dst)), UnityPy.load(str(src))
    fmeta, token_lines = ext["files_meta"], ext["token_lines"]
    got = {}
    src_text = {}
    other_diff = []
    objs_o = [o for o in env_o.file.objects.values() if o.type.name == "TextAsset"]
    objs_s = [o for o in env_s.file.objects.values() if o.type.name == "TextAsset"]
    for o in objs_o:
        d = o.read()
        tt = o.read_typetree()
        got[d.m_Name] = tt["m_Script"]
    for o in objs_s:
        d = o.read()
        src_text[d.m_Name] = o.read_typetree()["m_Script"]
    if set(got) != set(src_text):
        other_diff.append("set TextAsset beda")

    bad, token_bad, linecount_bad = [], [], []
    for name, meta in fmeta.items():
        lines = got[name].split("\r\n")
        if len(lines) != meta["lines"]:
            linecount_bad.append(name)
            continue
        srcl0 = src_text[name].split("\r\n")
        for ln, tok in token_lines.get(name, {}).items():
            # baris token wajib sama persis dengan sumber (termasuk BOM di baris 0)
            if lines[int(ln)] != srcl0[int(ln)] or lines[int(ln)].lstrip("\ufeff") != tok:
                token_bad.append(f"{name}:{ln}")
        if meta.get("bom") and not lines[0].startswith("\ufeff"):
            token_bad.append(f"{name}:BOM hilang")
        for ln in meta["text_lines"]:
            want = per_asset.get(name, {}).get(ln)
            if want is not None and lines[ln] != want:
                bad.append(f"{name}:{ln}")
        # baris teks yang tidak dipatch harus sama dengan sumber asli
        srcl = src_text[name].split("\r\n")
        for ln in meta["text_lines"]:
            if ln not in per_asset.get(name, {}) and lines[ln] != srcl[ln]:
                bad.append(f"{name}:{ln}(unpatched berubah)")
    # asset non-E_* harus byte-identik
    for name, txt in got.items():
        if name not in fmeta and txt != src_text[name]:
            other_diff.append(name)
    return {
        "textassets_out": len(got), "textassets_src": len(src_text),
        "objects_out": len(env_o.file.objects), "objects_src": len(env_s.file.objects),
        "mismatch": len(bad), "mismatch_sample": bad[:5],
        "token_mismatch": len(token_bad), "token_mismatch_sample": token_bad[:5],
        "linecount_mismatch": len(linecount_bad), "linecount_sample": linecount_bad[:5],
        "other_textasset_changed": len(other_diff), "other_sample": other_diff[:5],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default=str(ROOT / "work"))
    ap.add_argument("--backup", default=str(ROOT / "backup"))
    ap.add_argument("--output", default=str(ROOT / "output"))
    a = ap.parse_args()
    work, backup, outd = Path(a.work), Path(a.backup), Path(a.output)
    src, dst = backup / "resources.assets", outd / GAME_REL

    ext, per_asset, skipped = load_final(work)
    patched, report_assets = patch_assets(src, dst, ext, per_asset)
    ver = verify(dst, src, ext, per_asset)

    ok = (ver["mismatch"] == 0 and ver["token_mismatch"] == 0 and ver["linecount_mismatch"] == 0
          and ver["other_textasset_changed"] == 0 and not skipped
          and ver["objects_out"] == ver["objects_src"] and ver["textassets_out"] == ver["textassets_src"])
    res = {
        "generated": datetime.now().isoformat(timespec="seconds"),
        "project": "PUBPET.SS",
        "summary": {
            "files_ok": 1 if ok else 0, "files_failed": 0 if ok else 1,
            "strings_written": patched, "strings_skipped": len(skipped),
            "assets_patched": len(report_assets),
            "verify_mismatch": ver["mismatch"], "token_mismatch": ver["token_mismatch"],
            "linecount_mismatch": ver["linecount_mismatch"],
            "other_textasset_changed": ver["other_textasset_changed"],
            "out_bytes": dst.stat().st_size, "out_md5": hashlib.md5(dst.read_bytes()).hexdigest(),
            "src_bytes": src.stat().st_size, "src_md5": hashlib.md5(src.read_bytes()).hexdigest(),
        },
        "files": [{"file": str(GAME_REL).replace("\\", "/"), "ok": ok,
                   "strings": patched, "assets": len(report_assets)}],
        "verify": ver, "skipped": skipped[:50],
        "syntax_check": {"assets_parse": ver["objects_out"] == ver["objects_src"],
                         "textasset_count": ver["textassets_out"],
                         "line_counts": ver["linecount_mismatch"] == 0},
    }
    (work / "repack_report.json").write_text(json.dumps(res, ensure_ascii=False, indent=1),
                                             encoding="utf-8")
    print(f"SHIN-STEP6: files_ok={res['summary']['files_ok']} failed={res['summary']['files_failed']} "
          f"strings_written={patched} skipped={len(skipped)} assets={len(report_assets)} "
          f"mismatch={ver['mismatch']} token_mismatch={ver['token_mismatch']} "
          f"lines_bad={ver['linecount_mismatch']} other_changed={ver['other_textasset_changed']} "
          f"objs {ver['objects_src']}->{ver['objects_out']} -> {dst}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
