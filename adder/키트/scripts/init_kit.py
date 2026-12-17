# -*- coding: utf-8 -*-
"""English CLI wrapper for unpacking and updating the ADDER kit in a working folder."""
from __future__ import annotations
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
KO_SCRIPTS = os.path.join(KIT, "스크립트")
if KO_SCRIPTS not in sys.path:
    sys.path.insert(0, KO_SCRIPTS)

import 키트펴기 as unpacker  # noqa: E402


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Unpack or update the ADDER valuation kit in a working folder.")
    ap.add_argument("--target", default=".", help="Target working folder (created if missing)")
    ap.add_argument("--update", action="store_true", help="Update an existing unpacked kit in place")
    ap.add_argument("--dry-run", action="store_true", help="Preview changes without writing files")
    args = ap.parse_args(argv)

    os.makedirs(args.target, exist_ok=True)
    rc, rep = unpacker.펴기(args.target, 갱신=args.update, 보기=args.dry_run, 원본=KIT)
    if "까닭" in rep:
        old_v, new_v = rep.get("옛판"), rep.get("새판")
        if old_v and not args.update:
            print(f"ADDER init — stopped: ADDER kit (v{old_v}) is already unpacked in this folder. Run `/adder:update` (or pass --update) to upgrade to v{new_v}.")
        elif not old_v and args.update:
            print("ADDER update — stopped: No unpacked ADDER kit found in this folder. Run `/adder:init` first.")
        else:
            print("ADDER init — stopped: Target folder cannot be the kit source folder itself. Choose a separate working folder.")
        return rc

    mode = "Dry run (preview)" if args.dry_run else ("Updated kit" if args.update else "Unpacked kit")
    old_note = f" (from v{rep['옛판']})" if rep.get("옛판") else ""
    print(f"ADDER — {mode} · v{rep['판']}{old_note} · folder: {rep['작업폴더']}")
    backup_note = f" · backed up {rep['옮긴옛판']} modified file(s) to {rep['백업']}" if rep.get("백업") else ""
    print(f"  Written: {rep['쓴수']} · Unchanged: {rep['같은수']} · Skipped: {len(rep['건너뛴'])}{backup_note}")
    for skipped in rep["건너뛴"][:20]:
        print(f"  Skipped (existing user file preserved): {skipped}")
    if not args.dry_run and not args.update:
        print("Next — Reopen Claude Code in this folder (so CLAUDE.md loads), then run `/preflight`.")
    if args.update:
        for line in _after_update_notes(args.target):
            print(line)
    return rc


def _after_update_notes(target):
    """English form of 키트펴기.갱신뒤안내: what to run once before the next pass in an updated folder."""
    notes = []
    for line in unpacker.갱신뒤안내(target):
        m = re.search(r"옛 규칙표\(판 (.+?)\).*새 규칙표 판 (\S+)", line)
        if m:
            notes.append("  The judgment-model ledger was built with an older rule table (version %s). Before the next pass, run "
                         "`python3 -X utf8 스크립트/판단모형.py <assumptions>.json --적용` once (new rule table version %s; "
                         "values stay the same when the rules did not change; without it the letter gate stops)." % (m.group(1), m.group(2)))
        elif "옛 워크북" in line:
            notes.append("  An older workbook is in 짓기/. Run the next pass with `python3 -X utf8 스크립트/회차실행.py --다시 짓기 --까지 넘긴몫 …` "
                         "(or `--새로 --까지 넘긴몫`) so the scaffold is built again; sheet names changed in 1.3.0.")
    return notes


if __name__ == "__main__":
    sys.exit(main())
