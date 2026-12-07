# ADDER (English Edition): DCF Stock Valuation Kit for Claude Code

Companion valuation kit for ***Value Your Own Stocks: Calculate Any Stock's Fair Value Yourself with an AI-Powered DCF Model* (Second Edition)** by **Youngnam Kim**.

ADDER runs inside **Claude Code** on your computer. It gathers primary **SEC EDGAR** filings (`10-K`, `10-Q`, `8-K` earnings releases, XBRL `companyfacts`), **US Treasury** par yield curves, **Bureau of Labor Statistics** wage data, and **Damodaran** risk-premium datasets to build an auditable **18-sheet English Excel DCF workbook** (`0. Summary`, then `1. Value_per_share` through `17. Driver_map_and_evidence`).

ADDER never picks a target price on its own: every reported figure carries its SEC accession number and filing date, every forecast input sits on a single sheet (`12. Assumptions_scenarios`) with its basis and historical/peer range, and every economic judgment stays in your hands.

Version `1.2.1` · `2026-12-07` · changes: [CHANGELOG.md](CHANGELOG.md) (in the repository next to this README; `/adder:init` does not copy it into company folders)

---

## Requirements

- **Claude Code** installed on your computer (terminal CLI, desktop app Code tab, or VS Code extension; browser-only cloud sessions cannot load local plugins)
- **Python 3.11 or later** ([python.org](https://www.python.org/); on Windows, check **"Add python.exe to PATH"** during installation). On macOS and Linux the command is usually `python3`, not `python`: type `python3` wherever this README or the kit prints `python`
- **Git** ([Git for Windows](https://git-scm.com/download/win) on Windows; preinstalled or via Xcode Command Line Tools on macOS)
- **A formula recalculation engine**: Microsoft Excel on Windows with `pywin32` (recommended for live formula editing), LibreOffice, or the `formulas` Python package. `openpyxl` builds the linked `.xlsx` workbook without any of them, but workbook close and the engine cross-check need one (`/preflight` item ③). The English export check recalculates both workbooks with LibreOffice or Excel; with only `formulas` that comparison is skipped with a warning
- **A contact email for SEC EDGAR** (no account or API key; the SEC asks automated tools to name a contact in request headers)
- Optional: a free **Alpha Vantage** key for the valuation-date close and the beta regression

---

## Two Ways to Run ADDER

**(a) Ask Claude Code.** Open Claude Code in the company folder and type `Value MSFT for me`. The kit's `CLAUDE.md` loads with the session, and Claude follows it: it runs the commands below in order, launches its research subagents, fills the assumptions file and stops once to ask you the judgment questions. You answer, read what it reports, and close the items only a person can close. This is the way the book uses.

**(b) Type the commands yourself.** Every step below shows the command, what you will see and what you decide. Use this to learn what the kit does, to rerun one step, or when you fill the assumptions file yourself.

The steps are the same either way. In (a) Claude types the commands in steps 6 to 12 and you answer at the points marked **You decide**.

The examples use Microsoft (`MSFT`, fiscal year ends in June) with valuation date `2026-12-07` and its last 10-Q quarter end `2026-09-30`. Replace them with your company and dates.

---

## Quick Start

### 1. Install the plugin

In Claude Code:

```text
/plugin marketplace add youngnamcpa/adder-en
/plugin install adder@adder-en
```

Without the plugin, clone the repository instead (`git clone https://github.com/youngnamcpa/adder-en.git`) and use the `init_kit.py` command in step 2.

### 2. Make a company folder and unpack the kit

Create an empty folder for one company (for example `Documents/ADDER/MSFT`), open Claude Code in it and run:

```text
/adder:init
```

Without the plugin, from a terminal:

```bash
python3 -X utf8 <path to adder-en>/adder/키트/scripts/init_kit.py --target Documents/ADDER/MSFT
```

You will see a line with `Unpacked kit · v1.2.1` and the folder, then the number of files written. The folder now holds `CLAUDE.md`, `scripts/` (English entry points), `스크립트/` (the kit's tools; their names are Korean), the four assumption templates and the empty workbook scaffold.

### 3. Install the Python packages

`/adder:init` asks before it installs. By hand, inside the company folder:

```bash
python3 -m pip install -r requirements.txt
```

This installs `requests`, `openpyxl` and `xlrd`. On macOS a Homebrew Python refuses system-wide installs (`externally-managed-environment`); create a virtual environment first and use it for every command after this:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

### 4. Run the preflight check

Reopen Claude Code in the same folder (so `CLAUDE.md` loads) and run `/preflight`, or in a terminal:

```bash
python3 -X utf8 scripts/preflight.py
```

You will see a table of 11 items. Four are required: ① Python, ② `requests, openpyxl, xlrd`, ⑤ SEC contact, ⑨ write access. Under `Next:` the check prints the command that fixes each item that is not `ok`. Do not start a valuation while a required item is missing.

### 5. Store your SEC contact email (once per computer)

```bash
python3 -X utf8 scripts/preflight.py --save SEC_CONTACT_EMAIL
```

Type the address at the hidden prompt. On Windows it is saved in your user environment variables; on macOS and Linux it is added to `~/.zshrc` or `~/.bashrc`. Close and reopen the terminal and Claude Code, then run the preflight again: ⑤ and ⑥ `SEC EDGAR connection` should read `ok`. Details: `QUICKSTART_SEC.md` in the company folder.

Optional, same way: `--save ALPHAVANTAGE_API_KEY` (item ⑪; the free key allows 25 requests a day), the US base-rate panel with `python3 -X utf8 scripts/base_rates.py --download --country US` (item ⑦), and `/riskfree` in Claude Code to see the current 10-year Treasury yield and the Damodaran equity risk premium (`python3 -X utf8 스크립트/market_data.py --country US`).

In way (a), type `Value MSFT for me` now. Claude takes steps 6 to 12 and stops at step 10 with its questions.

### 6. Choose a template and set the company, dates and fiscal year-end month

Copy one template to `가정_<TICKER>.json` (the assumptions file; `가정` means assumptions):

| Template | Use it for |
|---|---|
| `가정_템플릿_기본형.json` (basic) | Most companies: growth-rate revenue, costs as a ratio to revenue or linked to inflation. Start here when unsure |
| `가정_템플릿_물량단가형.json` (volume x price) | Companies that disclose units sold and selling prices |
| `가정_템플릿_설비동인형.json` (capacity-driven) | Companies whose plants set revenue and cost (semiconductors, batteries, displays) |
| `가정_템플릿_도착점형.json` (target path) | Young companies with under three years of history or revenue growing several-fold |

A filled example sits next to each template (`가정_예시*.json`).

```bash
cp 가정_템플릿_기본형.json 가정_MSFT.json
```

Open `가정_MSFT.json` in a text editor and set:

- `메타.회사명` (company name, used in the workbook file name) and `메타.종목코드` (ticker)
- `기간.결산월`: the month the company's fiscal year ends, from the 10-K cover. **The template says 12.** Microsoft is 6, Apple 9, NVIDIA and Walmart 1. Left at 12 for a June filer, every column is labeled with the wrong fiscal year. You can also set it from the command line with `--결산월` (below)

Then put the two dates (and, for a company whose fiscal year does not end in December, the fiscal year-end month) on the columns:

```bash
python3 -X utf8 스크립트/가정열맞춤.py 가정_MSFT.json --결산월 6 --평가기준일 2026-12-07 --재무기준일 2026-09-30
```

`--결산월 6` writes `기간.결산월` as 6 and relabels the columns; leave it out for a December year end. Once the SEC filings are in `_raw/` (step 7), the tool compares `기간.결산월` with the fiscal year end the SEC records for the company. When they differ it stops without changing the file and prints `가정열맞춤: 멈춤 ... 고칠 명령: ...` (stopped; command to fix) with the exact command, `--결산월` included; run that command.

`--평가기준일` is the valuation date T (today, or the date you value at). `--재무기준일` is the financial data date F: the period end of the last 10-Q or 10-K filed before T. You will see the new columns, for Microsoft `FY2024A · FY2025A · FY2026A · 1Q27A · 9M27E · FY2028E ... TV`. **You decide**: the columns must match the company's fiscal years. If they do not, fix `기간.결산월` and run the command again.

The keys of the assumptions file are Korean and stay Korean (the engine reads them). Write every value you type, names, basis notes and review comments, in English: Korean you write there fails the English workbook check.

### 7. Download the SEC filings

```bash
python3 -X utf8 스크립트/sec_fetch.py --ticker MSFT --가정 가정_MSFT.json
```

You will see the company's filing list (form, period, filing date, accession number), then `companyfacts 저장` (companyfacts saved, about 5 MB), the tag counts, and the two reports it chose: the 10-Q for F and the last 10-K. Everything lands in `_raw/`. Later steps read these files and do not call the SEC again.

If `기간.결산월` in the assumptions file differs from the fiscal year end in the SEC submissions, `sec_fetch.py` finishes the download, prints `결산월 어긋남` (fiscal month mismatch) with the command to fix it (`스크립트/가정열맞춤.py ... --결산월 <month> ...`) and ends with exit code 1. Run that command, then go on; the download does not need to be repeated.

Then build the long history the fit checks read:

```bash
python3 -X utf8 스크립트/sec_앵커.py --결산월 6
python3 -X utf8 스크립트/이력판정.py --가정 가정_MSFT.json --시장 US
```

Use the company's fiscal year-end month after `--결산월` (6 for Microsoft, 12 for a December year end). `sec_앵커.py` writes `_raw/앵커_시계열.json` (ten years of revenue and operating income); `이력판정.py` lists the audited years. Run them in this order, before the chain. When the history check ran without the anchors, DCF fit check `DCF적합성.py` does not judge history (`이력: 재료 없음`, history: no material) and prints the two commands above to run first; when the anchors were made after the history check, it asks you to run `이력판정.py` again. Then run the DCF fit check or the chain again.

### 8. Assemble the reported statements (sheet 13)

```bash
python3 -X utf8 스크립트/회차실행.py 돌기 --가정 가정_MSFT.json --국가 US --단계 원천
```

This runs A2 (`sec_원천.py`), which writes the balance sheet, income statement and share rows to `_raw/원천_조립.json` with the XBRL tags it used, and lists the questions it could not answer (`원천 물음`, source questions).

No tool copies them into the assumptions file yet; in way (a) Claude does it. By hand: for each row in the `원천` block of `_raw/원천_조립.json`, write one value per actual column (in the order of `잔액일`) to `원천.<row>` of `가정_MSFT.json`, divide money amounts by `메타.환산배율`, and put the source (the tags under `태그`) in `원천근거.<row>`. A row the company does not report gets 0 with its basis, not an empty cell: an empty actual cell leaves the workbook incomplete (check C-06). Do not copy row 97 (sheet 13 computes it as 95 - 96), and enter row 98 (preferred stock) yourself as a money amount. The rules for preferred stock and the other edge cases are in [CHANGELOG.md](CHANGELOG.md).

Then fill the rows the copy leaves empty, by rule:

```bash
python3 -X utf8 스크립트/공시채움.py 가정_MSFT.json --적기
```

It fills shares issued and treasury shares (rows 95 and 96), depreciation (77, 78), leases (39, 47), single-segment revenue (86) and the non-controlling interest rate (220). If you use one revenue segment, set `구조.매출구분` to one segment before this step, or row 86 stays empty. The line `못 채움 원천 131~135` (rows 131 to 135 not filled) is expected here: the chain fills them in step 9.

### 9. First pass of the run chain

```bash
python3 -X utf8 스크립트/회차실행.py 돌기 --가정 가정_MSFT.json --국가 US
```

The chain runs its stages in order and skips stages already done with the same inputs: source assembly, the between-dates capital transactions (dividends, repurchases and issues in (F, T]), earnings material (`IR`), cost and revenue driver sources, the engine, the workbook build and fill, the sensitivity tools, the self-check, the workbook close and English export, the engine cross-check, the hand-off ledger and the delivery gate (`납품관문`). `회차실행.py 목록 --가정 가정_MSFT.json --국가 US` lists the stages.

On the first pass the engine stops on the forecast cells the template leaves empty and names them (for example `TV 칸이 비었습니다`: the TV cell is empty). That is expected: the forecast is yours to set in step 10.

### 10. Set the forecast (You decide)

This is where the valuation is made. In way (a) Claude prepares the evidence and stops once with all its questions together; it does not choose for you. The default questions are:

- the credit rating basis for the cost of debt (`Kd`)
- whether to deduct non-controlling interests
- the scenario axes: the two or three inputs that move value most, ranked by a rough sensitivity run, with the evidence range for each

It also sends notices (the peer sample, the driver map) that go ahead unless you object, and adds any value the model marked as a person's choice. Answer in plain English.

By hand, fill in `가정_MSFT.json`: Bear/Base/Bull values for revenue growth, cost ratios, sales-to-capital, the WACC inputs (risk-free rate, equity risk premium, unlevered beta, credit spread, marginal tax rate; `/riskfree` gives the first two), terminal growth `g`, the diluted share count, the classification of balances the tools flagged, and the narrative. The template's basis notes say what each cell needs and where to find it; every value needs a basis starting with `[Filing]`, `[Observed]`, `[Calculated]` or `[Judgment]`. Rows you do not use can keep the template's text: it is exported in English.

Then run the chain again (step 9 command). Stages whose inputs did not change are skipped.

### 11. Close the hand-off items and checks

The chain ends with three lists. Each line names the row and what is missing; the fix is yours.

- **Hand-off ledger** (`넘긴 몫`, items the tools handed to a person):
  ```bash
  python3 -X utf8 스크립트/넘긴몫.py 가정_MSFT.json --보기
  python3 -X utf8 스크립트/넘긴몫.py 가정_MSFT.json --사유 <key> "<what you decided, with its source>"
  ```
  Write the decision in finished form with its source; a reason that says the matter is still open is refused. For a classification, switch or numeric key add `--확인 <current value>`.
- **Between-dates rows 131 to 135** (dividends, repurchases, issues between F and T) are not closed with `--사유`. Enter the value in the valuation-date column of `원천.<row>` and start the row's third evidence entry with `Human confirmed: <source>`, or `Confirmed none: <source>` with the value 0 when nothing happened. Name a real document and date (for example `Confirmed none: 8-K filed 2026-11-20 (Item 8.01), no repurchase announced after 2026-09-30`). Hedged, pending or test wording is refused. A value or text you wrote is never erased by the chain's `사이채움` stage, even when the mark is refused; the stage lists the row as not filled with the reason and the way to close it.
- **A dividend declaration on row 133 is an event, not "no event".** Do not close row 133 with the declaration wording (`declared`, `approved`). Enter the cash of that dividend paid in (F, T] and write the payment and the document after `Human confirmed:` (payment date, 10-Q or 8-K, accession number). If the payment date is after the valuation date, enter 0 with `Confirmed none:` and the payment date and document. The amount already declared at F is dividends payable on the F balance sheet (often inside other current liabilities) and does not go on row 133 again. When F's balance sheet has no dividends payable tag, the kit quotes the 10-Q note sentence that places it (`F 태그 없음`, no tag at F) so you can decide where it goes.
- **Company type and acquisitions**: when no company type word scores in Item 1, the driver source leaves the type open as a question for you (`물음: 유형 낱말 점수가 모두 0`); set it from Item 1 and the segment note. When acquisition cash is filed only in a company extension tag, A2 writes it for that year and raises a source question (`회사 확장 태그의 인수 현금`); split off any intangible purchases in the tag and record the acquisition from the 10-K business combination note, or close the question with the reason it is not one.
- **Self-check errors and warnings**: `python3 -X utf8 스크립트/자체검사.py 가정_MSFT.json`. Fix errors in the assumptions; answer warnings in `검토의견` (review comments), for example `"검토의견": {"R-08": {"의견": "<at least 15 characters in English>", "작성일": "2026-12-07"}}`.
- **Contradiction ledger** (two sources that disagree): `python3 -X utf8 스크립트/모순장부.py 가정_MSFT.json --보기`. Close critical and high items one by one under `검토의견.R-69.건별`, keyed by the item ID `M-...`.
- **Earnings material (check 63)**: read the latest earnings release and the full call transcript, then record them with `스크립트/IR묶음.py 전사` and `IR묶음.py 읽음` (`python3 -X utf8 스크립트/IR묶음.py 점검 --가정 가정_MSFT.json` shows what is missing). The transcript is not downloaded by any tool.
- **Closing price**: with an Alpha Vantage key, `python3 -X utf8 스크립트/회차실행.py 돌기 --가정 가정_MSFT.json --국가 US --단계 주가 --종목 MSFT`, then run the chain with `--종가 <close>`. Without a close, row 99 stays empty and self-check ⑲ keeps the gate closed.

The detailed rules for each list (which words close a line, which are refused) are in [CHANGELOG.md](CHANGELOG.md).

### 12. Pass the delivery gate

Run the chain again; it ends at the gate. To see the gate alone:

```bash
python3 -X utf8 스크립트/납품관문.py 가정_MSFT.json
```

It prints `[통과]` (passed) or `[미통과]` (not passed) for each of ten conditions, with the reason (`까닭`) and where to fix it (`고칠 자리`). The workbook is ready when the last line reads `판정: 통과`. The gate only blocks; it changes no value.

The workbook is `짓기/<company name>_DCF.xlsx`, in English, with the internal copy `짓기/_internal_ko.xlsx` kept for the cross-check.

### 13. Write the Letter (valuation memo)

```bash
python3 -X utf8 scripts/build_en_letter.py 가정_MSFT.json --workbook 짓기/Microsoft_DCF.xlsx -o Letter_MSFT.md
```

(`Microsoft_DCF.xlsx` when `메타.회사명` is `Microsoft`; use the file name the chain wrote in `짓기/`.)

It writes `Letter_MSFT.md` and `Letter_MSFT.html`: the valuation summary, whether the delivery gate passed, the items still open, entries marked TEST ONLY and whether the call transcript was read. A memo written before the gate passes says so. On the first pass, before the forecast is set and the engine can compute the assumptions, it writes a short memo that says no value was computed and ends with exit code 1.

---

## If the Screen Shows Korean

The workbook and the Letter are in English. The kit's tools are not fully translated yet: file names, command flags, assumption-file keys and many console messages are Korean. In way (a), ask Claude to explain a message. Words you will meet most:

| Korean | English |
|---|---|
| `통과` / `미통과` | passed / not passed |
| `오류` / `경보` | error / warning |
| `미결` | open item |
| `까닭` / `사유` | reason |
| `고칠 자리` | where to fix |
| `넘긴 몫` | hand-off items (for a person) |
| `납품 관문` | delivery gate |
| `확인 불가` | could not be verified |
| `사람 확인: 출처` / `없음 확인: 출처` | `Human confirmed: <source>` / `Confirmed none: <source>` (either language closes a line) |
| `가정` / `원천` / `근거` | assumptions / reported source rows / basis |
| `비관` / `기준` / `낙관` | Bear / Base / Bull |

---

## Language

- The workbook's sheet names, labels, formulas, dropdowns, check descriptions and the notes the kit's tools write are in American English. At workbook close the kit checks the exported workbook. The delivery gate does not pass while a cell still holds a Korean word, a cell differs from the kit's translation table, a link is broken, or the recalculated numbers differ from the internal copy.
- Only kit file names, command flags and setting keys (`공시채움.py`, `--종가`) stay in Korean, and the check lists them by cell address. Template guidance you leave unchanged is exported in English. Korean you write yourself in the assumptions file, and quotes from Korean source documents, fail the check (the failure names the kind). Write the assumptions file's prose in English.
- Most of the kit's `CLAUDE.md` is Korean; Claude reads it. Its first section is an English summary of what Claude does and where it stops.

### Reading Korean messages

- The tools you run from the run chain (`회차실행.py`, `넘긴몫.py` with `--보기` or `--사유`, `자체검사.py`, `납품관문.py`, `사이자본거래.py --닫힘견줌`, `sec_원천.py`, `sec_fetch.py`, `공시채움.py`, `IR묶음.py`, `dcf엔진.py`) print English on the screen through a table of the kit's Korean message forms (`scripts/en_messages_table.py`). Exit codes, ledgers, result files and workbook values are the same as before; only the screen text changes.
- Keys, file names, command flags, assumption keys and text in backticks, brackets or 「」 stay as they are, so you can copy them into the next command. A stage name is shown as `` `원천` (sources) ``: type the Korean name in `--단계`.
- A line the table does not cover keeps its Korean text and ends with `(untranslated kit message; see README "Reading Korean messages")`, then `(untranslated)`. Read the English lines around it first: the line key, the sheet 13 line and the command to run are usually there. To translate a saved log, run `python -X utf8 scripts/en_messages.py <log file>`. Logs under `_회차실행/로그/` and the JSON files under `_raw/` stay in Korean.
- Common words in untranslated lines: `미결` open, `닫힘` closed, `사유` reason, `확인` confirmed value, `경보` warning, `오류` error, `목록` list, `통과` passed, `미통과` not passed, `기준일 열` valuation-date column, `재무기준일` financial data date, `평가기준일` valuation date, `13번 N` sheet 13 line N, `검토의견` review comments.
- `ADDER_SCREEN=ko` shows the original Korean text.

---

## Reference Workbook Included

- [`examples/NVIDIA_DCF_T1118_EN.xlsx`](examples/NVIDIA_DCF_T1118_EN.xlsx): complete English DCF valuation workbook from *Value Your Own Stocks (Second Edition)* (valuation date November 18, 2026; financial data date July 26, 2026).

### The 18 Sheets Produced by ADDER

| Tab | Sheet Name | Role |
|---:|---|---|
| 0 | `0. Summary` | One-page reader summary: value per share by scenario, what drives it, limits |
| 1 | `1. Value_per_share` | Executive summary, Bear/Base/Bull value bridge, and key drivers |
| 2 | `2. DCF` | FCFF projection, mid-year discounting, terminal value, and equity roll-forward |
| 3 | `3. WACC_working` | Unlevered peer beta, synthetic credit spread, cost of equity, and WACC |
| 4 | `4. Sales_working` | Segment revenue builds (volume x price, capacity, or market-arrival paths) |
| 5 | `5. COGS_working` | Cost of revenue drivers and depreciation allocation |
| 6 | `6. SG&A_working` | R&D, SG&A, and operating expense schedules |
| 7 | `7. Payroll_working` | Headcount, compensation, and functional payroll allocation |
| 8 | `8. CAPEX_working` | Maintenance CAPEX, growth CAPEX, PP&E, and intangibles roll-forward |
| 9 | `9. NWC_working` | Working capital days (DSO, DIO, DPO), deferred revenue, and NWC investment |
| 10 | `10. Tax_working` | Effective vs. marginal tax rate convergence, R&D amortization, and NOLs |
| 11 | `11. NOA_working` | Non-operating assets, debt, leases, and equity bridge classifications |
| 12 | `12. Assumptions_scenarios` | **Single input sheet**: Bear/Base/Bull assumptions, basis, and sources |
| 13 | `13. Source_financials` | Reported 10-K/10-Q statements with SEC accession numbers |
| 14 | `14. Sensitivity` | Two-way WACC/growth/margin grids, Reverse DCF, and scenario waterfall |
| 15 | `15. Checks` | Automated Integrity, Completeness, and Review checks |
| 16 | `16. Narrative_and_numbers` | Damodaran-style story-to-numbers bridge and 3P plausibility checks |
| 17 | `17. Driver_map_and_evidence` | Cost/revenue driver map, empirical base-rate ranges, and sensitivity weights |

---

## Updating & Uninstalling

- **Update plugin & working folder**:
  1. `/plugin marketplace update adder-en`
  2. Inside each company working folder: `/adder:update` (updates kit scripts while preserving your assumptions, SEC filings, and `.xlsx` workbooks)
- **Optional US Empirical Base-Rate Panel** (SEC Financial Statement Data Sets):
  ```bash
  python3 -X utf8 scripts/base_rates.py --download --country US
  ```
- **Uninstall plugin**:
  ```text
  /plugin uninstall adder@adder-en
  ```

---

## License

Created by **Youngnam Kim** and licensed under the **[PolyForm Noncommercial License 1.0.0](LICENSE.md)**. Required attribution and commercial licensing information are in **[NOTICE.md](NOTICE.md)**.

- **Permitted noncommercial use**: Personal learning, academic research, and **analyzing investments for your own personal account**.
- **Separate commercial license required**: Paid advisory services, paid investment research/newsletters, paid courses, or institutional/corporate work (inquire via GitHub Issues).
