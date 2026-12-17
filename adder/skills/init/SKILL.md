---
name: init
description: Unpack the ADDER (English Edition) DCF valuation kit into the current working folder. Run once in a new empty folder after installing the plugin. Use for "init ADDER", "start ADDER", "unpack ADDER kit", or "set up DCF folder".
---

# /adder:init: Unpack the ADDER Kit into Your Working Folder

ADDER runs inside a dedicated working folder for each company you value. The rules file (`CLAUDE.md`), downloaded SEC filings (`_raw/`), the assumptions JSON, the workbook and the letter all live inside that folder, so plugin cache updates never overwrite your work.
**Financial companies (banks, insurers, broker-dealers and similar) are not supported.** Tell the user this one line before unpacking: deposits and insurance liabilities are the business itself, so ADDER's discounted cash flow frame cannot value them.

1. **Check the current directory.** An empty folder created for one company is ideal (for example, `Documents/ADDER/MSFT`). If the current directory already contains unrelated files, recommend a dedicated empty folder before proceeding.
2. **Unpack the kit.** Run the command below and display its output **verbatim**:

   ```bash
   python3 -B -X utf8 "${CLAUDE_PLUGIN_ROOT}/키트/scripts/init_kit.py" --target .
   ```

   - If it reports that a kit is already unpacked in this folder, ask whether the user wants to update it and use `/adder:update` instead.
   - If a `Skipped` line appears, a user file with the same name was kept. Show the list and leave those files alone.
   - If Python is not found, stop and ask the user to install **Python 3.11 or later** from `python.org` (on Windows, check **"Add python.exe to PATH"** during installation).
3. **Packages go only into the kit's own virtual environment.** Do not `pip install` into the system or Homebrew Python (Homebrew refuses it under PEP 668; never use `--break-system-packages`). After the user reopens Claude Code, if `/preflight` item ② reports missing packages, run the three lines it prints under `Next:` as they are: create the virtual environment `~/.dcf캐시/venv`, install the packages, and run the preflight again with that Python. From then on the ADDER hook finds that environment, and `python3`, `python` and the hooks all run with it.
4. **Prompt to reopen Claude Code.** Tell the user:
   > "Reopen Claude Code in this folder so `CLAUDE.md` is loaded at session startup, then type `/preflight`."

   In the desktop app, open a new session on this folder. In a terminal, run `claude` again from this folder.

Do not ask for the SEC contact email during `/adder:init`. `/preflight` checks it and guides the user. The email is the user's own; it is never written into a kit file, the chat or a log.
