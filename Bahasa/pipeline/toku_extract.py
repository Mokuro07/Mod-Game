"""TOKU — ekstrak string yang bisa diterjemahkan dari file game + masking placeholder.

Jalanin:  python "C:/Ouput Shiro/Mod Bahasa/pipeline/toku_extract.py"
Input : input/   (file .json .csv .po .xml .txt)
Output: work/extracted_strings.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HANDLERS, mask  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
UI_HINT = re.compile(r"(?i)(^|[._\-\s])(ui|menu|button|btn|tab|label|title|hud|tooltip|option|setting|header|caption)([._\-\s]|$)")


def guess_category(key: str) -> str:
    # ponytail: heuristic nama key; kalau meleset, edit "category" di extracted_strings.json
    return "ui" if UI_HINT.search(key) else "dialog"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(ROOT / "input"))
    ap.add_argument("--work", default=str(ROOT / "work"))
    a = ap.parse_args()
    inp, work = Path(a.input), Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in inp.rglob("*") if p.is_file() and p.suffix.lower() in HANDLERS)
    strings, failed = [], []
    for f in files:
        rel = f.relative_to(inp).as_posix()
        try:
            pairs = HANDLERS[f.suffix.lower()][0](f)
        except Exception as e:  # file rusak / format tak didukung
            failed.append({"file": rel, "error": str(e)})
            continue
        for key, text in pairs:
            masked, ph = mask(text)
            strings.append({
                "id": f"{rel}::{key}", "file": rel, "key": key,
                "source": text, "masked": masked, "placeholders": ph,
                "category": guess_category(key),
            })
    out = {
        "generated": datetime.now().isoformat(timespec="seconds"),
        "source_files": [f.relative_to(inp).as_posix() for f in files],
        "count": len(strings), "strings": strings, "failed_files": failed,
    }
    (work / "extracted_strings.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"TOKU: {len(strings)} string dari {len(files)} file -> {work / 'extracted_strings.json'}")
    for x in failed:
        print(f"  GAGAL {x['file']}: {x['error']}")
    if not files:
        print(f"  (folder {inp} kosong / tidak ada file .json .csv .po .xml .txt)")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
