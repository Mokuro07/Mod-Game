"""TOKU — dump Unity Localization StringTable dari bundle Addressables ke JSON.

Pakai:  uv run --with UnityPy python pipeline/toku_dump_unity.py \
          --shared <localization-assets-shared_...bundle> \
          --tables <localization-string-tables-english_...bundle> \
          --out input/string_tables --map work/string_table_map.json

Output:
  input/string_tables/<Table>.json   -> {"<key>": "<english text>", ...}
  work/string_table_map.json         -> {id: {table, key, m_Id, bundle}}
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import UnityPy


def load_tables(bundle: Path, shared: bool):
    """-> list of (nama_tabel, {m_Id: m_Localized}) untuk StringTable, atau
    (nama_koleksi, {m_Id: m_Key}) untuk SharedTableData (shared=True)."""
    env = UnityPy.load(str(bundle))
    out = []
    for _name, bf in env.files.items():
        for _sfname, sf in getattr(bf, "files", {}).items():
            if not hasattr(sf, "objects"):
                continue
            for _pid, o in sf.objects.items():
                if o.type.name != "MonoBehaviour":
                    continue
                tt = o.read_typetree()
                if shared:
                    if "m_TableCollectionName" not in tt:
                        continue
                    out.append((tt["m_TableCollectionName"],
                                {int(e["m_Id"]): e["m_Key"] for e in tt["m_Entries"]}))
                else:
                    if "m_TableData" not in tt:
                        continue
                    out.append((tt["m_Name"],
                                {int(e["m_Id"]): e["m_Localized"] for e in tt["m_TableData"]}))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shared", required=True)
    ap.add_argument("--tables", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--map", required=True)
    a = ap.parse_args()
    outd, mapd = Path(a.out), Path(a.map)

    keys = {}
    for tname, m in load_tables(Path(a.shared), shared=True):
        keys[tname] = m
    print(f"shared: {len(keys)} tabel, {sum(len(v) for v in keys.values())} key")

    outd.mkdir(parents=True, exist_ok=True)
    mapd.parent.mkdir(parents=True, exist_ok=True)
    idmap, total, unknown = {}, 0, 0
    for tname, entries in load_tables(Path(a.tables), shared=False):
        # nama asset StringTable: "<Collection>_en"
        coll = tname[:-3] if tname.endswith("_en") else tname
        kmap = keys.get(coll, {})
        data = {}
        for mid, text in entries.items():
            key = kmap.get(mid)
            if key is None:
                unknown += 1
                key = f"__id_{mid}"
            if key in data:
                key = f"{key}__dup{mid}"
            data[key] = text
            sid = f"string_tables/{coll}.json::{key}"
            idmap[sid] = {"table": coll, "key": key, "m_Id": mid}
        (outd / f"{coll}.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        total += len(data)
        print(f"  {coll}: {len(data)} string -> {outd / (coll + '.json')}")
    mapd.write_text(json.dumps(idmap, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"TOTAL {total} string dari {len(list(outd.glob('*.json')))} tabel, key tak dikenal={unknown}")


if __name__ == "__main__":
    main()
