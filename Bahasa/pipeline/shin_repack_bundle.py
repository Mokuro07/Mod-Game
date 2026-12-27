"""SHIN — repack teks final QA ke bundle Unity Addressables asli (StringTable m_Localized).

Pakai:  uv run --with UnityPy python pipeline/shin_repack_bundle.py
Input : backup/localization-string-tables-english_assets_all.bundle + backup/catalog.bin,
        work/extracted_strings.json, work/qa_result.json, work/string_table_map.json
Output: output/Peeping Office Worker/PeepingHG2_Data/StreamingAssets/aa/...
        work/repack_bundle_report.json
Exit  : 1 kalau ada mismatch / gagal validasi
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import UnityPy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import MASKTOK_RE, TOKEN_RE, unmask  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
GAME_REL = Path("Peeping Office Worker/PeepingHG2_Data/StreamingAssets/aa")
BUNDLE_NAME = "localization-string-tables-english_assets_all.bundle"


def load_final(work: Path):
    """-> ({m_Id: final_text}, skipped, stats)"""
    ext = json.loads((work / "extracted_strings.json").read_text(encoding="utf-8"))
    qa_raw = json.loads((work / "qa_result.json").read_text(encoding="utf-8"))
    rows = qa_raw.get("results") if isinstance(qa_raw, dict) else qa_raw
    qa = {r["id"]: r for r in rows if isinstance(r, dict) and "id" in r}
    smap = json.loads((work / "string_table_map.json").read_text(encoding="utf-8"))

    by_id, skipped = {}, []
    for s in ext["strings"]:
        r = qa.get(s["id"])
        if not r or r.get("status") not in ("APPROVED", "REVISED") or not r.get("final_text"):
            skipped.append({"id": s["id"], "reason": (r or {}).get("status", "tidak ada di qa_result")})
            continue
        masked = r["final_text"]
        ph = s["placeholders"]
        want = sorted(f"__VAR_{i}__" for i in range(len(ph)))
        if sorted(MASKTOK_RE.findall(masked)) != want:
            skipped.append({"id": s["id"], "reason": "placeholder beda dari sumber"})
            continue
        final = unmask(masked, ph)
        if sorted(TOKEN_RE.findall(final)) != sorted(TOKEN_RE.findall(s["source"])):
            skipped.append({"id": s["id"], "reason": "token final beda dari sumber"})
            continue
        by_id[s["id"]] = final

    per_table = defaultdict(dict)  # coll -> {m_Id: text}
    missing_map = 0
    for sid, text in by_id.items():
        m = smap.get(sid)
        if not m:
            missing_map += 1
            continue
        per_table[m["table"]][int(m["m_Id"])] = text
    stats = {"strings_final": len(by_id), "strings_skipped": len(skipped),
             "no_map_entry": missing_map,
             "tables": {k: len(v) for k, v in sorted(per_table.items())}}
    return per_table, skipped, stats


def patch_bundle(src: Path, dst: Path, per_table) -> dict:
    env = UnityPy.load(str(src))
    bf = next(iter(env.files.values()))
    sf = next(iter(bf.files.values()))
    touched, tables, unchanged_objs = 0, {}, 0
    for _pid, o in sf.objects.items():
        if o.type.name != "MonoBehaviour":
            continue
        tt = o.read_typetree()
        if "m_TableData" not in tt:
            continue
        name = tt.get("m_Name", "")
        coll = name[:-3] if name.endswith("_en") else name
        patch = per_table.get(coll)
        if not patch:
            unchanged_objs += 1
            continue
        n = 0
        for e in tt["m_TableData"]:
            mid = int(e["m_Id"])
            if mid in patch:
                e["m_Localized"] = patch[mid]
                n += 1
        o.save_typetree(tt)
        touched += n
        tables[coll] = {"patched": n, "of": len(tt["m_TableData"])}
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(bf.save(packer="original"))
    return {"patched_entries": touched, "tables": tables,
            "untouched_table_objects": unchanged_objs}


def verify_bundle(path: Path, per_table, src: Path) -> dict:
    """Baca ulang bundle hasil, bandingkan tiap m_Localized dengan teks final."""
    env = UnityPy.load(str(path))
    bf = next(iter(env.files.values()))
    sf = next(iter(bf.files.values()))
    got, bad, total_entries = {}, [], 0
    for _pid, o in sf.objects.items():
        if o.type.name != "MonoBehaviour":
            continue
        tt = o.read_typetree()
        if "m_TableData" not in tt:
            continue
        name = tt.get("m_Name", "")
        coll = name[:-3] if name.endswith("_en") else name
        total_entries += len(tt["m_TableData"])
        for e in tt["m_TableData"]:
            got[(coll, int(e["m_Id"]))] = e["m_Localized"]
    want = 0
    for coll, patch in per_table.items():
        for mid, text in patch.items():
            want += 1
            if got.get((coll, mid)) != text:
                bad.append(f"{coll}:{mid}")
    # bandingkan jumlah entri & tabel dengan sumber
    env0 = UnityPy.load(str(src))
    sf0 = next(iter(next(iter(env0.files.values())).files.values()))
    total0 = sum(len(o.read_typetree().get("m_TableData", []))
                 for o in sf0.objects.values() if o.type.name == "MonoBehaviour")
    return {"checked": want, "mismatch": len(bad), "mismatch_sample": bad[:5],
            "entries_out": total_entries, "entries_src": total0,
            "entries_same": total_entries == total0}


def patch_catalog(src: Path, dst: Path, bundle_name: str, old_size: int, new_size: int) -> dict:
    data = bytearray(src.read_bytes())
    i = data.find(bundle_name.encode())
    if i < 0:
        raise ValueError("nama bundle tidak ketemu di catalog")
    win = bytes(data[i:i + 512])
    old_pat, new_pat = struct.pack("<I", old_size), struct.pack("<I", new_size)
    hits = win.count(old_pat)
    if hits != 1:
        raise ValueError(f"field ukuran bundle tidak unik di catalog (hits={hits})")
    off = i + win.find(old_pat)
    data[off:off + 4] = new_pat
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(bytes(data))
    back = dst.read_bytes()
    return {"catalog_size_field_offset": off, "old_size": old_size, "new_size": new_size,
            "catalog_bytes": len(back), "catalog_md5": hashlib.md5(back).hexdigest()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default=str(ROOT / "work"))
    ap.add_argument("--backup", default=str(ROOT / "backup"))
    ap.add_argument("--output", default=str(ROOT / "output"))
    a = ap.parse_args()
    work, backup, outd = Path(a.work), Path(a.backup), Path(a.output)

    per_table, skipped, stats = load_final(work)
    src_bundle, src_cat = backup / BUNDLE_NAME, backup / "catalog.bin"
    dst_bundle = outd / GAME_REL / "StandaloneWindows64" / BUNDLE_NAME
    dst_cat = outd / GAME_REL / "catalog.bin"

    patch = patch_bundle(src_bundle, dst_bundle, per_table)
    ver = verify_bundle(dst_bundle, per_table, src_bundle)
    cat = patch_catalog(src_cat, dst_cat, BUNDLE_NAME,
                        src_bundle.stat().st_size, dst_bundle.stat().st_size)

    ok = ver["mismatch"] == 0 and ver["entries_same"] and not skipped
    res = {
        "generated": datetime.now().isoformat(timespec="seconds"),
        "summary": {
            "bundle_ok": ver["mismatch"] == 0 and ver["entries_same"],
            "strings_written": patch["patched_entries"],
            "strings_skipped": len(skipped),
            "tables_patched": len(patch["tables"]),
            "verify_checked": ver["checked"],
            "verify_mismatch": ver["mismatch"],
            "bundle_bytes": dst_bundle.stat().st_size,
            "bundle_md5": hashlib.md5(dst_bundle.read_bytes()).hexdigest(),
            "catalog_md5": cat["catalog_md5"],
        },
        "stats": stats, "patch": patch, "verify": ver, "catalog": cat,
        "skipped": skipped[:50],
        "files": [
            str(dst_bundle.relative_to(outd)).replace("\\", "/"),
            str(dst_cat.relative_to(outd)).replace("\\", "/"),
        ],
    }
    (work / "repack_bundle_report.json").write_text(
        json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"SHIN-BUNDLE: patched={patch['patched_entries']} tables={len(patch['tables'])} "
          f"verify_mismatch={ver['mismatch']} entries {ver['entries_src']}->{ver['entries_out']} "
          f"skipped={len(skipped)} bundle={dst_bundle.stat().st_size}B")
    for f in res["files"]:
        print("  ->", outd / f)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
