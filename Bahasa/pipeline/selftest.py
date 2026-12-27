"""Self-check pipeline: bikin file game palsu -> jalanin Toku, QA gate, Shin -> cek hasil.

Jalanin: python "C:/Ouput Shiro/Mod Bahasa/pipeline/selftest.py"
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(script, *args):
    r = subprocess.run([sys.executable, str(HERE / script), *args], capture_output=True, text=True)
    return r


def main():
    tmp = Path(tempfile.mkdtemp(prefix="modbahasa-"))
    inp, work, out = tmp / "input", tmp / "work", tmp / "output"
    inp.mkdir()
    (inp / "ui.json").write_text(json.dumps({
        "ui": {"btn_start": "Start Game", "btn_quit": "Exit Game"},
        "dialog": [{"id": "d1", "speaker": "Alice",
                    "text": "Hello, {player_name}! You have %d gold.\nPress <color=red>[OK]</color>."}],
    }, ensure_ascii=False), encoding="utf-8")
    (inp / "items.csv").write_text('id,name,desc\nsword,Iron Sword,A "sharp" blade\n', encoding="utf-8")
    (inp / "quest.po").write_text('msgid "Find the key\\nquickly"\nmsgstr ""\n\nmsgid "Well done"\nmsgstr ""\n', encoding="utf-8")
    (inp / "menu.xml").write_text('<?xml version="1.0" encoding="utf-8"?><strings><string id="t1">Settings</string></strings>', encoding="utf-8")
    (inp / "notes.txt").write_text("Chapter One\n", encoding="utf-8")

    r = run("toku_extract.py", "--input", str(inp), "--work", str(work))
    assert r.returncode == 0, r.stdout + r.stderr
    ext = json.loads((work / "extracted_strings.json").read_text(encoding="utf-8"))
    ids = {s["id"]: s for s in ext["strings"]}
    assert ext["count"] == 9, ext["count"]
    # masking: placeholder dilindungi
    d1 = ids["ui.json::dialog.0.text"]
    assert d1["masked"].count("__VAR_") == 4 and "{player_name}" in d1["placeholders"], d1
    assert ids["ui.json::ui.btn_start"]["category"] == "ui"
    assert ids["items.csv::sword.name"]["source"] == "Iron Sword"

    # draft: semua diterjemahkan, satu sengaja rusak placeholder, satu UI kepanjangan
    draft = {}
    for s in ext["strings"]:
        t = s["masked"]
        if s["id"] == "ui.json::ui.btn_start":
            t = "Mulai Permainan Sekarang Juga Ya"  # >120% dari 10 char -> REJECT
        draft[s["id"]] = t.replace("Hello", "Halo").replace("gold", "emas").replace("Press", "Tekan") \
            .replace("Iron Sword", "Pedang Besi").replace("sharp", "tajam").replace("blade", "bilah") \
            .replace("Find the key", "Cari kuncinya").replace("quickly", "cepat").replace("Well done", "Kerja bagus") \
            .replace("Settings", "Pengaturan").replace("Chapter One", "Bab Satu").replace("Exit Game", "Keluar")
    draft["ui.json::dialog.0.text"] = draft["ui.json::dialog.0.text"].replace("__VAR_0__", "{nama}")  # rusak
    (work / "translated_draft.json").write_text(json.dumps({"strings": [{"id": k, "text": v} for k, v in draft.items()]}), encoding="utf-8")

    r = run("qa_gate.py", "--work", str(work))
    assert r.returncode == 1, r.stdout  # ada REJECT
    gate = json.loads((work / "qa_gate.json").read_text(encoding="utf-8"))
    st = {x["id"]: x["status"] for x in gate["results"]}
    assert st["ui.json::dialog.0.text"] == "REJECT", st
    assert st["ui.json::ui.btn_start"] == "REJECT", st
    assert st["items.csv::sword.desc"] == "PASS", (st, gate["results"])
    assert st["ui.json::ui.btn_quit"] == "PASS", st

    # QA agent: yang REJECT dibetulkan, hasil akhir masuk qa_result.json
    qa = {"results": []}
    for x in gate["results"]:
        text = draft[x["id"]]
        if x["id"] == "ui.json::dialog.0.text":
            text = text.replace("{nama}", "__VAR_0__")
        if x["id"] == "ui.json::ui.btn_start":
            text = "Mulai"
        qa["results"].append({"id": x["id"], "status": "APPROVED" if x["status"] == "PASS" else "REVISED",
                              "final_text": text, "issues_found": x["issues"]})
    (work / "qa_result.json").write_text(json.dumps(qa, ensure_ascii=False), encoding="utf-8")

    r = run("shin_repack.py", "--input", str(inp), "--work", str(work), "--output", str(out))
    assert r.returncode == 0, r.stdout + r.stderr
    ui = json.loads((out / "ui.json").read_text(encoding="utf-8"))
    assert ui["ui"]["btn_start"] == "Mulai" and ui["ui"]["btn_quit"] == "Keluar"
    assert ui["dialog"][0]["text"].startswith("Halo, {player_name}! You have %d emas."), ui
    assert "\n" in ui["dialog"][0]["text"] and "<color=red>[OK]</color>" in ui["dialog"][0]["text"]
    import csv as _csv
    rows = list(_csv.reader((out / "items.csv").read_text(encoding="utf-8").splitlines()))
    assert rows[1][1] == "Pedang Besi" and rows[1][2] == 'A "tajam" bilah', rows
    po = (out / "quest.po").read_text(encoding="utf-8")
    assert 'msgstr "Cari kuncinya\\ncepat"' in po and 'msgstr "Kerja bagus"' in po, po
    assert "Pengaturan" in (out / "menu.xml").read_text(encoding="utf-8")
    assert (out / "notes.txt").read_text(encoding="utf-8").strip() == "Bab Satu"
    rep = json.loads((work / "repack_report.json").read_text(encoding="utf-8"))
    assert rep["summary"]["files_failed"] == 0 and rep["summary"]["strings_written"] == 9, rep["summary"]
    print("SELFTEST OK:", rep["summary"], "workdir:", tmp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
