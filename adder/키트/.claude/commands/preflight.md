---
description: Run the ADDER (English Edition) preflight check. Python, packages, formula engine, SEC EDGAR contact email, SEC connection, US base-rate panel, write access, subagent permissions and the ADDER plugin hook (11 US checks).
argument-hint: "[--offline]"
---

# /preflight: Check Your Environment Before the First Valuation

1. Run `python3 -X utf8 scripts/preflight.py $ARGUMENTS` in the current working folder and display the output table **verbatim**.
2. Walk through the items listed under **"Next"** one at a time:
   - **② Packages**: when required packages are missing, run the three lines printed under `Next:` as they are, without asking: create the kit's virtual environment (`~/.dcf캐시/venv`), install the packages into it, and run the preflight again with that Python. Never `pip install` into the system or Homebrew Python and never use `--break-system-packages`. Outside Claude Code, use `~/.dcf캐시/venv/bin/python` (Windows `%USERPROFILE%\.dcf캐시\venv\Scripts\python.exe`).
   - **⑤ SEC contact (`SEC_CONTACT_EMAIL`)**: ask the user to run `python3 -X utf8 scripts/preflight.py --save SEC_CONTACT_EMAIL` **in their own terminal**. The input is hidden and stored in their OS environment, not in the kit or the chat.
   - If the user already pasted their email address in chat, pipe it through standard input to `python3 -X utf8 scripts/preflight.py --save SEC_CONTACT_EMAIL` and **never repeat the address**. Confirm only that it was saved.
   - **⑪ ADDER hook (plugin)**: the plugin hook records each research branch launch in `_raw/_발동장부.jsonl` and runs the kit Python. If it reads missing, install the plugin (`/plugin marketplace add youngnamcpa/adder-en`, then `/plugin install adder@adder-en`) and reopen Claude Code in this folder. Without the hook the research gate stops the run.
3. After storing `SEC_CONTACT_EMAIL`, ask the user to reopen the terminal and Claude Code so the new environment variable is picked up, then run `/preflight` once more to confirm `⑥ SEC EDGAR connection` reads `ok`.
4. Do not start a valuation while any required item is missing: `① Python`, `② Packages`, `⑤ SEC contact`, `⑨ Write access`, and `⑪ ADDER hook` when the preflight marks it required.
