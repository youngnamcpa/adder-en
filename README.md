# ADDER (English Edition): DCF Stock Valuation Kit for Claude Code

Companion valuation kit for [***Value Your Own Stocks: Calculate Any Stock's Fair Value Yourself with an AI-Powered DCF Model* (Second Edition)**](https://www.amazon.com/dp/B0HTKHGSX5) by **Youngnam Kim, KICPA** ([Amazon Kindle & Print](https://www.amazon.com/dp/B0HTKHGSX5) · [Author Profile](https://youngnamcpa.co.kr/en/)).

ADDER runs inside **Claude Code** on your computer. It gathers primary **SEC EDGAR** filings (`10-K`, `10-Q`, `8-K` earnings releases, XBRL `companyfacts`), **US Treasury** par yield curves, **Bureau of Labor Statistics** data and **Damodaran** risk-premium datasets, and builds an auditable **18-sheet English Excel DCF workbook** (`1. Value_per_share` through `18. Estimation_methods`) and an English valuation letter.

ADDER never picks a target price on its own. Every reported figure carries its SEC accession number and filing date, every forecast input sits on one sheet (`12. Assumptions_scenarios`) with its basis and range, and the letter does not say buy or sell.

**Financial companies (banks, insurers, broker-dealers and similar) are not supported.** Deposits and insurance liabilities are the business itself, so ADDER's discounted cash flow frame cannot value them.

Version `1.3.0` · `2026-12-17` · changes: [CHANGELOG.md](CHANGELOG.md)

Korean edition: [github.com/youngnamcpa/adder](https://github.com/youngnamcpa/adder). Korean original of the book: [Kyobo Book Centre](https://product.kyobobook.co.kr/detail/S000222179870).

---

## Sample Workbook Output (`examples/NVIDIA_DCF_T1118_EN.xlsx`)

**1. Per-Share Valuation Summary & Required Trajectory (`1. Value_per_share`)**

![NVIDIA Value Per Share Summary](docs/images/01_nvidia_value_per_share.png)

**2. Automated Integrity, Completeness & Review Gate (`15. Checks`)**

![Sheet 15 Integrity, Completeness, and Review Checks](docs/images/02_nvidia_sheet15_checks.png)

**3. SEC EDGAR Filing Accession Tie-Out (`13. Source_financials`)**

![Sheet 13 SEC EDGAR Filing Tie-Out](docs/images/03_nvidia_sec_source_tieout.png)

---

## Requirements

- **Claude Code** on your computer (terminal CLI, desktop app Code tab or VS Code extension). Browser-only cloud sessions cannot load local plugins
- **Python 3.11 or later** ([python.org](https://www.python.org/); on Windows, check **"Add python.exe to PATH"** during installation). On macOS and Linux the command is usually `python3`
- **Git** ([Git for Windows](https://git-scm.com/download/win) on Windows; preinstalled or via Xcode Command Line Tools on macOS)
- **A formula recalculation engine**: Microsoft Excel on Windows with `pywin32`, LibreOffice, or the `formulas` Python package (`/preflight` item ③). The English export check compares recalculated numbers with LibreOffice or Excel; with only `formulas` that comparison is skipped with a warning
- **Your own contact email for SEC EDGAR**. No account or API key; the SEC asks automated tools to name a contact in request headers. You store it on your computer; the kit holds no email address
- No price key is needed. US daily prices come from a public chart endpoint

---

## Two Ways to Run ADDER

**(a) Ask Claude Code.** Open Claude Code in the company folder and type `Value MSFT for me`. The kit's `CLAUDE.md` loads with the session and Claude follows it: it downloads the filings, sends out its research subagents, fills the assumptions file, runs the chain and stops once to ask you the judgment questions. This is the way the book uses.

**(b) Type the commands yourself.** The steps below show each command and what you decide. Use this to learn what the kit does or to rerun one step.

The examples use Microsoft (`MSFT`, fiscal year ends in June) with valuation date `2026-12-07` and its last 10-Q quarter end `2026-09-30`. Replace them with your company and dates.

---

## Quick Start

### 1. Install the plugin

In Claude Code:

```text
/plugin marketplace add youngnamcpa/adder-en
/plugin install adder@adder-en
```

The plugin carries the ADDER hook. The hook runs the kit's Python and records each research branch in `_raw/_발동장부.jsonl`; the research gate reads that record, so a valuation needs the plugin installed.

### 2. Make a company folder and unpack the kit

Create an empty folder for one company (for example `Documents/ADDER/MSFT`), open Claude Code in it and run:

```text
/adder:init
```

You will see `Unpacked kit · v1.3.0` and the folder, then the number of files written. The folder now holds `CLAUDE.md`, `scripts/` (English entry points), `스크립트/` (the kit's tools; their names are Korean), the four assumption templates and the workbook scaffold.

### 3. Run the preflight check

Reopen Claude Code in the same folder (so `CLAUDE.md` loads) and run `/preflight`. It prints a table of 11 items. Required: ① Python, ② packages, ⑤ SEC contact, ⑨ write access and ⑪ ADDER hook. Under `Next:` it prints the command that fixes each item that is not `ok`.

**Packages go into the kit's own virtual environment.** When ② reports missing packages, `Next:` prints three lines: create `~/.dcf캐시/venv`, install `requirements.txt` into it, and run the preflight again with that Python. In way (a) Claude runs them. Do not `pip install` into the system or Homebrew Python. After that, the hook puts the environment first on the PATH of Claude's commands in this folder, so `python3 …` in this README runs with it. In a terminal outside Claude Code, use `~/.dcf캐시/venv/bin/python` (Windows `%USERPROFILE%\.dcf캐시\venv\Scripts\python.exe`).

### 4. Store your SEC contact email (once per computer)

```bash
python3 -X utf8 scripts/preflight.py --save SEC_CONTACT_EMAIL
```

Type your address at the hidden prompt. On Windows it goes into your user environment variables; on macOS and Linux into `~/.zshrc` or `~/.bashrc`. Reopen the terminal and Claude Code, then run `/preflight` again: ⑤ and ⑥ `SEC EDGAR connection` should read `ok`. Details: `QUICKSTART_SEC.md` in the company folder.

Optional: the US base-rate panel with `python3 -X utf8 scripts/base_rates.py --download --country US` (item ⑦), and `/riskfree` to see the current 10-year Treasury yield and the Damodaran equity risk premium.

### 5. Ask for the valuation

In way (a), type `Value MSFT for me`. Claude takes the steps below and stops once, at step 8, with its questions.

### 6. Set the company, dates and fiscal year-end month

Copy one template to `가정_<TICKER>.json` (the assumptions file; `가정` means assumptions):

| Template | Use it for |
|---|---|
| `가정_템플릿_기본형.json` (basic) | Most companies. Start here when unsure |
| `가정_템플릿_물량단가형.json` (volume x price) | Companies that disclose units sold and selling prices |
| `가정_템플릿_설비동인형.json` (capacity-driven) | Companies whose plants set revenue and cost |
| `가정_템플릿_도착점형.json` (target path) | Young companies with under three years of history or revenue growing several-fold |

In the file, set `메타.회사명`, `메타.종목코드` (ticker), `메타.평가기준일`, `메타.재무기준일` and `기간.결산월`. If the template has no such key, add it. `메타.평가기준일` is the valuation date T, for example `"2026-12-07"`. `메타.재무기준일` is the financial data date F: the period end of the last 10-Q or 10-K filed before T, for example `"2026-09-30"`. `기간.결산월` is the fiscal year-end month, for example `6`; keep `12` for a December year end. Then put the columns on those dates. The tool reads the dates and the month from the file and takes no date options:

```bash
python3 -X utf8 스크립트/가정열맞춤.py 가정_MSFT.json
```

The keys of the assumptions file are Korean and stay Korean (the engine reads them). Write every value you type, names, basis notes and review comments, in English.

### 7. Download the SEC filings and assemble the sources

```bash
python3 -X utf8 스크립트/sec_fetch.py --ticker MSFT --가정 가정_MSFT.json
python3 -X utf8 스크립트/sec_앵커.py --결산월 6
python3 -X utf8 스크립트/이력판정.py --가정 가정_MSFT.json --시장 US
```

Everything lands in `_raw/`. Later steps read these files and do not call the SEC again. If the fiscal month in the assumptions differs from the SEC record, `sec_fetch.py` prints the command to fix it and ends with exit code 1; run that command and go on. In way (a), Claude also sends out the five research branches at this point; each one checks its own output with the research gate (`조사관문.py`).

### 8. Answer the questions (You decide)

The chain's judgment model (`판단모형`) sets most forecast choices from a rule table and records each one with its rule and basis. Set the mode once at the start in `메타.모드` of the assumptions file. Investor mode (`투자자`) asks you four questions; left blank, the kit runs in accountant mode and asks the rough sensitivity table, three basic questions and the frame judgments instead. The investor questions:

```bash
python3 -X utf8 스크립트/판단모형.py 가정_MSFT.json --멈춤문항
```

1. How revenue splits: keep the filed segments, merge or split them.
2. How fast revenue grows over five years, against five bands of what similar-size companies actually did, and why.
3. Whether the company has an edge that lasts, and for how long.
4. Whether revenue and profit swing with a cycle, against the company's track record.

"Don't know" is an answer: the kit uses the stated default. What the model could not decide is not hidden; it is listed in the letter.

### 9. Run the chain

```bash
python3 -X utf8 스크립트/회차실행.py 돌기 --가정 가정_MSFT.json --국가 US --까지 넘긴몫
```

The chain runs its stages in order and skips stages already done with the same inputs: earnings material (`IR`), source assembly, driver sources and diagnosis, the driver map, the judgment model, the engine, prices, the sensitivity grid and rough sensitivity, the contradiction ledger, the workbook build, fill and close, the self-check, the engine cross-check and the hand-off ledger (`넘긴몫`). `회차실행.py 목록 --가정 가정_MSFT.json --국가 US` lists the stages. In this edition the chain's work ends at the hand-off ledger; the stages after it build the Korean letter and are not used.

At close the kit writes two workbooks in `짓기/`:

- `MSFT_DCF.xlsx`: the closed workbook the kit's checks read;
- `MSFT_DCF_EN.xlsx`: the American English copy for you. The export check (Korean words left, translation table, links, recalculated numbers against the closed workbook) is recorded in `짓기/워크북마감.json`.

### 10. Close the hand-off items

```bash
python3 -X utf8 스크립트/넘긴몫.py 가정_MSFT.json --보기
```

The hand-off ledger lists what only a person can close: lines no tool can verify (dividends, repurchases and share issues between F and T are closed only with `Human confirmed: <source>` or `Confirmed none: <source>`), review comments on self-check warnings, and contradictions the kit could not resolve. Close a line with `넘긴몫.py 가정_MSFT.json --사유 <line> "<reason>"`. Claude does not change values to make a check pass.

### 11. Write the letter

```bash
python3 -X utf8 scripts/build_en_letter.py 가정_MSFT.json --workbook 짓기/MSFT_DCF_EN.xlsx -o Letter_MSFT.md
```

It writes `Letter_MSFT.md` and `Letter_MSFT.html`: the value per share by scenario, what drives it, the items still open and what ADDER could not decide. Before the forecast is set and the engine can compute, it writes a short memo that says no value was computed and ends with exit code 1.

---

## If the Screen Shows Korean

The workbook and the letter are in English. File names, command flags and assumption keys stay Korean. The tools you run from the chain print English on the screen through a table of the kit's Korean message forms (`scripts/en_messages_table.py`); exit codes, ledgers, result files and workbook values are the same. A line the table does not cover keeps its Korean text and ends with `(untranslated kit message; see README "Reading Korean messages")`, then `(untranslated)`. In way (a), ask Claude to explain it.

### Reading Korean messages

- Keys, file names, command flags and text in backticks, brackets or 「」 stay as they are, so you can copy them into the next command. A stage name is shown as `` `원천` (sources) ``: type the Korean name in `--단계`.
- To translate a saved log, run `python3 -X utf8 scripts/en_messages.py <log file>`. Logs under `_회차실행/로그/` and the JSON files under `_raw/` stay in Korean.
- `ADDER_SCREEN=ko` shows the original Korean text.

| Korean | English |
|---|---|
| `통과` / `미통과` | passed / not passed |
| `오류` / `경보` | error / warning |
| `미결` | open item |
| `까닭` / `사유` | reason |
| `넘긴 몫` | hand-off items (for a person) |
| `조사관문` | research gate |
| `판단모형` | judgment model |
| `확인 불가` | could not be verified |
| `가정` / `원천` / `근거` | assumptions / reported source rows / basis |
| `비관` / `기준` / `낙관` | Bear / Base / Bull |

---

## The 18 Sheets Produced by ADDER

| Tab | Sheet Name | Role |
|---:|---|---|
| 1 | `1. Value_per_share` | Value per share by scenario, value bridge and key drivers |
| 2 | `2. DCF` | FCFF projection, mid-year discounting, terminal value and equity roll-forward |
| 3 | `3. WACC_working` | Unlevered peer beta, credit spread, cost of equity and WACC |
| 4 | `4. Sales_working` | Segment revenue builds |
| 5 | `5. COGS_working` | Cost of revenue drivers and depreciation allocation |
| 6 | `6. SG&A_working` | R&D, SG&A and operating expense schedules |
| 7 | `7. Payroll_working` | Headcount, compensation and payroll allocation |
| 8 | `8. CAPEX_working` | Maintenance and growth capex, PP&E and intangibles roll-forward |
| 9 | `9. NWC_working` | Working capital days and NWC investment |
| 10 | `10. Tax_working` | Effective and marginal tax rates and loss carryforwards |
| 11 | `11. NOA_working` | Non-operating assets, debt, leases and equity bridge |
| 12 | `12. Assumptions_scenarios` | **Single input sheet**: Bear/Base/Bull assumptions, basis and sources |
| 13 | `13. Source_financials` | Reported 10-K/10-Q statements with SEC accession numbers |
| 14 | `14. Sensitivity` | Two-way grids, reverse DCF and scenario waterfall |
| 15 | `15. Checks` | Integrity, completeness and review checks |
| 16 | `16. Narrative_and_numbers` | Story-to-numbers bridge and plausibility checks |
| 17 | `17. Driver_map_and_evidence` | Cost and revenue driver map, base-rate ranges and sensitivity weights |
| 18 | `18. Estimation_methods` | For each assumption: the method, formula, steps, alternatives and reason |

The reference workbook [`examples/NVIDIA_DCF_T1118_EN.xlsx`](examples/NVIDIA_DCF_T1118_EN.xlsx) comes from *Value Your Own Stocks (Second Edition)* (valuation date November 18, 2026; financial data date July 26, 2026). It was built by an earlier version and has the 17 sheets `1. Value_per_share` to `17. Driver_map_and_evidence`.

---

## Updating & Uninstalling

- **Update**: `/plugin marketplace update adder-en`, then inside each company folder `/adder:update`. It refreshes the kit files and keeps your assumptions, SEC filings, workbooks and letters. Sheet names changed in 1.3.0: for a folder made with an earlier version, run the next pass with `회차실행.py --다시 짓기 --까지 넘긴몫` (or `--새로 --까지 넘긴몫`).
- **Uninstall**: `/plugin uninstall adder@adder-en`. Company folders and their outputs stay.

---

## Companion Book & License

- **Book**: [***Value Your Own Stocks: Calculate Any Stock's Fair Value Yourself with an AI-Powered DCF Model* (Second Edition)**](https://www.amazon.com/dp/B0HTKHGSX5) (Amazon Kindle and print). Korean original: [Kyobo Book Centre](https://product.kyobobook.co.kr/detail/S000222179870)
- **Korean edition of ADDER**: [github.com/youngnamcpa/adder](https://github.com/youngnamcpa/adder)

Created by **Youngnam Kim, KICPA** and licensed under the **[PolyForm Noncommercial License 1.0.0](LICENSE.md)**. Required attribution and commercial licensing information are in **[NOTICE.md](NOTICE.md)**.

- **Permitted noncommercial use**: personal learning, academic research and **analyzing investments for your own personal account**.
- **Separate commercial license required**: paid advisory services, paid investment research or newsletters, paid courses, or institutional or corporate work (ask through GitHub Issues).
