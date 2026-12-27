"""TOKU — PUBPET.SS: ekstrak 124 skrip dialog English (TextAsset E_* di resources.assets).

Format skrip: CRLF, diawali BOM, baris bergantian token (tanpa spasi: BG/CG/anto/...)
dan baris teks. Baris teks = yang diterjemahin; posisi & token TIDAK boleh berubah.

Jalanin:
  uv run --with UnityPy python pipeline/toku_extract_pubpet.py \
      --game "C:/Games/Hen/PUBPET.SS/PUBPET/PUBPETS_Data/resources.assets"

Output:
  work/extracted_strings.json  (strings + token_lines + files_meta)
  work/string_table_map.json   (id -> {asset, path_id, line, kind, token, category})
  work/placeholder_map.json    (id -> [placeholder asli])
  input/scripts/<Asset>.json   ({"line_001": "teks", ...})
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import UnityPy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import mask  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TOK_RE = re.compile(r"^[A-Za-z0-9_\-]+$")
NEXT = "--------------------NEXT--------------------"
COMMANDS = {"BG", "CG", "BG_Black", "Black", NEXT}
LOCATIONS = {"DungeonCorridor", "DungeonCorridor_Black", "DungeonEntrance", "Town",
             "Hetty_Home", "Hetty_Home_Black", "Shop"}


def is_command(tok: str) -> bool:
    return (tok in COMMANDS or tok in LOCATIONS or tok.startswith("BG_")
            or "_Loop_" in tok or tok.endswith("_Lose"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", required=True)
    ap.add_argument("--input", default=str(ROOT / "input"))
    ap.add_argument("--work", default=str(ROOT / "work"))
    a = ap.parse_args()
    inp, work = Path(a.input), Path(a.work)
    (inp / "scripts").mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)

    env = UnityPy.load(a.game)
    assets = []
    for _n, sf in env.files.items():
        for pid, o in getattr(sf, "objects", {}).items():
            if o.type.name != "TextAsset":
                continue
            d = o.read()
            if d.m_Name.startswith("E_"):
                assets.append((pid, d.m_Name, d.m_Script))
    assets.sort(key=lambda x: x[1])

    strings, tokens_by_file, meta, idmap, phmap = [], {}, {}, {}, {}
    for pid, name, raw in assets:
        bom = raw.startswith("\ufeff")
        body = raw[1:] if bom else raw
        lines = body.split("\r\n")
        toks, prev, text_idx = {}, None, []
        out = {}
        for i, ln in enumerate(lines):
            if TOK_RE.match(ln):
                toks[str(i)] = ln
                prev = ln
                continue
            text_idx.append(i)
            masked, ph = mask(ln)
            cat = "narasi" if (prev is None or is_command(prev)) else "dialog"
            key = f"line_{i:03d}"
            sid = f"{name}::{key}"
            strings.append({
                "id": sid, "file": name, "asset": name, "key": key, "line": i,
                "kind": "text", "token": prev, "category": cat,
                "source": ln, "masked": masked, "placeholders": ph,
            })
            out[key] = ln
            idmap[sid] = {"asset": name, "path_id": pid, "line": i, "kind": "text",
                          "token": prev, "category": cat}
            if ph:
                phmap[sid] = ph
        tokens_by_file[name] = toks
        meta[name] = {"path_id": pid, "lines": len(lines), "bom": bom, "eol": "CRLF",
                      "text_lines": text_idx}
        (inp / "scripts" / f"{name}.json").write_text(
            json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    ext = {
        "generated": datetime.now().isoformat(timespec="seconds"),
        "project": "PUBPET.SS",
        "source_files": [n for _, n, _ in assets],
        "count": len(strings),
        "strings": strings,
        "token_lines": tokens_by_file,
        "files_meta": meta,
        "failed_files": [],
    }
    (work / "extracted_strings.json").write_text(
        json.dumps(ext, ensure_ascii=False, indent=1), encoding="utf-8")
    (work / "string_table_map.json").write_text(
        json.dumps(idmap, ensure_ascii=False, indent=1), encoding="utf-8")
    (work / "placeholder_map.json").write_text(json.dumps(
        {"generated": ext["generated"], "count": len(phmap), "placeholders": phmap},
        ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"TOKU PUBPET: {len(strings)} string teks dari {len(assets)} skrip E_ -> {work / 'extracted_strings.json'}")
    print(f"  baris token: {sum(len(v) for v in tokens_by_file.values())} · placeholder: {len(phmap)}")
    print(f"  dialog={sum(1 for s in strings if s['category'] == 'dialog')} narasi={sum(1 for s in strings if s['category'] == 'narasi')}")


if __name__ == "__main__":
    main()
