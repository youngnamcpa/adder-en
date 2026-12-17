---
name: update
description: Update an unpacked ADDER working folder to the newly installed plugin version while keeping your assumptions, SEC filings, workbooks and letters intact. Use for "update ADDER kit" or "/adder:update".
---

# /adder:update: Update an Unpacked ADDER Working Folder

Updating the plugin does not change the kit already unpacked in a company folder. Run `/adder:update` inside that folder to refresh only the kit's own files.

1. **Preview the changes first** and display the output **verbatim**:

   ```bash
   python3 -B -X utf8 "${CLAUDE_PLUGIN_ROOT}/키트/scripts/init_kit.py" --target . --update --dry-run
   ```

2. **Apply the update** once the user confirms:

   ```bash
   python3 -B -X utf8 "${CLAUDE_PLUGIN_ROOT}/키트/scripts/init_kit.py" --target . --update
   ```

   - Kit files whose content differs are moved under `_raw/_키트갱신전_<old_version>_<date>/` (`_2`, `_3` and so on are added when that folder already exists). If the user edited a kit file, it is there. The folder name is Korean in both editions; it is the name the update tool writes.
   - The user's own outputs (assumptions JSON, workbooks, letters and `_raw/` sources) are never touched.
3. **Prompt to reopen Claude Code.** Tell the user:
   > "Reopen Claude Code in this folder to load the updated `CLAUDE.md` rules, then run `/preflight` once."

   - If the output ends with a line saying the judgment-model ledger was built with an older rule table, show it and, once the user agrees, run `python3 -X utf8 스크립트/판단모형.py <assumptions>.json --적용` once. Values stay the same when the rule values did not change.
   - If a line says an older workbook is in `짓기/`, run the next pass with `회차실행.py --다시 짓기 --까지 넘긴몫` (or `--새로 --까지 넘긴몫`). Sheet names changed in 1.3.0, so the scaffold must be built again.

   What changed in the new version is in `판기록.md` in this folder and in `CHANGELOG.md` in the repository.
