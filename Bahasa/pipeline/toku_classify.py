"""TOKU — klasifikasi akhir extracted_strings.json:
  - buang string menu / do-not-translate (pindah ke "skipped_strings" + alasan)
  - set category: "ui" (ketat 120%, cuma label UI pendek) vs "dialog" (narasi, jurnal, tutorial, item, lore)
  - tambah field "table" (nama StringTable Unity)

Jalanin setelah toku_extract.py:  python pipeline/toku_classify.py
"""
from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UI_MAX_LEN = 32  # <= ini dianggap label UI sempit -> kena batas 120% QA

# --- aturan skip ---
SKIP_TABLES = {"CharacterDataSetting"}  # isinya nama karakter semua
SKIP_EXACT = {"tutorial-nextPage"}
X_KEEP = re.compile(r"(_Post_|^X_Hint_NotCollected$|^__id_)")
SKILL_SKIP = re.compile(r"^skill_(title|learn|learned|confirm_title|confirm_message|"
                        r"not_enough_gold|require_)")
# Di tabel UI: default SKIP (menu/tombol/navigasi/nama); cuma pola ini yang diterjemahin.
UI_KEEP = re.compile(r"^(tutorial-|__id_|Gallery_Tip_|gallery_\w+_pixel_tip_|Gallery_Toast|"
                     r"Toast_|Magnetic_|check_|handsoap_check_|drawer_|pump_|waypoint-|"
                     r"Waypoint_Denial_|Waypoint_Toilet|Waypoint_UseKey|Waypoint_Taren|"
                     r"keymaking-|diagnosis_|Contract_Content_|password_hint|npc_|runaway_|"
                     r"cannot_in_room_occupied|computer_occupied|Computer_InvalidAccount|"
                     r"Computer_CorrectPassword|Computer_NoResult|elevator_no_auth|"
                     r"elevator_interact_not_now|elevator_go_to_3f|Bag_No_|Monitor_NoCamera|"
                     r"Monitor_Setup|Monitor_NotSetup|Shop_no_condition|Shop_has_condition|"
                     r"rin_ShameValue_Update|messenger_new_msg|SecretGate_Access$|"
                     r"DemoSaveRemoved_|TaskSystem_LevelUp|.*access_controll_talk|ask_H$|"
                     r"ask_double_H$|party_confirm_|pet_video_caption_|secretGate_login_title|"
                     r"secretGate_version|touch_game|touch_Success|touch_Runaway)")


def reason(table: str, key: str) -> str | None:
    """None = boleh diterjemahkan; selain itu alasan skip."""
    if table in SKIP_TABLES:
        return "nama karakter (CharacterDataSetting)"
    if key in SKIP_EXACT:
        return "tombol menu"
    if table == "X" and not X_KEEP.search(key):
        return "label navigasi/UI media sosial X"
    if table == "Skill" and SKILL_SKIP.match(key):
        return "label menu skill"
    if table == "UI":
        if key.startswith(("CharacterName_", "CharacterFallbackName_", "CharacterUnknownName_",
                           "CharacterNickname_", "CharacterFirstName_")):
            return "nama karakter"
        if not UI_KEEP.match(key):
            return "menu/tombol/navigasi/opsi/label HUD"
    return None


def main():
    p = ROOT / "work" / "extracted_strings.json"
    ext = json.loads(p.read_text(encoding="utf-8"))
    keep, skip = [], []
    for s in ext["strings"]:
        table = Path(s["file"]).stem
        s["table"] = table
        why = reason(table, s["key"])
        if why:
            skip.append({"id": s["id"], "table": table, "key": s["key"],
                         "source": s["source"], "reason": why})
            continue
        s["category"] = "ui" if (table == "UI" and len(s["source"]) <= UI_MAX_LEN) else "dialog"
        keep.append(s)
    ext["strings"] = keep
    ext["count"] = len(keep)
    ext["skipped_strings"] = skip
    ext["skipped_count"] = len(skip)
    ext["classification"] = {
        "generated": datetime.now().isoformat(timespec="seconds"),
        "rule": "menu/nama/navigasi -> skipped_strings; UI <=32 char -> category ui (batas 120%), sisanya dialog",
        "ui": sum(1 for s in keep if s["category"] == "ui"),
        "dialog": sum(1 for s in keep if s["category"] == "dialog"),
        "per_table": {},
    }
    for s in keep:
        ext["classification"]["per_table"].setdefault(s["table"], {"keep": 0, "skip": 0})["keep"] += 1
    for s in skip:
        ext["classification"]["per_table"].setdefault(s["table"], {"keep": 0, "skip": 0})["skip"] += 1
    p.write_text(json.dumps(ext, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"TOKU classify: keep={len(keep)} (ui={ext['classification']['ui']} dialog={ext['classification']['dialog']}) "
          f"skip={len(skip)} -> {p}")
    for t, v in sorted(ext["classification"]["per_table"].items(), key=lambda x: -x[1]["keep"]):
        print(f"  {t}: keep={v['keep']} skip={v['skip']}")


if __name__ == "__main__":
    main()
