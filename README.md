# ADDER (English Edition) — DCF Stock Valuation Kit for Claude Code

 Companion valuation kit for ***Value Your Own Stocks: Calculate Any Stock's Fair Value Yourself with an AI-Powered DCF Model* (Second Edition)** by **Youngnam Kim**.

ADDER runs inside **Claude Code** on your computer. It gathers primary **SEC EDGAR** filings (`10-K`, `10-Q`, `8-K` earnings releases, XBRL `companyfacts`), **US Treasury** par yield curves, **Bureau of Labor Statistics** wage data, and **Damodaran** risk-premium datasets to build an auditable **17-sheet English Excel DCF workbook** (`1. Value_per_share` through `17. Driver_map_and_evidence`).

ADDER never picks a target price on its own: every reported figure carries its SEC accession number and filing date, every forecast input sits on a single sheet (`12. Assumptions_scenarios`) with its basis and historical/peer range, and every economic judgment stays in your hands.

Version `1.2.1` · `2026-11-24`

---

## Requirements

- **Claude Code** installed on your computer (terminal CLI, desktop app Code tab, or VS Code extension; browser-only cloud sessions cannot load local plugins)
- **Python 3.11 or later** ([python.org](https://www.python.org/) — on Windows, check **"Add python.exe to PATH"** during installation)
- **Git** ([Git for Windows](https://git-scm.com/download/win) on Windows; preinstalled or via Xcode Command Line Tools on macOS)
- **A formula recalculation engine**: Microsoft Excel on Windows with `pywin32` (recommended for live formula editing), LibreOffice, or the `formulas` Python package. `openpyxl` builds the linked `.xlsx` workbook without any of them, but workbook close and the engine cross-check need one (`/preflight` item ③). The English export check recalculates both workbooks with LibreOffice or Excel; with only `formulas` that comparison is skipped with a warning

---

## Installation (Two Commands in Claude Code)

Open Claude Code and enter these two commands in order:

```text
/plugin marketplace add youngnamcpa/adder-en
/plugin install adder@adder-en
```

---

## Quick Start: From Empty Folder to Your First Valuation

1. **Create an empty folder** for the company you want to value (for example, `Documents/ADDER/NVIDIA`) and open Claude Code in that folder.
2. **Unpack the kit**:
   ```text
   /adder:init
   ```
   Confirm when asked to install the Python packages (`requests`, `openpyxl`, `xlrd`).
3. **Reopen Claude Code in the same folder** (so `CLAUDE.md` loads at session start) and run the environment check:
   ```text
   /preflight
   ```
4. **Store your SEC EDGAR contact email** (one-time setup — no registration or API key required; SEC fair-access rules simply ask for a contact email in request headers):
   ```bash
   python -X utf8 scripts/preflight.py --save SEC_CONTACT_EMAIL
   ```
   Reopen your terminal and Claude Code, then run `/preflight` once more to confirm `⑥ SEC EDGAR connection` reads `ok`.
5. **Run a valuation**:
   ```text
   Value NVIDIA for me
   ```
   ADDER launches its parallel research lines, stops once with the key economic assumption choices that require human judgment, and produces the finished **17-sheet English `.xlsx` workbook** (`<Company>_DCF.xlsx`) with built-in integrity, completeness, and review checks on `15. Checks`.

### What the run chain does

- `python -X utf8 스크립트/회차실행.py 돌기 --가정 가정_<TICKER>.json --국가 US` runs the kit's stages in order: sources, engine, workbook build and fill, close, checks, cross-check, and the delivery gate (`납품관문`). The workbook lands in `짓기/<Company>_DCF.xlsx`.
- The chain does not copy the assembled statements onto sheet 13. `스크립트/sec_원천.py` (A2) writes them to `_raw/원천_조립.json`, and the kit has no tool that moves them into the assumptions file yet. Today a person, or the Claude session, moves them: each line in its `원천` block goes to `원천.<line>` of the assumptions file, one value per actual column in the order of `잔액일`. Divide money amounts by `메타.환산배율`. Write the source in `원천근거.<line>` (the tags are in `태그`). Share counts are the exception: the A2 table has lines 95 (shares issued), 96 (treasury shares) and 97 (shares outstanding), but the assumptions file has no line 97, because sheet 13 computes it as 95 - 96. Leave 95 and 96 to the `공시채움.py` step below, do not copy 97, and enter line 98 by hand. Line 98 is a money amount, not a share count: the engine deducts it from equity value in the bridge (sheet 2), so a share count entered there is deducted as dollars. Self-check ⑳ raises an error when the line's evidence reads as a share count or the value equals `관측.우선주.주식수`, and a warning when the value is too large to be the preferred amount, but it cannot catch every case. Write it in the money unit of the assumptions file (the filed amount divided by `메타.환산배율`, like the other money lines) and choose the treatment in `구조.가치조정.우선주`: `없음` (no preferred stock) 98 = 0; `시가차감` (deduct at market value) 98 = preferred shares x preferred price / `메타.환산배율`; `부채성` (redeemable or classified as debt) put the amount in interest-bearing debt and 98 = 0; `지분동등` (economically equal to common, such as convertible preferred) 98 = 0 and put the common-equivalent share count in line 956. Record the preferred share count and price in `관측.우선주` (`주식수`, `종가`, `출처`, `기준일`). A2 reads the preferred carrying amount. It looks for the balance-sheet tags listed under `우선주태그` in `스크립트/sec_원천문턱.json` (PreferredStockValue and related names), and when one has a nonzero value in the financial data date column it records the amount in `_raw/원천_조립.json` under `우선주` as a candidate (tag, values by column and, when filed, the common-equivalent dilutive share count from the tags under `우선주전환주식수태그`). It does not copy the amount to line 98, because line 98 depends on the treatment. It raises a source question for line 98 instead, shown in the hand-off ledger (`넘긴몫.py --보기`) until line 98 has a value and its evidence, and self-check ⑳ warns while A2 shows preferred stock, line 98 is 0 and the treatment is `없음`. A2 also raises that question, even with line 98 at 0, when the filing carries only a preferred signal: a preferred share count (`우선주주식수태그`), cash from issuing preferred stock (`우선주발행태그`) or preferred dividends (`우선주배당태그`), and ⑳ warns while line 98 is 0 and no treatment is chosen. The tag list is a setting in that file, not in the code, and a filer can tag its preferred stock under a name the list does not have: read the balance sheet and the equity note before choosing `없음`.
- Then run `python -X utf8 스크립트/공시채움.py 가정_<TICKER>.json --적기` once. It fills, by rule, the lines the copy leaves empty: step ⑤-1 takes US shares issued and treasury shares (lines 95 and 96) from the A2 share rows, and other steps fill depreciation (77, 78), lease lines (39, 47), single-segment revenue (86) and the non-controlling interest rate (220). The chain's `사이채움` stage runs only step ⑦, so it does not do this. Without these two steps the engine stops on an empty line 95.
- Self-check 63 closes the delivery gate until the latest earnings material has been read in full. The chain's `IR` stage runs `python -X utf8 스크립트/IR묶음.py 받기 --가정 가정_<TICKER>.json`, which saves the 8-K Item 2.02 exhibits (press release, shareholder letter, slides) of the financial data date's quarter to `_raw/IR/<date>/`. The earnings call transcript is not downloaded by any tool. Read the full transcript and record it with `python -X utf8 스크립트/IR묶음.py 전사 --가정 가정_<TICKER>.json --파일 <transcript.txt> --출처 <URL>` when the site allows a plain download, or with `--출처 <URL> --글자수 <characters without spaces> --화자수 <speakers> --질의응답 예` after reading it in a browser (`--분기 직전` records the previous quarter's call, which the check asks for as a warning). A transcript under 12,000 characters counts as a summary and does not pass. If the company held no call, run `python -X utf8 스크립트/IR묶음.py 해당없음 --가정 가정_<TICKER>.json --까닭 "<reason, at least 10 characters>"`. The tool checks that record against the saved press release, the same 8-K body, saved web material and the reason itself, and refuses it (exit code 1) when one of them has a sentence about a call being held. If the company held a call but no transcript can be obtained, add `--콜있음`: the record then says "call held, transcript not read" and the check raises a warning instead of passing silently. A no-call record already written that conflicts with a filed call sentence is an error for the current quarter and a warning for the previous quarter. When the material and the transcript are read, run `python -X utf8 스크립트/IR묶음.py 읽음 --가정 가정_<TICKER>.json --누가 본선 --메모 "<what changed in the assumptions>"`. `python -X utf8 스크립트/IR묶음.py 점검 --가정 가정_<TICKER>.json` shows what is still missing (exit code 0 when complete). A review comment does not close check 63.
- When the financial data date (F) differs from the valuation date (T), the chain also runs `스크립트/사이자본거래.py` (dividends, repurchases and share issues between the two dates, from SEC filings) and its `사이채움` stage, which is step ⑦ of `스크립트/공시채움.py` (writes them to sheet 13 lines 131 to 135). If your chain does not list these steps, run them yourself before the workbook stages.
- A line the tools could not verify stays blank and keeps the delivery gate closed. Close it by entering the value and starting the line's third evidence entry with `Human confirmed: <source>`, or `Confirmed none: <source>` when there was no event. The kit's own messages (the hand-off ledger `넘긴몫.py --보기`, self-check and the blank line's closing note) print the Korean marks `사람 확인: 출처` and `없음 확인: 출처`; they are the same marks (`출처` = source) and either language closes the line. Replace `출처` or `<source>` with the real source (a document type, date, page, accession number or filing name): a placeholder such as `source`, `N/A`, `TBD` or a pending word does not close it. The source is also refused when it negates the mark or reads as a test entry (`NOT confirmed`, `not verified`, `unconfirmed`, `placeholder`, `not an observed fact`, `TEST ONLY`, `dummy`), and when it claims there was no event but hedges it (`may`, `might`, `could`, `likely`, `apparently`, `subject to change`; a quoted filing sentence and the month May do not count). The kit names the reason in Korean before the closing note: `적은 표지를 받지 않았다(…)` means "the mark you wrote was not accepted (…)", `표지를 부정하는 말 · 시험 표식` means "words that negate the mark or a test mark", and `없음 주장에 양태 낱말` means "a hedge word in a no-event claim". A source with a pending fragment is refused too: a bracketed `(tentative)`, `(interim)` or `(provisional)`, or `가확인` and `임시 확인` (tentatively confirmed); the kit prints `미결 토막 「…」 이 있어 출처로 받지 않는다`, which means "the source holds a pending fragment, so it is not accepted". `Confirmed none` is itself a no-event claim, so a hedge anywhere after it refuses the mark, and "no" followed by a noun such as items, dividends or repurchases counts as a no-event claim. A colon form such as `pending: none` is read as a heading and accepted. A closed value is still compared with the year-to-date value that ends at F: when it equals that value, or the closing text names a year-to-date period (`nine months`, `YTD`) or a period ending on or before F, `사이자본거래.py --닫힘견줌` prints a warning (`닫힘 경보`, closed-value warning). The line stays closed; check that the value belongs to (F, T]. These marks belong in the line's evidence entry. A reason given with `넘긴몫.py --사유 <key> "<reason>"` is checked differently: write what you decided and the source, because a reason that is only the mark can be refused for stating no decision.
- The closing price stage (`주가`) is off by default; the chain runs only the index stage (`지수`). Turn it on with `python -X utf8 스크립트/회차실행.py 돌기 --가정 가정_<TICKER>.json --국가 US --단계 주가 --종목 <TICKER>`, which saves daily closes to `레터_주가.csv`. Then run the chain with `--종가 <close>`: the chain writes the valuation-date close to sheet 13 line 99 and matches it against `레터_주가.csv`. Without `--종가` line 99 stays blank and self-check ⑲ keeps the delivery gate closed.
- Prices come from Alpha Vantage. Store the key once with `python -X utf8 scripts/preflight.py --save ALPHAVANTAGE_API_KEY` (`/preflight` item ⑪). The free key allows 25 requests a day; when it runs out the price and index stages stop without making up values. Try again the next day, or save daily closes you are allowed to use as `레터_주가.csv` and `레터_지수.csv` (`#` source lines, then `date,close`) and give the close with `--종가`.
- The index stage runs only when the financial data date differs from the valuation date. When Alpha Vantage refuses it for the daily limit, the stage writes the day, its inputs (jurisdiction, both dates and the index setting) and the message to `_raw/지수받기/한도실패.json`. Later chain runs on the same day with the same inputs do not call Alpha Vantage again; they print the recorded failure. A new day or changed inputs call it again, and to retry on the same day you move that file out of `_raw/지수받기/`. Other failures (no key, network) are not recorded. The failure message is in Korean: `하루 한도(무료 키 25회)` means the daily limit of the free key (25 requests). A failed index stage does not close the delivery gate; it only leaves the market-move comparison without index data. The closing price stage keeps no such record and calls Alpha Vantage each time it runs.
- Check ㉟ (review number R-69) raises one warning for each critical or high item in the contradiction ledger (`_raw/모순장부.json`, item IDs `M-…`). A one-line review comment in `검토의견.R-69` does not close these warnings, and a hand-off ledger reason (`넘긴몫.py --사유`) does not either. Close them item by item under `건별` (per item) in the same review comment, keyed by the ledger ID, with a status text of at least 10 characters (`장부건별.최소글자` in `스크립트/자체검사문턱.json`), for example `"검토의견": {"R-69": {"의견": "Ledger high items handled one by one", "근거": "_raw/모순장부.json", "작성일": "2026-12-06", "건별": {"M-06-5afd29": "Checked: row 37 FY2023A to FY2025A equals loans and notes payable on the 10-K balance sheet; kept", "M-04": "Resolved as a definition difference: cash capex 1,063 and PP&E change plus depreciation 655 differ by disposals and FX; the forecast uses the cash flow line"}}}`. The self-check names each item still missing in Korean: ``건마다 `검토의견.R-69.건별 = {"M-…": "처리 상태와 까닭"}` 을 적는다`` means "for each item write `검토의견.R-69.건별 = {"M-…": "status and reason"}`". The kit accepts a status text that states how the item ended: resolved against a named source, carried into a scenario, unverifiable with its cause, or kept under monitoring with what is watched. Put the status first: the kit reads the head of the text (the part before the first colon, semicolon or full stop, up to 60 characters; `장부건별열린꼴` in `스크립트/자체검사문턱.json`). A head that says the item is left open, open, pending, unresolved or not resolved (or 미해결, 보류, 남김, 그대로 둠) does not close the item unless resolved, reflected or accepted comes before that word, and the self-check prints ``건별 처리 상태가 열린 꼴(…)이다``, which means "the per-item status is an open form". The kit reads only the head, so "Checked; left open because …" still closes, and words outside that list (for example `on hold` or `TBD`) are not caught: do not use them for an item that is not finished.
- Between the two dates `사이자본거래.py` also reads an ASR (accelerated share repurchase) final settlement in the financial date's quarterly report or an 8-K. It becomes an unverifiable candidate for lines 132 and 135 (shares received, and the cash when the sentence names it), put before the regular repurchase reason, and the lines stay blank until a person closes them. A business combination completed in (F, T] and its cash are kept as a reference event: a candidate change in net debt or non-operating assets that a person decides on. It does not touch lines 131 to 135.
- For a company with a finance arm (captive finance), A2 fills empty debt lines 37, 38, 45 and 46 from the sum of the axis members in the saved XBRL instance (`차원차입` in `_raw/원천_조립.json`) and records the finance members' assets and debt under `금융부문`. DCF fit check 7 (`DCF적합성.py`) warns when the finance segment holds 20% or more of assets or 30% or more of debt, and self-check 51 lists it as R-167 (Korean `금융 부문 비중`). Whether to value the finance arm apart and where finance receivables and finance debt go on sheet 13 is a person's decision. When a balance sheet subtotal leaves 1% of total assets or more unallocated, A2 raises a source question for each large unused balance sheet line, with the filed amount. A reason for a source question whose amount (with a unit) matches no filed amount raises a reason warning (`까닭경보`) in the hand-off ledger but does not stop the close.
- Self-check 71 reads the cash adjustment mark in the notes of WACC basis 10 (`WACC근거.10`): `cash adjustment done` or `cash-adjusted` (Korean `현금 보정 마침`) when the unlevered beta already carries the cash adjustment, `before cash adjustment` or `not cash-adjusted` (`현금 보정 전`) when it does not. The forms are `현금보정표지꼴` in `스크립트/자체검사문턱.json`.
- The optional memo (`scripts/build_en_letter.py`) states whether the delivery gate passed (open conditions are named in English), how many items are still open, which entries are TEST ONLY, and whether the earnings call transcript was read. A check 63 closed with `IR묶음.py 해당없음` (no call) or with a summary prints "earnings call transcript not read", and when the kit's call check finds a call sentence (in the saved earnings release, the same 8-K body, saved web material or the reason itself) the memo says the no-call record conflicts with the filing. A record made with `--콜있음` prints "earnings call held but the transcript was not read" with the filed call sentence. When the source assembly (`_raw/원천_조립.json`) records them, the memo also states how the model's column names map to the company's own fiscal year names (the model names a year by the calendar year in which it ends, so a 10-K's "fiscal 2025" ending in early 2026 is the `FY2026A` column), which reported years of a 52/53-week company had 53 weeks, and cash paid for business combinations inside the year-to-date column as filed (first from `사업결합.기준일누계` in the source assembly, which marks that cash as an acquisition candidate with a note and, at 0.1% of the last full year's revenue or more, a source question; the memo says whether the kit only marks the column or its acquisition size check lists it). When the source assembly records no 52/53-week year but the latest 10-K year ends in `_raw/companyfacts.json` fall on one weekday for at least three years (older facts can carry calendar month-ends), the memo reads the year ends from those facts with the kit's own rule, names the company fiscal year of the last reported column with its end date, and says the source assembly did not record the 52/53-week year. Without that information it writes none of these lines.

---

## Language

- The workbook's sheet names, labels, formulas, dropdowns, check descriptions and the notes the kit's tools write are in American English. At workbook close the kit checks the exported workbook. The delivery gate (`납품관문`) does not pass while a cell still holds a Korean word, a cell differs from the kit's translation table, a link is broken, or the recalculated numbers differ from the internal copy.
- Only kit file names, command flags and setting keys (`공시채움.py`, `--종가`) stay in Korean, and the check lists them by cell address. Any other Korean word left in a cell fails the check: text you write in Korean in the assumptions file, template guidance you leave unchanged and quotes from Korean source documents too (the failure names the kind). Write the assumptions file's prose in English.
- The kit itself is not fully translated. Script names, command flags, assumption-file keys and most tool console messages are in Korean, and so is most of the kit's `CLAUDE.md`.

---

## Reference Workbook Included

- [`examples/NVIDIA_DCF_T1118_EN.xlsx`](examples/NVIDIA_DCF_T1118_EN.xlsx) — Complete 17-sheet English DCF valuation workbook from *Value Your Own Stocks (Second Edition)* (valuation date November 18, 2026; financial data date July 26, 2026).

### The 17 Sheets Produced by ADDER

| Tab | Sheet Name | Role |
|---:|---|---|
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
| 12 | `12. Assumptions_scenarios` | **Single input sheet** — Bear/Base/Bull assumptions, basis, and sources |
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
  python -X utf8 scripts/base_rates.py --download --country US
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
