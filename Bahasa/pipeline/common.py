"""Shared helper pipeline mod bahasa: masking placeholder + handler format file game."""
from __future__ import annotations

import csv
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

# Semua pola yang tidak boleh diterjemahkan / diubah penerjemah.
TOKEN_RE = re.compile(
    r"\{\{[^{}]*\}\}|\{[^{}]*\}"
    r"|%(?:\d+\$)?[sdif]|%%"
    r"|\\[ntr]"
    r"|</?[A-Za-z][^<>]{0,40}>"
    r"|\[/?(?:b|i|u|s|color|size|font|url|img|quote|code|spoiler|br|hr|sub|sup|center|mark|wave|shake)(?:=[^\[\]]*)?\]"
    r"|\$\{[^}]*\}|\$[A-Za-z_]\w*"
)
MASKTOK_RE = re.compile(r"__VAR_\d+__")
# Key yang isinya nama aset/ID, bukan teks yang perlu diterjemahkan.
SKIP_KEYS = {
    "id", "key", "file", "path", "icon", "sprite", "prefab", "asset", "audio",
    "sound", "texture", "image", "model", "anim", "tag", "type", "category", "lang", "speaker",
}


def has_alpha(s: str) -> bool:
    return any(c.isalpha() for c in s)


def mask(text: str):
    """Ganti tiap placeholder jadi __VAR_n__. Balikin (masked, [original, ...])."""
    ph = []

    def rep(m):
        ph.append(m.group(0))
        return f"__VAR_{len(ph) - 1}__"

    return TOKEN_RE.sub(rep, text), ph


def unmask(masked: str, ph) -> str:
    """Balikin __VAR_n__ ke placeholder asli."""
    return MASKTOK_RE.sub(lambda m: ph[int(m.group(0)[6:-2])]
                          if int(m.group(0)[6:-2]) < len(ph) else m.group(0), masked)


def _last(key: str) -> str:
    return key.rsplit(".", 1)[-1].lower()


# ---------- JSON ----------
def json_load(p: Path):
    out = []

    def walk(o, pre):
        if isinstance(o, dict):
            for k, v in o.items():
                walk(v, f"{pre}.{k}" if pre else str(k))
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{pre}.{i}" if pre else str(i))
        elif isinstance(o, str) and o.strip() and has_alpha(o) and _last(pre) not in SKIP_KEYS:
            out.append((pre, o))

    walk(json.loads(p.read_text(encoding="utf-8")), "")
    return out


def json_rebuild(p: Path, mapping, dst: Path):
    data = json.loads(p.read_text(encoding="utf-8"))

    def walk(o, pre):
        if isinstance(o, dict):
            return {k: walk(v, f"{pre}.{k}" if pre else str(k)) for k, v in o.items()}
        if isinstance(o, list):
            return [walk(v, f"{pre}.{i}" if pre else str(i)) for i, v in enumerate(o)]
        if isinstance(o, str) and pre in mapping:
            return mapping[pre]
        return o

    dst.write_text(json.dumps(walk(data, ""), ensure_ascii=False, indent=2), encoding="utf-8")


# ---------- CSV ----------
def _csv_rows(p: Path):
    return list(csv.reader(p.read_text(encoding="utf-8-sig").splitlines()))


def csv_load(p: Path):
    rows = _csv_rows(p)
    if not rows:
        return []
    head, out = rows[0], []
    for r in rows[1:]:
        if not r or not r[0]:
            continue
        for j, cell in enumerate(r[1:], 1):
            col = head[j] if j < len(head) else f"col{j}"
            if cell.strip() and has_alpha(cell) and col.lower() not in SKIP_KEYS:
                out.append((f"{r[0]}.{col}", cell))
    return out


def csv_rebuild(p: Path, mapping, dst: Path):
    rows = _csv_rows(p)
    head = rows[0]
    for r in rows[1:]:
        for j in range(1, len(r)):
            col = head[j] if j < len(head) else f"col{j}"
            k = f"{r[0]}.{col}"
            if k in mapping:
                r[j] = mapping[k]
    with dst.open("w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(rows)


# ---------- PO (gettext, satu baris per msgid/msgstr) ----------
def po_load(p: Path, use_msgstr: bool = False):
    out, seen, cur = [], set(), None
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.startswith('msgid "') and line.endswith('"'):
            cur = line[7:-1]
            if cur and cur not in seen:
                seen.add(cur)
                out.append((cur, cur))
        elif use_msgstr and line.startswith('msgstr "') and line.endswith('"') and cur:
            val = line[8:-1]
            if val:
                out[-1] = (cur, val)
    return out


def po_rebuild(p: Path, mapping, dst: Path):
    out, cur = [], None
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.startswith('msgid "') and line.endswith('"'):
            cur = line[7:-1]
            out.append(line)
        elif line.startswith('msgstr "') and line.endswith('"') and cur in mapping:
            out.append('msgstr "' + mapping[cur].replace('"', '\\"') + '"')
        else:
            out.append(line)
    dst.write_text("\n".join(out) + "\n", encoding="utf-8")


def po_verify(p: Path):
    return po_load(p, use_msgstr=True)


# ---------- XML ----------
def xml_load(p: Path):
    out = []

    def walk(el, pre):
        for i, ch in enumerate(list(el)):
            key = f"{pre}/{ch.tag}[{i}]" if pre else f"{ch.tag}[{i}]"
            if ch.text and ch.text.strip() and has_alpha(ch.text) and ch.tag.lower() not in SKIP_KEYS:
                out.append((key, ch.text))
            walk(ch, key)

    walk(ET.parse(p).getroot(), "")
    return out


def xml_rebuild(p: Path, mapping, dst: Path):
    tree = ET.parse(p)

    def walk(el, pre):
        for i, ch in enumerate(list(el)):
            key = f"{pre}/{ch.tag}[{i}]" if pre else f"{ch.tag}[{i}]"
            if key in mapping:
                ch.text = mapping[key]
            walk(ch, key)

    walk(tree.getroot(), "")
    tree.write(dst, encoding="utf-8", xml_declaration=True)


# ---------- TXT (satu string per baris) ----------
def txt_load(p: Path):
    return [(f"line_{i:04d}", ln) for i, ln in
            enumerate(p.read_text(encoding="utf-8").splitlines())
            if ln.strip() and has_alpha(ln)]


def txt_rebuild(p: Path, mapping, dst: Path):
    lines = p.read_text(encoding="utf-8").splitlines()
    for i, _ in enumerate(lines):
        k = f"line_{i:04d}"
        if k in mapping:
            lines[i] = mapping[k]
    dst.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ext -> (load, rebuild, verify_load)
HANDLERS = {
    ".json": (json_load, json_rebuild, json_load),
    ".csv": (csv_load, csv_rebuild, csv_load),
    ".po": (po_load, po_rebuild, po_verify),
    ".xml": (xml_load, xml_rebuild, xml_load),
    ".txt": (txt_load, txt_rebuild, txt_load),
}
