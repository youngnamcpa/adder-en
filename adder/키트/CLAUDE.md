# For readers: what Claude does with this kit (English summary)

This file is the rule book Claude follows when you ask it to value a company in this folder. Most of it is in Korean, which Claude reads; this section tells you, the user, what to expect. The rules below it decide; this summary does not change them. The commands are listed in `README.md` (Quick Start).

**What Claude does.** You type a request such as `Value MSFT for me`. Claude downloads the company's SEC filings once, assembles ten years of reported statements, runs research subagents in parallel (sources, revenue streams, peers and betas, external limits, cost drivers), fills the assumptions file `가정_<TICKER>.json` with a basis for every value, runs the calculation engine and the run chain, and builds the English workbook `짓기/<company>_DCF.xlsx` (18 sheets) and a Letter. It reuses only this folder's scaffold, rules and scripts, never workbooks made for other companies.

**Steps.**
1. Preflight: Python, packages, SEC contact email, write access (`/preflight`).
2. Dates and template: valuation date T, financial data date F (the last 10-Q or 10-K period end before T), the company's fiscal year-end month, and a template that fits the business.
3. Sources: SEC download, ten-year history, reported statements for sheet 13, rule fill of the rows the filings support.
4. Research and a first rough model, then a rough sensitivity ranking of the inputs.
5. One stop for your decisions (below), then the forecast, scenarios and narrative.
6. Run chain: engine, workbook build and fill, self-check, workbook close and English export, cross-check against the engine, hand-off ledger, delivery gate.
7. Hand-off items and review comments, the Letter.

**Where you decide.** Claude gives candidates and evidence, not the answer, at these points:
- the questions at the single stop: the credit rating basis for the cost of debt, whether to deduct non-controlling interests, the scenario axes (ranked by sensitivity, with the evidence range of each), and any value the model marks as a person's choice;
- notices that go ahead unless you object (peer sample, driver map), and correction notices when a fix changes the numbers you were shown;
- classifications of balances the tools could not place (operating, non-operating, debt);
- lines no tool can verify: dividends, repurchases and share issues between F and T, closed only with `Human confirmed: <source>` or `Confirmed none: <source>`;
- hand-off ledger items and review comments on warnings, and reading the earnings call transcript.

**When Claude stops and tells you.**
- A required preflight item is missing.
- A step does not produce what it should; Claude says what failed before going on.
- At the decision stop, until you answer. No research line changes what you were shown while it waits.
- A value cannot be found in the filings: the cell stays blank and marked unverified. Claude does not make up a number or fill a gap to pass a check.
- The delivery gate is not passed: Claude reports the open conditions; it does not change values to open the gate.

---

# ADDER (English Edition 1.2.1) — Mandatory US & English Operating Rules

> **CRITICAL — READ THIS SECTION FIRST (OVERRIDES LANGUAGE DEFAULTS BELOW)**
>
> 1. **100% American English Interface & Prose**: Conduct all user conversations, assumption stop-point questions, basis notes, review comments, narratives, and valuation letters in clear **American English**. Never output Korean text to the user or into deliverable cells.
> 2. **US Market Default (`SEC EDGAR`)**: Unless the user explicitly asks for another jurisdiction, every valuation targets a US-listed filer (`--국가 US` / SEC EDGAR `10-K`, `10-Q`, `8-K`, US Treasury par yield curve, BLS QCEW, and Damodaran US datasets). Ignore Korean-only tools (`OpenDART`, `DART MCP`, `LAW_OC`, `ECOS`, `KOSIS`).
> 3. **Assumptions JSON (`가정_<TICKER>.json`) — Schema Keys vs. Prose Values**:
>    - Keep all **JSON object keys** and **engine enum codes** (`"비관"`, `"기준"`, `"낙관"`, `"기중"`, `"기말"`, `"실측"`, `"유추"`, `"추정"`, `"확인완료"`, `"원문 확인"`, `"미사용"`, `"사용"`, `"예"`, `"아니오"`, `"포함"`, `"제외"`, `"세율수렴"`, `"백만달러"`, `"천달러"`, `"달러"`, `"비관낮음"`, `"비관높음"`, `"무방향"`, `"현금성"`, `"운전자본"`, `"영업자산"`, `"비영업자산"`, etc.) in their exact schema format so `dcf엔진.py`, `붓기.py`, and `자체검사.py` validate them without error (`export_en_workbook.py` automatically translates currency units and status enums in the exported Excel workbook).
>    - Write **all human-readable display names and free-text explanations in American English**, including:
>      - Segment and cost-driver display names (`구조.매출구분[*].이름`, `구조.원가줄[*].이름`) — e.g., `"Data Center"`, `"Gaming"`, `"Research and development"`, `"Sales and marketing"`.
>      - Every assumption's `근거` (Basis — start with `[Filing]`, `[Observed]`, `[Calculated]`, or `[Judgment]`), `출처` (Source), `비고` (Notes), `WACC근거`, `사유`, `검토의견` (Review comments, >= 15 characters in English), `Narrative`, and `서사연결`.
> 4. **Automatic 17-Sheet English Excel Workbook Output**:
>    - `워크북마감.py` automatically runs `scripts/export_en_workbook.py` at completion: it preserves the coordinate-verified internal copy at `짓기/_internal_ko.xlsx` (for `대조.py` and `자체검사.py`) and exports the user-facing `<Company>_DCF.xlsx` with English sheet names (`0. Summary`, then `1. Value_per_share` through `17. Driver_map_and_evidence`), English formulas/dropdowns and USD cents formatting, then checks the result: Korean left in cells the kit wrote, cells that differ from the kit's translation table, Korean in names or properties, broken links, and a recalculation match against the internal copy (LibreOffice or Excel; without either the match is skipped with a warning). The verdict is stored in the close record (`영문점검`) and the delivery gate (`납품관문`) blocks on a failure. Every cell that still holds a Korean word fails the check, whether a kit tool, the author's own text in the assumptions file, template guidance left unchanged or a quote from a Korean source put it there (the failure names the kind). Only kit file names, command flags and setting keys (`공시채움.py`, `--종가`) stay in Korean and are listed by cell address, so write the assumptions file's prose in English.
>    - You can also invoke `python -X utf8 scripts/export_en_workbook.py <input.xlsx> <output.xlsx>` directly at any time. For a workbook copied out of the run folder, add `--assumptions <run folder>/가정_<Company>.json` so the `0. Summary` text is paired from that folder's `_raw/요약글.json`.
>    - **Run chain**: `python -X utf8 스크립트/회차실행.py 돌기 --가정 가정_<TICKER>.json --국가 US` runs the default chain in order and skips stages already done with the same inputs. It assembles the sources, runs the engine, builds and fills the workbook, closes and checks it, cross-checks it against the engine and ends at the delivery gate (`납품관문`). The Korean letter stages and `레터*.py` scripts are no longer in the kit. A stage list such as `--단계 엔진,짓기,붓기,마감,대조` still works; `격자` is gone.
>    - **Sheet 13 from A2 (before the first run)**: the chain does not copy the assembled statements onto sheet 13. `스크립트/sec_원천.py` writes them to `_raw/원천_조립.json`, and no kit tool moves them into the assumptions file yet, so you move them: each line in its `원천` block goes to `원천.<line>`, one value per actual column in the order of `잔액일`, money amounts divided by `메타.환산배율`, and the source (the tags in `태그`) in `원천근거.<line>`. Share counts are the exception: the A2 table has lines 95, 96 and 97, but the assumptions file has no line 97 (sheet 13 computes it as 95 - 96), so leave 95 and 96 to `공시채움.py` below, do not copy 97, and enter line 98 by hand. Line 98 is a money amount, not a share count: the engine deducts it from equity value in the bridge (sheet 2), so a share count entered there is deducted as dollars. Self-check ⑳ raises an error when the line's evidence reads as a share count or the value equals `관측.우선주.주식수`, and a warning when the value is too large to be the preferred amount, but it cannot catch every case. Write it in the money unit of the assumptions file (the filed amount divided by `메타.환산배율`, like the other money lines) and choose the treatment in `구조.가치조정.우선주`: `없음` (no preferred stock) 98 = 0; `시가차감` (deduct at market value) 98 = preferred shares x preferred price / `메타.환산배율`; `부채성` (redeemable or classified as debt) put the amount in interest-bearing debt and 98 = 0; `지분동등` (economically equal to common, such as convertible preferred) 98 = 0 and put the common-equivalent share count in line 956. Record the preferred share count and price in `관측.우선주` (`주식수`, `종가`, `출처`, `기준일`). A2 reads the preferred carrying amount: it looks for the balance-sheet tags listed under `우선주태그` in `스크립트/sec_원천문턱.json` (PreferredStockValue and related names), and when one has a nonzero value in the financial data date column it records the amount in `_raw/원천_조립.json` under `우선주` as a candidate (tag, values by column and, when filed, the common-equivalent dilutive share count from `우선주전환주식수태그`). It does not copy the amount to line 98, because line 98 depends on the treatment; it raises a source question for line 98 in the hand-off ledger (`넘긴몫.py --보기`), open until line 98 has a value and its evidence, and self-check ⑳ warns while A2 shows preferred stock, line 98 is 0 and the treatment is `없음`. A2 also raises that question, even with line 98 at 0, when the filing carries only a preferred signal: a preferred share count (`우선주주식수태그`), cash from issuing preferred stock (`우선주발행태그`) or preferred dividends (`우선주배당태그`), and ⑳ warns while line 98 is 0 and no treatment is chosen. The tag list is a setting in that file, not in the code, and a filer can tag its preferred stock under a name the list does not have: read the balance sheet and the equity note before choosing `없음`. Then run `python -X utf8 스크립트/공시채움.py 가정_<TICKER>.json --적기` once. Its step ⑤-1 fills US shares issued and treasury shares (lines 95 and 96) from the A2 share rows, and its other steps fill depreciation (77, 78), lease lines (39, 47), single-segment revenue (86) and the non-controlling interest rate (220) by rule. The chain's `사이채움` stage runs only step ⑦ (lines 131 to 135), so without these two steps line 95 stays empty and the engine stops.
>    - **Between the financial data date and the valuation date**: when the financial data date (F) differs from the valuation date (T), the chain runs two more steps. `스크립트/사이자본거래.py` collects dividends, share repurchases and share issues in (F, T] from SEC filings into `_raw/사이자본거래.json`. The chain's `사이채움` stage (step ⑦ of `스크립트/공시채움.py`) then writes them to sheet 13 lines 131 to 135 (valuation-date column), which the engine carries from F to T. An event the tools cannot read is left blank as unverified, never filled with 0, and the delivery gate stays closed until a person closes it. If your chain does not list these steps, run them before the workbook stages: `python -X utf8 스크립트/사이자본거래.py --가정 가정_<TICKER>.json --국가 US --ticker <TICKER>`, then `python -X utf8 스크립트/공시채움.py 가정_<TICKER>.json --적기`.
>    - **Closing a line by hand**: enter the value in the valuation-date column of sheet 13 (the assumptions `원천` block) and start the third evidence entry of that line (`원천근거.<line>[2]`) with `Human confirmed: <source>`, or with `Confirmed none: <source>` when there was no event. Name the filing or announcement after the colon. The Korean marks `사람 확인: 출처` and `없음 확인: 출처`, which the kit's own messages print (the hand-off ledger `넘긴몫.py --보기`, self-check and the blank line's closing note), are the same marks (`출처` = source) and work the same way. Replace `출처` or `<source>` with the real source: a placeholder such as `source`, `N/A`, `TBD` or a pending word does not close the line. The source is also refused when it negates the mark or reads as a test entry (`NOT confirmed`, `not verified`, `unconfirmed`, `placeholder`, `not an observed fact`, `TEST ONLY`, `dummy`), and when it claims there was no event but hedges it (`may`, `might`, `could`, `likely`, `apparently`, `subject to change`; a quoted filing sentence and the month May do not count). The kit names the reason in Korean before the closing note: `적은 표지를 받지 않았다(…)` means "the mark you wrote was not accepted (…)", `표지를 부정하는 말 · 시험 표식` means "words that negate the mark or a test mark", and `없음 주장에 양태 낱말` means "a hedge word in a no-event claim". A source with a pending fragment is refused too: a bracketed `(tentative)`, `(interim)` or `(provisional)`, or `가확인` and `임시 확인` (tentatively confirmed); the kit prints `미결 토막 「…」 이 있어 출처로 받지 않는다`, which means "the source holds a pending fragment, so it is not accepted". `Confirmed none` is itself a no-event claim, so a hedge anywhere after it refuses the mark, and "no" followed by a noun such as items, dividends or repurchases counts as a no-event claim. A colon form such as `pending: none` is read as a heading and accepted. A closed value is still compared with the year-to-date value that ends at F: when it equals that value, or the closing text names a year-to-date period (`nine months`, `YTD`) or a period ending on or before F, `사이자본거래.py --닫힘견줌` prints a warning (`닫힘 경보`, closed-value warning). The line stays closed; check that the value belongs to (F, T]. These marks belong in the evidence entry. A `넘긴몫.py --사유 <key> "<reason>"` reason is checked differently: write the decision and its source, because a reason that is only the mark can be refused for stating no decision.
>    - **Prices (Alpha Vantage)**: US closes and the index proxy come from Alpha Vantage (`ALPHAVANTAGE_API_KEY`). Store the key with `python -X utf8 scripts/preflight.py --save ALPHAVANTAGE_API_KEY` (`/preflight` item ⑪). The free key allows 25 requests a day. When the limit is used up the price and index stages stop and make up no values. Run them again the next day, or save daily closes from a source you are allowed to use as `레터_주가.csv` and `레터_지수.csv` in the run folder (lines starting with `#` name the source, then `date,close`), leave the `주가` and `지수` stages out of the stage list, and give the valuation-date close with `--종가`. The closing price stage (`주가`) is off by default and the chain runs only `지수`: turn it on with `--단계 주가 --종목 <TICKER>` (it writes `레터_주가.csv`), then run the chain with `--종가 <close>`, which fills sheet 13 line 99 and matches it against `레터_주가.csv`. Without `--종가` line 99 stays blank and self-check ⑲ keeps the delivery gate closed.
>    - **Index stage and the daily limit**: the index stage runs only when F differs from T. When Alpha Vantage refuses it for the daily limit, the stage writes the day, its inputs (jurisdiction, both dates and the index setting) and the message to `_raw/지수받기/한도실패.json`, and later chain runs on the same day with the same inputs do not call Alpha Vantage again: they print the recorded failure. A new day or changed inputs call it again; to retry on the same day, move that file out of `_raw/지수받기/`. Other failures (no key, network) are not recorded. The failure message is in Korean (`하루 한도(무료 키 25회)` = the free key's daily limit of 25 requests). A failed index stage does not close the delivery gate. The closing price stage keeps no such record and calls Alpha Vantage each time it runs. A successful index stage is remembered too (`_raw/지수받기/성공.json`): later chain runs on the same day with the same inputs do not call Alpha Vantage again while `레터_지수.csv` still holds the same number of rows.
>    - **Earnings material and call transcript (self-check 63)**: self-check 63 closes the delivery gate until the latest earnings material has been read in full. The chain's `IR` stage runs `python -X utf8 스크립트/IR묶음.py 받기 --가정 가정_<TICKER>.json`, which saves the 8-K Item 2.02 exhibits (press release, shareholder letter, slides) of the financial data date's quarter to `_raw/IR/<date>/`. The earnings call transcript is not downloaded by any tool. Read the full transcript and record it with `python -X utf8 스크립트/IR묶음.py 전사 --가정 가정_<TICKER>.json --파일 <transcript.txt> --출처 <URL>` when the site allows a plain download, or with `--출처 <URL> --글자수 <characters without spaces> --화자수 <speakers> --질의응답 예` after reading it in a browser (`--분기 직전` records the previous quarter's call, which the check asks for as a warning). A transcript under 12,000 characters counts as a summary and does not pass. If the company held no call, run `python -X utf8 스크립트/IR묶음.py 해당없음 --가정 가정_<TICKER>.json --까닭 "<reason, at least 10 characters>"`. The tool checks that record against the saved press release, the same 8-K body, saved web material and the reason itself, and refuses it (exit code 1) when one of them has a sentence about a call being held. If the company held a call but no transcript can be obtained, add `--콜있음`: the record then says "call held, transcript not read" and the check raises a warning instead of passing silently. A no-call record already written that conflicts with a filed call sentence is an error for the current quarter and a warning for the previous quarter. When the material and the transcript are read, run `python -X utf8 스크립트/IR묶음.py 읽음 --가정 가정_<TICKER>.json --누가 본선 --메모 "<what changed in the assumptions>"`. `python -X utf8 스크립트/IR묶음.py 점검 --가정 가정_<TICKER>.json` shows what is still missing (exit code 0 when complete). A review comment does not close check 63.
>    - **Native English build (optional)**: `회차실행.py --언어 en` builds the workbook in English from the generator (`templates/en/`, `짓기/<Company>_DCF.en.xlsx`) and writes the `0. Summary` sheet in English. It needs the English summary manuscript `_raw/요약원고.en.json`; without it the English stages are skipped. The export step above leaves such a workbook as is.
>    - **Contradiction ledger items (self-check ㉟, R-69)**: Check ㉟ (review number R-69) raises one warning for each critical or high item in the contradiction ledger (`_raw/모순장부.json`, item IDs `M-…`). A one-line review comment in `검토의견.R-69` does not close these warnings, and a hand-off ledger reason (`넘긴몫.py --사유`) does not either. Close them item by item under `건별` (per item) in the same review comment, keyed by the ledger ID, with a status text of at least 10 characters (`장부건별.최소글자` in `스크립트/자체검사문턱.json`), for example `"검토의견": {"R-69": {"의견": "Ledger high items handled one by one", "근거": "_raw/모순장부.json", "작성일": "2026-12-06", "건별": {"M-06-5afd29": "Checked: row 37 FY2023A to FY2025A equals loans and notes payable on the 10-K balance sheet; kept", "M-04": "Resolved as a definition difference: cash capex 1,063 and PP&E change plus depreciation 655 differ by disposals and FX; the forecast uses the cash flow line"}}}`. The self-check names each item still missing in Korean: ``건마다 `검토의견.R-69.건별 = {"M-…": "처리 상태와 까닭"}` 을 적는다`` means "for each item write `검토의견.R-69.건별 = {"M-…": "status and reason"}`". The kit accepts a status text that states how the item ended: resolved against a named source, carried into a scenario, unverifiable with its cause, or kept under monitoring with what is watched. Put the status first: the kit reads the head of the text (the part before the first colon, semicolon or full stop, up to 60 characters; `장부건별열린꼴` in `스크립트/자체검사문턱.json`). A head that says the item is left open, open, pending, unresolved or not resolved (or 미해결, 보류, 남김, 그대로 둠) does not close the item unless resolved, reflected or accepted comes before that word, and the self-check prints ``건별 처리 상태가 열린 꼴(…)이다``, which means "the per-item status is an open form". The kit reads only the head, so "Checked; left open because …" still closes, and words outside that list (for example `on hold` or `TBD`) are not caught: do not use them for an item that is not finished.
>    - Between the two dates `사이자본거래.py` also reads an ASR (accelerated share repurchase) final settlement in the financial date's quarterly report or an 8-K. It becomes an unverifiable candidate for lines 132 and 135 (shares received, and the cash when the sentence names it), put before the regular repurchase reason, and the lines stay blank until a person closes them. A business combination completed in (F, T] and its cash are kept as a reference event: a candidate change in net debt or non-operating assets that a person decides on. It does not touch lines 131 to 135.
>    - For a company with a finance arm (captive finance), A2 fills empty debt lines 37, 38, 45 and 46 from the sum of the axis members in the saved XBRL instance (`차원차입` in `_raw/원천_조립.json`) and records the finance members' assets and debt under `금융부문`. DCF fit check 7 (`DCF적합성.py`) warns when the finance segment holds 20% or more of assets or 30% or more of debt, and self-check 51 lists it as R-167 (Korean `금융 부문 비중`). Whether to value the finance arm apart and where finance receivables and finance debt go on sheet 13 is a person's decision. When a balance sheet subtotal leaves 1% of total assets or more unallocated, A2 raises a source question for each large unused balance sheet line, with the filed amount. A reason for a source question whose amount (with a unit) matches no filed amount raises a reason warning (`까닭경보`) in the hand-off ledger but does not stop the close.
>    - Self-check 71 reads the cash adjustment mark in the notes of WACC basis 10 (`WACC근거.10`): `cash adjustment done` or `cash-adjusted` (Korean `현금 보정 마침`) when the unlevered beta already carries the cash adjustment, `before cash adjustment` or `not cash-adjusted` (`현금 보정 전`) when it does not. The forms are `현금보정표지꼴` in `스크립트/자체검사문턱.json`.
>    - The closed-value check also reads a one-quarter period. A closing text that names a three-month period ending on or before F (`three months ended August 2, 2026`) raises the closed-value warning. So does a text that names F's own quarter (`in the third quarter`, `in Q3`), or a value equal to the value of F's quarter, when the text has no (F, T] date or declaration word (`payable`, `of record`, `today declared`); a text that cites only an 8-K declaration is not compared with that value. The warning now reaches self-check ⑳ (one warning per line), the hand-off ledger and the delivery gate. The ledger holds a critical line keyed `사이닫힘값:<line>:<value>`; a changed value opens a new line. Correct the valuation-date value to the between-dates value or, when the value is right, close the line with `넘긴몫.py --사유 사이닫힘값:<line>:<value> "<source and the period the value covers>"`. That reason also moves the self-check ⑳ warning to the list. The gate's fix hint says this in Korean: `사이닫힘값 줄(13번 N)은 사람이 닫은 값이 (재무기준일, 평가기준일] 값이 아닐 수 있다는 경보다` means "the closed-value line for line N warns that a value a person closed may not belong to (financial data date, valuation date]". In the closing mark, `no` or `zero` followed by any word is a no-event claim, `to our knowledge`, `we believe`, `we think` and `reportedly` are hedges, `next week` and `next month` are pending words, and a hyphen or dash may stand in for the colon (`pending - none`).
>    - Between the two dates the kit also reads a passive dividend declaration (`a quarterly dividend of $1.62 per share was declared`, as in a 10-Q subsequent event note) and dates a `today declared` press release by its header date. When an ASR candidate and an unverifiable regular repurchase stand together on lines 132 and 135, the evidence cell opens with one summary of both (`Summary: …` in the English workbook), so the 300-character cut keeps the regular repurchase basis.
>    - The hand-off ledger reads a reason (`넘긴몫.py --사유`) clause by clause and judges each clause about this line by how it ends. A clause that ends open (in progress, waiting, future, obligation, condition, hedge, question, not finished), such as `still under review`, `the auditor disagrees`, `we will confirm next week` or `which may change`, refuses the reason. A clause that names a disagreement passes when it says there is none (`no disagreement`) or when a later clause says how it ended (`It was resolved on 2026-11-20 at 46 days`); `the disagreement remains` refuses. A reply or consent word closes when it is used as a received fact, a date or a source (`per the company reply dated 2026-11-20`, `consent obtained`, `no reply needed`) and stays open when the reply has not come (`no reply received`). Clauses whose subject is another row (`row 37 is still under review`) or a source document are left out. Write the decision in finished form with its source; if the decision is not made, leave the line open. The kit prints the refusal in Korean: `마디가 끝나지 않은 서술(…)로 … 결정이 아직 열려 있습니다` means "the clause ends unfinished, so the decision is still open", and `이견 「…」 을 적고 그 뒤에 이견을 받는 끝남 마디(…)가 없습니다` means "the reason names a disagreement and no later clause says how it ended". The forms are `넘긴몫까닭경보.가림.마디끝` in `스크립트/자체검사문턱.json`. Self-check ⑭ likewise refuses an effective tax rate reason whose fourth entry ends open (`awaiting`, `once received`, `in progress`, a bracketed `(tentative)` or `[TEST]`; forms `세율까닭열림꼴`). When two linked run folders share a name, the ledger's link notice and warning carry each run's assumptions fingerprint head and ledger time (`가정 지문 …, 장부 작성 …`).
>    - A reason for a source question that carries a filed amount is checked against sheet 13 at the valuation-date column: `moved to row N` (put, placed, added or included in row N) is refused when row N holds less than the filed amount, and `not put in any row` is refused when a row already holds that amount; `left out of the model` passes when the row is an explicit exclusion. When finance receivables stay outside the bridge while finance debt stays in interest-bearing debt, the ledger raises a reason warning, and DCF fit check 7 raises a finance asymmetry warning (R-167) when the share of finance debt in interest-bearing debt exceeds the share of finance receivables in the bridge by 0.3 or more (`금융비대칭몫` in `스크립트/sec_원천문턱.json`). For a balance sheet with no current subtotals A2 compares total assets and total liabilities with all detail rows, and reads extension tags and dimensional facts of the filed balance sheet (inline XBRL) as unallocated source question candidates, marked as finance receivables or debt when the name looks like one. Values are not moved; a person decides the row. A 52/53-week company whose older 10-K balance dates are calendar month-ends is now recorded from the latest run of year ends on one weekday (at least three years). The earnings call check also reads call sentences such as `investor earnings call` and `4Q 2026 Earnings Call` in an 8-K Item 7.01 or EX-99.2, so a no-call record conflicts with them.
>    - A value on lines 131 to 135 that a person changed by hand is now checked like a hand-closed line even when no unverifiable event touched it: when the valuation-date value differs from the between-dates output, when the `[Default]` mark the tool left is changed, or when the third evidence entry carries a hand-close mark. Close it with `Human confirmed: <source>` in the third entry (or `Confirmed none: <source>` with the value 0). Self-check ⑳, the hand-off ledger (key `사이확인불가:<line>`) and the gate print the head `사람이 바꾼 사이 자본거래 값이 사람닫음 표지로 닫히지 않았다: 13번 N`, which means "a between-dates value a person changed is not closed with a hand-close mark: line N". A `Confirmed none` mark on a nonzero value is refused (`없음 표지 「…」 인데 기준일 열 값이 … 이다` means "a none mark, but the valuation-date value is …"). A no-event claim must name an event (`no buybacks`, `no dividends declared`; `no change in policy` alone does not close the line), and a claim that also says an event took place (`approved`, `declared`, `repurchases of 1M`) does not close it: the kit prints `없음 주장이 사건(…)에 대한 것이 아니라` ("the no-event claim is not about an event") and `없음 주장과 함께 사건 「…」 이 있다고 적어` ("the text says an event took place next to the no-event claim"). A clause of the source that ends open is refused with `마디 「…」 끝이 열림` ("the clause … ends open"); a document described in a relative clause (`a plan which may be used`) is not a hedge.
>    - The closed-value check reads `three months ended D` as the quarter of F when the period starts before F, even if D is after F, does not count a date after `ended` or `through` as an (F, T] mark, and reads year-to-date words as arithmetic when the closing text names a date range that starts after F (`covers August 3 to November 1, 2026`). A `--사유` reason on a `사이닫힘값` line that names only periods ending on or before F is refused: `사유가 재무기준일 … 이하 기간만 적었다` means "the reason names only periods on or before the financial data date". Name the (F, T] period or date (declaration, record or payment date, or a range that starts after F), or say that the earlier value stands in for it (`upper bound`, `as a proxy`, `(F, T] amount not filed`). The kit also reads a record date written as `holders … at the close of trading on` and an `announced today … has declared` release dated by its header. When a periodic report says an authorization was fully used in a month after F, the line 132 reason carries a candidate (the authorization total less the repurchases up to F) as text only (`Candidate (reference only, not entered as a value)` in the English workbook); it does not hold when part of the authorization was used before the year-to-date period began.
>    - The hand-off ledger closes a disagreement only with a clause about this line (another row, `only` or `partly` does not close it), keeps `once received`, `upon receipt` and a reply due date open, reads text in brackets as its own clause, reads business facts in progress (`receivables continue to grow`) as reasons rather than open decisions, reads `does not agree` as a disagreement, and accepts `withdrew the objection`, `which was pending, has concluded` and `this row is final`. Amounts in an English reason are matched to the cited note (from `NOTE 1:` to the next note) or to the companyfacts value with the same tag and year. A source question accepts `Added to row N` and `not put in any row` as decisions, and `left out` for debt is refused when that amount is in no row, unless finance debt and finance receivables are both left outside the bridge. A2 prefers 10-K and 10-Q facts over DEF 14A and S-8 facts for the same date, reads company extension axes for debt, and raises a source question when a line jumps five times or more between columns while the filings disagree. The finance asymmetry check is measured both ways, and for a company with a finance segment the R-165 and R-167 signals carry a fingerprint (`(의견에 적을 수: …)` means "can be written in the review opinion: …") that the review opinion quotes to close them. Self-check ⑭ reads open forms outside the first two entries with the ledger's clause rules. The link notice names the fingerprint of the assumptions file (`가정 파일 지문`) and the warning the fingerprint written in the ledger and result files (`장부 · 결과 파일에 적힌 가정 지문`).
>    - A `Confirmed none` claim (value 0) on a line where the tool raised an unverifiable event is now matched to that event. It is refused when the tool read an (F, T] event amount for the line (`없음(0)으로 닫았는데 도구가 (F, T] 사건을 읽었다` means "closed as none (0), but the tool read an (F, T] event"), and otherwise it closes only when the text carries a mark that covers (F, T]: a range or a month that starts after F, a declaration or payment word, or an 8-K or press release dated after F. The quarterly report for F covers only up to F and is not such a mark (`없음 주장이 도구가 세운 확인 불가 사건(…)을 맞대지 않았다` means "the no-event claim does not answer the unverifiable event the tool raised"). A month whose first day is on or before F (`in October 2026` when F is October 2) and a later quarter name without a date (`fourth quarter`) are not marks. The line stays open in self-check ⑳, the hand-off ledger and the gate.
>    - A hand-close mark now closes only a no-event claim or a source that confirms the value. A source that says an event was decided (`dividend declared`, `buyback approved`, `결의함` meaning "resolved") is refused even with a value, while `paid` can confirm a value. Hearsay (`as management said`, `IR told us`), an unfinished check (`not finished`, `incomplete`, `yet`, so `no buybacks as yet` is refused too) and an exception or future condition (`other than`, `except`, `for now`, `is expected`) are refused wherever they stand. A modal verb inside quotes (`"may" be declared`) is not a decision. The kit prints `사건 「…」 이 있다고 적어` ("says the event … took place"), `전언` (hearsay), `끝나지 않은 확인` (unfinished check), `예외 · 앞날` (exception or future) and `끝나지 않은 서술` (an unfinished clause, judged with the hand-off ledger's clause rules). Self-check ⑳ and the ledger now print an open line's value with `닫는 표지 없음` ("no closing mark") or `적은 닫는 표지를 받지 않음` ("the closing mark written was not accepted"), and `엔진은 이 값 … 을 그대로 이월 다리에 쓰는데 사람이 닫지 않은 값이다` means "the engine uses this value in the bridge although no person closed it"; only a blank line says `엔진은 빈칸을 0 으로 읽어` ("the engine reads the blank as 0").
>    - A `--사유` reason on a `사이닫힘값` line is accepted only when it names an (F, T] date or period or says that the earlier value stands in as a proxy or upper bound. A quarter name (`third quarter`, `Q3`, `3Q`, `quarter ended`), a range that starts on or before F and a reason with no period (`per the 10-Q`) are refused: `분기 이름 「…」 은 (F, T] 표지가 아니다` means "a quarter name is not an (F, T] mark", `범위 「…」 가 재무기준일 이하에서 시작한다` means "the range starts on or before the financial data date", and `사유에 (재무기준일 …, 평가기준일 …] 기간 · 날짜가 없다` means "the reason names no date or period between the two dates". The closed-value check now also compares a hand-closed value with the year-to-date and quarterly values of periods that ended before F (up to 370 days before, `F앞값일` in `스크립트/사이자본거래문턱.json`) when the value is that value rounded to its own digits (`값 = F 앞 기간 값` means "the value equals the value of a period before F"), reads `quarter ended F`, and does not read a bracketed date without an event word or a cover page share date as an (F, T] mark. This comparison needs a fresh `사이자본거래.py` run; an older `_raw/사이자본거래.json` has no such values.
>    - The hand-off ledger closes a disagreement with a lone resolving clause (`it was resolved`) only for the nearest disagreement before it, and reads account names in a resolving clause against the assumption row names, so a clause about another account does not close this line. A reply or dispute in progress (`reply "pending"`, `has not withdrawn`) stays open, `did not object` does not keep the line open, and after a past objection `fixed at X` alone is refused (`지난 반대 뒤 해소 마디가 없다` means "no clause resolves the past objection"). `agreed with the auditor at N days` is refused when N is not in the line's text, a number in a dropped draft tail is matched only with the source after it, and the ledger reads note heads such as `(23) Subsequent Event` and `12. Profit per share`. Self-check ⑭ judges the fourth entry of an effective tax rate reason with the same clause rules, accepts facts in progress or ahead (`the exemption continues`) and keeps `partly confirmed` open. A link notice that caught a run folder whose ledger and result files hold no assumptions fingerprint says so (`… 가정 지문이 없어 … 지문으로 확인하지 못했습니다` means "no assumptions fingerprint, so it could not be checked by fingerprint").
>    - A2 raises a source question for a contingent consideration liability (from companyfacts and the fair value axis facts of the saved instance) when its valuation-date value is 1% of total assets or more, with the filed amount; in earlier columns only it adds a caution. A column jump question also stands when the tag chosen for a line differs between columns and the value jumps more than five times; the question is unnumbered (`열간 급변 N …`, a column jump on line N), so moving values with A2 does not close it and only a reason does. When finance debt and finance receivables are both taken out of the bridge, DCF fit check 7 warns when interest-bearing debt leaves out non-finance debt (`차입 누락`, share `차입누락몫` in `스크립트/sec_원천문턱.json`) and names the A2 source debt. A review opinion may write the R-165 and R-167 fingerprints in English as `Exclusion fingerprint <hex>` and `Finance fingerprint <hex>` (or `Financial fingerprint <hex>`; `지문영어낱말` in `스크립트/자체검사문턱.json`); a number without the hex is still refused. The driver source reads employee counts with the company name as subject and adds two groups in one sentence (hourly and salaried, full-time and part-time; `직원구분낱말` in `스크립트/동인원천문턱.json`).
>    - A `Confirmed none` claim that cites a document is now matched to the documents filed between the two dates that `사이자본거래.py` saves (`사이문서` in `_raw/사이자본거래.json`: form, Item and event date, and for a saved 8-K its subject and period end). The claim is refused when the cited document records this line's event or the tool raised this line's unverifiable event from it (`없음 주장이 인용한 문서가 이 칸 사건을 적었다` means "a document the no-event claim cites records this line's event"), and when a cited 8-K is not evidence: an earnings release (Item 2.02) for a period that ends on or before F, an Item other than 7.01 or 8.01, an 8-K on another subject or filed before F, an accession number missing from the filing list, or a 10-Q cited as an 8-K (`없음 주장이 인용한 8-K 가 (F, T] 에 사건이 없다는 근거가 아니다` means "an 8-K the no-event claim cites is not evidence that there was no event between the two dates"). On a line where the tool raised no unverifiable event, another cited source such as the 10-Q still closes the line next to such an 8-K. A `Confirmed none` that sets to 0 an (F, T] event the tool entered from the filings ([Filing]) is reopened (`도구가 (F, T] 사건을 읽어 이 칸에 넣었다` means "the tool read an (F, T] event and entered it on this line"). The closing hint no longer offers the date of an 8-K after F as a way to close: the date of an earnings release or an officer 8-K is not evidence of no event.
>    - A US between-dates output built by an earlier kit (`_raw/사이자본거래.json` without the keys in `미국산출필수키` of `스크립트/사이자본거래문턱.json`: values before F and the document list) is reported: `사이자본거래.py --닫힘견줌` ends with a finding (`옛 산출 경보`, old output warning), the hand-off ledger holds the critical line `사이미실행` (`사이 자본거래 산출이 옛 판이다` means "the between-dates output is an old version"), and self-check ⑳ and the gate stay closed until the between-dates stage runs again (`회차실행.py 돌기 --단계 사이,사이채움`). A refused `--사유` reason on a `사이닫힘값` line is now kept on that ledger line under `사유못닫음` (`사유` the reason, `까닭` the refusal, `시각` the time); a reason already accepted for the same key stays. When F's balance sheet has no dividends payable tag but the earlier annual report has one, the line 133 note reads `F 태그 없음` ("no tag at F") instead of "no balance at F". The hand-close decision forms add `approved maintaining … dividend` and `dividend of $X per share declared`; a no-event claim on a nonzero value is refused (`사건 없음을 적었는데 기준일 열 값이 …` means "says there was no event but the valuation-date value is …"); and hand close and self-check ⑭ judge open clauses with the same function as the hand-off ledger (`마디열림판정`) plus the extra open forms `열림판별덧꼴` (hearsay, `not finished`, a negated `yet`, `partly confirmed`, `confirmed except`).
>    - A2 compares each column of a line filled from tags of different breadth with the broad tag and raises an unnumbered question when double counting and a missing item offset (`열마다 넓은 태그 상쇄`, broad tag offsets by column); a broad tag change that explains a subtotal gap is written as one assembly note. A column jump reason is matched to the current row value on sheet 13 and the question reopens when the value changes (`사유 못 닫음`, reason cannot close). A company without a finance segment axis whose finance receivable balances (installment, loan or device payment receivables) reach 1% of total assets gets a use question for them (`유동화차입표지`, `할부채권제외꼴` in `스크립트/sec_원천문턱.json`). Without a segment axis, the missing debt check (`차입 누락`) takes as its floor the surface debt less the amounts a person set apart on explicit exclusion or debt-like rows, and its warning head (`차입 누락(금융 차입 · 금융채권 비대칭)`, missing debt with the finance debt and receivables asymmetry) reaches the hand-off ledger line and the gate. Self-check ㉘ warns when indefinite-lived intangible assets (companyfacts `IndefiniteLived…` at the valuation date, such as spectrum licenses; `무기한무형` in `스크립트/자체검사문턱.json`) seem to sit in the amortisation base of line 18. The company type table adds US telecom words, a software type removed by financial ratios is not brought back by relative weight, and employee count sentences in the present tense (`has`, `employs`) are read last. A contradiction ledger status written as `resolved` (any case) is read as resolved and the original text is kept (`상태원글`).
>    - Hand-off ledger reasons: `agreed with the auditor at N days` is refused whenever N is not the current value; hearsay such as `said in the call` stays open; a lone `it was resolved` with no disagreement before it stays open. Account names in a reason are matched to the other row names after removing spaces and a current or non-current qualifier: a name that equals another row or its component is another row, and a name that contains this line's name or that another row also holds is undecided. `the former` and `the latter` pick the earlier or later of two disagreements.
>    - **First-user fixes (fiscal month, anchors, kept values)**: `가정열맞춤.py` takes `--결산월 <month>` and writes `기간.결산월` before relabeling the columns. When `_raw/` holds the SEC submissions (or companyfacts dei) and their fiscal year end differs from `기간.결산월`, `가정열맞춤.py` stops without changing the file and `sec_fetch.py` ends with exit code 1 after the download; both print the command to fix it (`결산월 어긋남` means "fiscal month mismatch", `고칠 명령` "command to fix"). A 52/53-week year end in the first days of a month counts as the month before. When the history check (`이력판정.py`) ran without the periodic anchors, DCF fit check `DCF적합성.py` does not judge history and names the anchor step (`sec_앵커.py --결산월 N`, then `이력판정.py`); when the anchors appeared later it asks only for the history check again (`이력: 재료 없음` means "history: no material"). The between-dates fill (`사이채움`) no longer erases a value or text a person wrote on lines 131 to 135 whose mark was refused: it lists the cell as not filled with the reason and the way to close it. A refusal on line 133 caused by a dividend declaration (`declared`, `결의`; `사람닫음배당낱말꼴` in `스크립트/사이자본거래문턱.json`) adds how to write it: the cash paid in (F, T] with `Human confirmed:` and the payment and document, or 0 with `Confirmed none:` when payment is after T; the amount declared at F stays in dividends payable. When F's balance sheet has no dividends payable tag and no earlier value, the 10-Q note sentence that places the declared dividend in a liability line (`미지급배당원문꼴`) is quoted under `F 태그 없음`. A2 reads annual acquisition cash filed only in a company extension tag (`사업결합확장꼴` in `스크립트/sec_원천문턱.json`), writes it for that year under `사업결합.확장태그` with a caution and a source question (`회사 확장 태그의 인수 현금`). The US company type reads an Item 1 head split by formatting, adds software and cloud words, and when no type word scores it holds the financial fingerprint candidate as a question (`물음: 유형 낱말 점수가 모두 0`). The Letter names a dividend declaration refusal, a history check without anchors and extension tag acquisition cash in English. `스크립트/명세지문.json` carries the fingerprint of the current line spec (sheet 15 check text changed), so scaffolds built by this kit fill without a fingerprint error.
>    - **Valuation Memorandum (`Letter_<TICKER>.md`)**: generate it with `python -X utf8 scripts/build_en_letter.py 가정_<TICKER>.json --workbook 짓기/<Company>_DCF.xlsx -o Letter_<TICKER>.md` (the workbook sits in `짓기/`). The memo states the delivery gate result, the open items in `_raw/넘긴몫.json`, entries marked TEST ONLY, defaults still awaiting a person, whether the earnings call transcript was read (from `_raw/IR묶음.json`: a `해당없음` no-call record or a summary prints "earnings call transcript not read", a no-call record that the kit's call check (`IR묶음.콜근거`) contradicts is called a conflict with the filing, and a `--콜있음` record prints "earnings call held but the transcript was not read"), and the (F, T] capital transaction bridge. It reads the scenario cell address from the workbook's coordinate map. Without a workbook file it says that no workbook was found. When the source assembly (`_raw/원천_조립.json`) records them, the memo also states how the model's column names map to the company's own fiscal year names (the model names a year by the calendar year in which it ends, so a 10-K's "fiscal 2025" ending in early 2026 is the `FY2026A` column), which reported years of a 52/53-week company had 53 weeks, and cash paid for business combinations inside the year-to-date column as filed (first from `사업결합.기준일누계` in the source assembly, which marks that cash as an acquisition candidate with a note and, at 0.1% of the last full year's revenue or more, a source question; the memo says whether the kit only marks the column or its acquisition size check lists it). Without that information it writes none of these lines. A hand-closed line 131 to 135 that the closed-value check flags gets a line naming why (the year-to-date value or the value of F's quarter, or the period the closing text names). A line changed by hand without an accepted hand-close mark reads "changed by hand but not closed with a hand-close mark", a refused hand-close mark names the kind of refusal in English, and a closed-value warning whose `--사유` reason the kit refused stays open and says why the reason was refused. A `Confirmed none` line that the kit reopens because the tool read an event on it reads "closed as none by hand but reopened by the kit" with the reason in English; a closed-value warning names the earlier period whose value the line equals; and a refused closed-value reason names the quarter name, the range that starts on or before F, or the missing period. A refused closed-value reason that the ledger keeps for the current value is quoted with its English refusal and time; a refusal kept for an earlier value is not written. A `Confirmed none` reopened because a cited document records the event, because a cited 8-K is not evidence, or because the tool had entered the event on the line says so in English, and an old between-dates output is named with the way to rebuild it. The memo also names a possible missing debt (DCF fit check 7) and indefinite-lived intangibles in the amortisation base (self-check 28) when the kit raises them.
> 5. **English Preflight & Setup Commands**:
>    - Preflight check: `python -X utf8 scripts/preflight.py` (or `/preflight`)
>    - Save SEC contact email privately: `python -X utf8 scripts/preflight.py --save SEC_CONTACT_EMAIL`
>    - Optional US base-rate panel: `python -X utf8 scripts/base_rates.py --download --country US`

---

# 이 프로젝트의 규칙

이 폴더에서 하는 모든 작업에 아래 규칙을 적용한다.

## 먼저 — 모델링 요청을 받았으면 읽기 전에 던진다

**첫 도구 호출은 A1(공시 원본 받기)이고, 갈래 발사는 A1 이 끝난 바로 뒤다. 이 파일을 다 읽고 나서 던지면 늦다.**
규칙과 절차서가 3,000줄이 넘어 읽는 데 앞머리가 통째로 드는데, 그동안 아무 갈래도 안 돈다.
A1 은 몇 분 걸린다. **A1 을 백그라운드 셸로 걸어 두고 그 사이에 읽는다.** A1 이 끝났다는 알림을 받으면 바로 갈래를 던진다(아래 「A1 먼저」).

던질 것 다섯. 프롬프트는 `.claude/갈래/` 에 파일로 있으니 그대로 쓴다 — 그 자리에서 새로 쓰지 않는다.

    B1 매출 정찰(웹)          .claude/갈래/B_매출스트림.md    (축의 숫자를 주는 공시 표만 먼저 · 재무제표는 A 몫 · 국내 12분·미국 10분 · 출처 종류 체크리스트)
    C1 유사기업 후보          .claude/갈래/C1_유사기업후보.md (싼 층만 · 국내 8분·미국 10분 — B1 을 기다리지 않는다)
    D  외부 제약(법령·산업 상한·원가 울타리) .claude/갈래/D_외부제약.md (B1 과 나란히 — B 는 축, D 는 울타리 · 국내 8분·미국 10분)
    A2 주석·원천 조립·검산    .claude/갈래/A2_원천조립.md     (A1 원본 확보는 본선이 빠르게 한 뒤 · 국내 10분·미국 12분)
    A3 동인원천               .claude/갈래/A3_동인원천.md     (A2 와 나란히 · 도구 `스크립트/동인원천.py` 중심 · 국내 10분·미국 12분)

**시작 시점은 둘로 갈린다**(2026-10-16 — 순서도와 같은 그림).

    t=0(첫 호출)   A1(`dart_fetch.py` · 미국 `sec_fetch.py`) · 금리 · 시장 자료(`market_data.py`), 셸만
    A1 뒤         B1 · C1(경로 ①, 싼 층) · D 발사 · 관문(DCF 성립 · 모델 형태) 다음 A2 · A3 · C1-b(부문 비례 슬롯, A1 이 받은 원문의 부문 비중)

**A1 먼저, 갈래 B1 · C1 · D 는 A1 이 끝난 뒤에 던진다(5차 · 6차 회차 1번).** B1 · C1 · D 는 A1 이 받은 공시 원문을 읽는다. 갈래를 먼저 던지면 공시 없이 끝난다.
두 회차 모두 처방이 듣지 않았다. 5차는 갈래를 백그라운드로 던졌는데 갈래가 끝날 때까지 본선 차례가 돌아오지 않았다. 6차는 Agent 호출과 A1 을 한 응답에 넣었는데
하네스가 한 응답의 도구 호출을 차례로 돌리고 Agent 호출은 그 갈래가 끝날 때까지 막아, A1 이 갈래 뒤(11분 뒤)에 돌았다. 두 번 다 B1 · D 를 공시 국면만 다시 던졌다.
어느 하네스에서든 맞는 차례는 이것이다.

    1. 첫 응답: A1 하나(가정열맞춤이 필요하면 앞에 잇는다, `python 스크립트/가정열맞춤.py … && python 스크립트/dart_fetch.py …`).
       셸을 백그라운드로 걸 수 있으면(run_in_background) 걸어 두고 이 파일을 읽는다. 못 걸면 끝날 때까지 기다린다.
       준비점검 · 금리 · 시장 자료(`market_data.py`)처럼 공시를 읽지 않는 셸 명령은 A1 과 함께 걸어도 된다.
    2. A1 이 끝난 다음 응답: 갈래 B1 · C1 · D 를 던진다. 갈래를 백그라운드로 던질 수 있으면 그렇게 하고 그 사이 관문 · A2 · A3 차례로 간다.
       백그라운드가 안 되는 하네스면 세 갈래를 한 응답에 함께 던지고 끝날 때까지 기다린다(A1 이 이미 끝났으니 공시를 읽는다).
    3. 한 응답에 Agent 호출과 A1 을 함께 넣지 않는다. A1 을 갈래보다 앞 응답에 둔다.

갈래 산출의 `사유` 에 「A1 미도착」 이 있으면 A1 이 끝난 뒤 그 갈래를 **공시 국면만** 다시 던진다(B1 · D 지시문의 「다시 던질 때」). 버리지 않고 같은 파일에 이어 쓴다.
`회차실행.py` 는 원천 · 동인원천을 고른 실행에서 A1 산출이 없으면 이 차례를 화면에 알린다.

A1 앞에 가정 템플릿을 `가정.json` 으로 복사했으면 먼저 `python 스크립트/가정열맞춤.py 가정.json --평가기준일 YYYY-MM-DD [--재무기준일 YYYY-MM-DD]` 를 돌린다. 템플릿의 날짜와 열은 보기 값이라 그대로 두면 `--가정` 이 보기 날짜의 보고서를 받고 열도 보기 날짜에 남는다(2026-12-03 2차 결함대장 3).
A1 원본 확보는 본선이 한다 — `dart_fetch.py --회사 … --가정 가정.json`(손으로 주면 `--기준일` = 재무기준일 · `--평가기준일` = 평가기준일 — 「평가 설정」 날짜 둘) 한 줄이 API 재무 · 앵커와 **원문 둘 이상**(기준일 보고서 —
정정본 우선 · 최신과 과거 사업보고서)을 함께 받는다(미국 `sec_fetch.py --기준일 …` 은 **기준일 분기 보고**(기간 끝 ≤ 기준일 + 7일 중 가장 늦은 정기 보고 — 제출이 기준일 뒤여도) · 직전 보고 ·
기준일 앞 마지막 연차 · 기준일 뒤 첫 보고 원문 — 2026-10-25 FX-C · `--기준일` 없이 받으면 옛 동작(최신 둘)이라 기준일 뒤 10-Q 만 남을 수 있다). 관문 ③ · C1-b · A2 · A3 가
**같은 원문 파일**을 읽는다. **관문이 멈추면 이미 돈 B1 · C1 · D 는 끝까지 두고** 그 산출을 멈춤 문항(배수 대안)의 재료로 쓴다 — 버리지 않는다.

**A1 바로 뒤 — 최신 실적 IR 묶음과 콜 전사(1.1.11).** `python 스크립트/IR묶음.py 받기 --가정 가정.json`(회차실행 단계 `IR`)이 재무기준일 분기의
실적 발표 묶음(미국 8-K Item 2.02 첨부 — 보도자료 · 주주서한 · 발표자료 / 국내 잠정실적 · 기업설명회 공시)을 `_raw/IR/<재무기준일>/` 에 받는다.
**본선은 멈춤 전에 그 묶음과 콜 전사(이번 · 직전) 전문을 처음부터 끝까지 읽는다** — 다음 분기 가이던스의 구성(유기 · 인수 몫) · 마진이 오른 까닭 ·
새 투자 계획은 정기보고서가 아니라 여기서 나온다. 전사는 `IR묶음.py 전사`(글 파일, 또는 브라우저로 끝까지 읽고 잰 값 — 자동 받기를 막는 게시처는
우회하지 않는다), 콜이 없는 회사는 `해당없음 --까닭`, 다 읽었으면 `IR묶음.py 읽음 --누가 본선 --메모 <가정에 닿은 것>`. 하나라도 비면 자체검사 63 이
**오류**로 막는다(검토 의견으로 닫지 않는다). 웹조사 갈래가 요약만 보고 콜을 「봤다」로 적은 회차가 이 자리에서 났다.

**멈춤 도달 시각 = max(A2, A3, B1, C1) + E 비용동인 + 동인 지도 v0 + 배선된 모형의 거친 민감도.** (2026-10-16 재편)
D 는 이 계산에 안 든다(상한이 B1 과 같아 대개 먼저 끝난다). 늦으면 E 는 D 없이 가고 「D 미도착」을 적는다.

**E 는 여기서 안 던진다.** `.claude/갈래/E_비용동인.md` 는 **A3 가 끝나고 합류(2-1단계)를 지난 뒤** 던진다 —
원가 · 판관 · 연구개발 · 인건비 · 유지투자 · 감가상각 · 운전자본 각각의 동인 후보를 실적 시계열로 재어(변동계수 · 표본 밖 오차)
`구조` 블록 초안을 낸다. 본선은 그 초안으로 **동인 지도 v0**(`_raw/동인지도.json` + 가정의 `구조`)을 세우고, 그 배선된
모형으로 거친 민감도를 돌려 **시나리오 축과 동인 판단 칸의 순위**를 낸다. **축은 원가 배선 뒤에 고른다** — 원가를 매출비율로
걸었는지 설비계수로 걸었는지에 따라 판가 · 물량 축의 순위가 뒤집히기 때문이다(「동인 지도 규칙」 절).
**깊이 등급**(「평가 설정」)이 1 이면 E 를 갈래로 던지고, 2 · 3 이면 갈래 없이 도구 판(`python 스크립트/동인진단.py`)만 돌린다.

**B2 · C2 · F 는 여기서 안 던진다 — 셋 다 멈춤 뒤 워밍 창에서 돈다.**
- `.claude/갈래/B2_스트림심화.md` 는 **B1 이 끝난 즉시** 던지고 멈춤을 막지 않는다. B1 은 두 회차 모두 **시간이 아니라 문서 4건
  상한에서** 걸려 끝났다(LG엔솔 4.5분/4건 · 한화오션 6분/4건) — **시간만 늘리면 아무것도 더 못 본다.** 그래서 B1 의 상한을 문서
  건수에서 **출처 종류 체크리스트**로 바꾸고 깊은 재료는 뒤로 옮겼다. B2 가 가져오는 것은 시장 통계의 정의와 점유율(CP2) ·
  판가와 전가(CP3)다. **공장별 명목능력(옛 CP1)은 F 의 몫으로 옮겼다.** 후속이 기다리는 것은 CP2 까지다. 합치는 것은
  `스크립트/스트림병합.py` 가 하고, 두 국면이 갈리면 고르지 않고 모순 장부 `M-09` 로 올린다. B2 는 축을 지우지 못하지만
  **축을 더할 수는 있다 — 「축 추가 통지」**로.
  **B2 가 축의 신뢰도를 올리면 그 축은 B2 값을 쓴다** — B1 값은 `신뢰도_B1` · `근거범위_B1` 에 남는다(2026-10-24 W18 · 2026-10-25 총괄 —
  「B1 칸은 덮지 않는다」의 예외. 내리거나 같은 등급의 보강은 종전대로 `보강_B2` 에만).
- `.claude/갈래/C2_유사기업재료.md` 는 **C1 이 핵심 표본을 확정한 즉시** 던진다. 중간 층(시가총액)과 비싼 층(5년 시세 · 베타 ·
  잔차상관 · companyfacts)에 **운영 지표**(매출총이익률 · 판관비율 · 매출 대비 CAPEX · 운전자본 회전일수 · 정상 영업이익률)가 더해졌다.
  체크포인트 셋(CP1 시가총액 · CP2 핵심+예비 βU · CP3 넓은 표본)과 **답 도착 후 SLA**(워밍이 CP2 까지 갔으면 2분, CP1 까지면
  국내 5분·미국 12분)가 있다. **후속 단계가 기다리는 것은 CP2 까지다. CP3 에 묶지 않는다.**
- `.claude/갈래/F_투자능력.md` 는 **멈춤 문항을 낸 즉시** 던진다(깊이 등급 1). 약정액 · 공시 투자 계획(CP1) → 능력(생산설비 · 매장 ·
  서버 · 좌석 · 인원 · 파이프라인) · 능력 한 단위당 투자 · 리드타임 · 램프업(CP2). 능력 증분과 프로젝트 투자를 **값으로 짝지어**(검사 ㊷) 동인 지도의 성장 CAPEX ·
  매출 Q 노드에 넘긴다. 2 · 3등급은 도구 판(`python 스크립트/투자능력.py --공시만`)만. 도구 판은 등급과 무관하게 `회차실행.py` 사슬의
  「투자능력」 단계(동인원천 뒤 · 외부 호출 없음)가 돌린다(6차 회차 8번). 깊이 1 에서 F 갈래를 빼도 `_raw/투자능력.json` 이 선다. F 갈래가 쓴 판은 덮지 않는다.

**멈춤을 안 막는다고 병목이 없는 것이 아니다** — 워밍 창의 셋이 늦으면 4단계(값 확정)가 밀린다. 그래서 셋 다 체크포인트와 SLA 가 있다.

**모든 갈래는 `.claude/갈래/_공통_실행환경.md` 를 먼저 읽는다** — 인코딩·인증·안전속도·
캐시·소유·예산 규약이 거기 한 벌로 있다. **갈래 프롬프트에 그 내용을 다시 적지 않는다.**

**이 폴더의 모델링은 서브에이전트 사용이 절차의 일부다. 예외가 없다.**
**직렬로 대체하지 않는다.** 갈래가 하는 일은 「빨리 하기」가 아니라 **본선이 안 보는 것을
따로 보는 것**이다 — B 는 공시 밖을 훑고(본선은 공시만 본다), C 는 남의 회사를 훑고,
A2 는 원문을 읽어 본선의 API 값을 검산하고, A3 · E 는 비용이 무엇을 따라 움직이는지를 실적 시계열로 잰다.
직렬로 가면 **그 눈이 통째로 없어진다.**
실측: 데이터센터 8,700억(시가총액의 1.5배)을 놓친 것도, 회귀 βU 표본이 무너진 것도
그 눈이 흐릿했던 자리였다.

**서브에이전트 도구가 막혀 있으면 회차를 시작하지 않는다.** 그 사실을 사용자에게 알리고
**멈춘 채 묻는다.** 「막혀 있으니 직렬로 간다」는 스스로 정할 일이 아니다 —
사용자가 열어 줄 수 있는 것을 혼자 닫는 셈이 된다.

**갈래를 던지기 전에 권한부터 본다**(2026-10-23 결정 — 기본은 「권한을 연다」). 실측(네이버 회차): 준비점검 열세 항목이 전부 통과였는데
B1 · C1 이 서브에이전트 안에서 WebSearch · WebFetch · 셸 실행이 권한 거부되어 문서 0건으로 멈췄고, D 는 법제처 인증값(`LAW_OC`)이 없어
조문 원문을 못 열었다. 그래서 준비점검에 ⑭ 법령 조회(LAW_OC · 접속 1회)와 ⑮ 갈래 권한(설정의 허용 규칙에 python 실행 · WebSearch ·
WebFetch 가 있는가 — 읽기만 한다)을 더했다. **회차를 열면 `python -X utf8 스크립트/준비점검.py` 를 갈래와 함께 던지고**, ⑮ 가
「없음」이면 갈래가 멈출 수 있다는 것을 사용자에게 먼저 알린다 — 권한은 사람이 앱 설정(또는 `~/.claude/settings.json` 의
`permissions.allow`)에서 연다. **에이전트가 권한 설정 파일을 고치지 않는다**(보안 설정이다). 갈래가 권한 거부로 실패하면 산출 파일에
`status: "실패"` 와 사유를 남기고, 본선은 그 갈래를 직렬로 대신하지 않고 멈춰 묻는다. DART MCP 는 ADDER 가 공시를 찾아 쓰는
연결이다(한국 회사면 필요 — 준비점검 ⑩). 법령 MCP 같은 다른 범용 연결은 있으면 쓰는 선택 재료다. 없거나 끊겨 있으면 그 사실을 적고, 가정의 원천 칸에 적는 재무 수치는 여전히 DART · SEC API 직접 호출에서만 받는다.

**준비점검은 열여덟 항목이다(2026-11-29 — 아래 문단을 지우지 않고 보완한다).** ⑱ DATA_GO_KR_KEY(공공데이터포털 주식시세 — 국내 종목) · ⑲ ALPHAVANTAGE_API_KEY(미국 종목)가 더해졌고 ⑯ ECOS_API_KEY 는 국내 지수와 원화 환율에 쓴다. 시세는 `시세창구.py` 가 이 공식 창구들에서 받는다 — 종전 창구(네이버 금융 `api.finance.naver.com` · `m.stock.naver.com` · 야후 `query1.finance.yahoo.com`)는 robots.txt 가 자동 접근을 전부 금지해 쓰지 않는다. 키가 없으면 값을 만들지 않고 멈춘다(금지된 창구로 돌아가지 않는다). 무료 창구는 수정주가를 주지 않아 국내는 기준가격(종가 − 대비)의 어긋남으로, 미국은 분할 내역으로 앞 구간을 고친다 — 국내 쪽 방법은 실제 분할 종목으로 검증하지 못했다(조정한 날을 `사건[]` 으로 낸다). 국내 쪽 방법은 실제 키로 다시 확인했다(2026-11-29 — 5대1 분할 둘의 날짜와 계수, 주식배당 권리락을 잡았고 분할 계수는 주식수 비율로 맞춘다). 미국은 무료 키가 일봉을 최근 100거래일만 주므로 회귀 창은 주봉 계열(`미국주별`)로 받는다 — 평가기준일이 그보다 앞이면 그날의 일별 종가는 받지 못한다(값을 만들지 않는다). 공식 창구의 주봉은 다 끝난 주만 주므로 기준일이 든 주가 덜 끝났으면 그 앞 주가 마지막이다. 미국 지수는 무료 공식 창구가 없어 S&P 500 을 따르는 상장지수펀드로 대신한다. 키는 설치 때 `준비점검.py --설치` 한 번으로 차례로 받는다.

**준비점검은 열여섯 항목이다(2026-10-25 온보딩 — 위 문단을 지우지 않고 보완한다).** ⑯ ECOS_API_KEY · ⑰ KOSIS_API_KEY(선택 — 있음과 꼴만 본다)가
더해졌다. ⑤ 는 쓰지 않는 번호다(레터 영상 점검을 걷었다. 번호는 당기지 않았다). 키트 도구는 아직 두 키를 읽지 않는다 — 없어도 회차는 돈다. 필수 키(OpenDART 인증키 · SEC 연락처)가 둘 다 없고 둘 다 「나중에」도 아니면
준비점검이 첫 시작 안내를 띄우고 종료 1 로 멈춘다(어느 나라 회사도 받을 수 없다). 발급 · 설치 절차는 키트 폴더의 `시작하기_인증키.md` 이고, 배포본에는 어떤 키도 넣지 않는다.

**A1(원본 확보)은 본선이 먼저 한다.** 관문(현금흐름할인법 성립 판정)이 그 산출물을
바로 기다리기 때문이다. A2 · A3 부터 갈래로 가른다. A1 을 부르는 때는 갈래 발사보다 앞 응답이다(위 「A1 먼저」).

**검증은 넷을 나란히 던진다** — V1 · V2 · V3(`.claude/갈래/V1_검증.md` …)과 **V4 동인지도검증**(`.claude/갈래/V4_동인지도검증.md`).
던지기 전 덤프는 재계산본에서 뜬다(6차 회차 15번). `회차실행.py` 의 「재계산본」 단계가 LibreOffice 로 다시 저장한 사본을 `_회차실행/재계산/` 에 두고
`_회차실행/재계산/재계산본.json` 에 상태를 적는다. 상태가 「됨」 이 아니거나 원본해시가 지금 워크북과 다르면 덤프에 값이 없다. 그때는 V 갈래에 그 사실을 넘기고 V 는 값 판정을 하지 않는다.
V4 는 동인 지도와 엔진 `구조` · 가정 값 · 근거가 서로 맞는지, 연결 검사 ㊶~㊽ 과 자체검사 52(시나리오 전파)의 결과를 읽는다. 깊이 등급 3 은 V4 를 안 던지고 연결 검사만 본다.

**기법 검토 갈래 S 는 신호 단계 뒤, 워크북에 붓기 앞에 한 번 던진다**(`.claude/갈래/S_기법검토.md`). 먼저 `python 스크립트/기법검토.py 가정.json` 으로 재료를 짓는다.
S 는 기법마다 쓸지 적고 되돌릴 재료, 반영 권고, 사람이 정할 것을 돌려준다. 가정은 고치지 않는다. 닫힘은 자체검사 72(R-185)가 본다.
S 가 본 뒤 가정을 고치면(값이든 근거든) 회차실행 「기법재료」 가 재료를 다시 짓고 「기법검토」 대조는 불통이 된다. 불통 글이 바뀐 기법 줄을 이름하니 S 에 그 줄만 다시 보게 하고 재료해시를 고친 뒤 `--단계 기법검토` 를 다시 돈다. 가정 고침이 끝난 뒤 S 를 던지면 이 되풀이가 없다.

## 어디를 고치는가 — 이 문서를 여는 첫 규약

**「모델을 고쳐라」는 언제나 본체를 고치라는 뜻이다. 예외가 없다.**

    본체    저장소/시작키트          ← 정본. 규칙(이 문서) · 스크립트 · 스캐폴드 · 스킬 · 갈래
    회차    Desktop/클로드 로컬세션/<회사>   ← 종목 하나의 작업 자리

**사본을 만들지 않는다.** 예전에 `규칙파일` 이라는 2벌이 있었고 매 회차 md5 로 대조해야
했다. **사본이 있으면 고칠 자리가 둘이 되고, 한쪽만 고치면 조용히 갈라진다.**
2026-08-28 에 폐지했다(`_폐지_규칙파일_20260828`). 다시 만들지 않는다.

- **회차 폴더에서 결함을 만나도 고치는 곳은 본체다.** 회차 폴더의 스크립트는 본체에서
  복사해 온 것이고, 거기서만 고치면 **그 종목이 끝나는 순간 같이 사라진다.**
  본체를 고치고 → 회차로 다시 복사하고 → 회차에서 돌려 확인한다. 순서를 뒤집지 않는다
- **경량 회차도 마찬가지다.** 경량은 엑셀 워크북을 안 만들 뿐, 도구는 **본체 최신 것을
  그대로 끌어다 쓴다.** 경량 전용으로 갈라진 스크립트를 만들지 않는다
- **회차를 시작할 때 본체에서 도구를 새로 복사한다.** 지난 회차 폴더에서 옮겨 오지 않는다 —
  그 사이에 본체가 고쳐졌을 수 있고, 그러면 이미 고친 결함을 다시 만난다
- **스캐폴드와 좌표 지도는 한 벌이다 — 함께 복사하고 함께 둔다.** (2026-10-02 신설)
  `DCF_워크북_스캐폴드.xlsx` 와 `DCF_워크북_좌표지도.json` 은 생성기가 같이 낸 짝이고, 붓기·대조·자체검사는
  좌표 지도로 칸을 찾는다. **하나만 새로 복사하면 값이 엉뚱한 칸에 들어간다**(실측 2026-10-01: 줄 하나 차이의
  낡은 지도로 부은 일곱 벌이 전부 종료 코드 0 이었고, 둘은 대조도 0곳이었다). 그래서 둘에 같은 **배치 지문**이
  들어 있다 — 붓기는 스캐폴드의 지문이 없거나 지도와 다르면 종료 코드 2 로 멈추고, 확인한 짝에서만 그 지문을
  부은 워크북에 물려 준다. 대조는 워크북·좌표 지도·스캐폴드 셋의 지문을 견준다.
  **지문은 꼬리표다 — 지문이 든 스캐폴드를 엑셀로 열어 줄·열을 끼우거나 줄을 맞바꾸지 않는다.** 지문은 그대로 남는데
  칸 자리가 지도와 달라진다(실측 2026-10-02: 줄 하나를 끼운 스캐폴드에 부은 값이 빈 줄에 들어갔고 엑셀 오류도 대조 어긋남도 0이었다).
  그래서 붓기·대조·`좌표.py --확인`·`좌표점검.py --지도` 가 **구조도 견준다** — 값 있는 칸(부은 워크북은 수식 칸)이 전부
  지도의 「칸」 표 안에 있는지, 줄 이름이 지도의 「줄이름지문」과 같은지. 다르면 종료 코드 2 다. 배치를 바꿀 일은 생성기에서 하고
  스캐폴드와 지도를 함께 다시 낸다. 스캐폴드의 줄 이름만 고쳤으면 `python 스크립트/좌표지도보강.py --다시` 로 지도의 표를 다시 읽는다.
  **부은 워크북 곁에는 부을 때 쓴 좌표 지도를 둔다** — 본체의 배치가 바뀌면 지문도 바뀌므로, 옛 지도가 없으면
  대조가 그 워크북을 받지 않는다(시끄럽게 멈춘다 — 조용히 틀리지는 않는다).
    `python 스크립트/좌표.py --확인 워크북.xlsx`   그 워크북이 곁의(없으면 키트의) 좌표 지도와 짝인지
    `python 스크립트/도구대조.py`                  회차의 스캐폴드·좌표 지도가 서로 짝이고 본체와 같은지
  지문 없이 부으라는 `--지문없이` 는 옛 스캐폴드를 급히 볼 때만 쓴다 — 그 워크북은 「지문 미확인」으로 남고 납품본이 아니다
- **원본 받기는 회차 폴더에서 한다. 본체에서 받으면 정본이 더러워진다.**
  `dart_fetch.py`·`sec_fetch.py` 는 `_raw/` 를 **스크립트의 부모 폴더**에 잡는다.
  회차 폴더는 본체의 `스크립트/` 를 복사해 쓰므로 제자리에 떨어지는데, **본체의 스크립트를
  그대로 돌리면 본체에 떨어진다.** 실측: SEC 연결 시험을 본체에서 돌려 `companyfacts.json`
  (4.2MB)·10-K·10-Q 가 정본에 쌓였다. **두 스크립트가 이제 본체에서는 멈춘다**
  (정말 필요하면 `YN_본체쓰기허용=1`).
- **검사를 늘리기 전에 「어느 층이 비어 있는지」를 먼저 센다.**
  검사 목록을 층으로 늘어놓고 **검사가 0개인 층**을 찾는다 — 매출·능력 / 마진·영구 /
  투자·회수 / 세금 / **자본비용** / **운전자본** / **가치 브리지·주식수**.
  실측(2026-08-28): 검사 열여덟 개가 다 통과한 모델에서 **자본비용 층에 검사가 0개**였고
  거기서 「주식이 채권보다 쌌다」가 나왔다(⑲). 이어서 센 **운전자본 층도 0개**였고
  재고·매입채무 회전일수가 아예 비어 **유령 현금 1,902억**이 서 있었다(㉑).
  **「무엇을 검사할까」보다 「어디가 안 보이나」가 먼저다.**
  빈 층을 찾았다고 반드시 검사를 만들 필요는 없다 — 「여긴 다른 검사가 겸해 본다」고
  적는 것도 답이다. 다만 **비었다는 사실은 적어 둔다.**
- **회차가 끝나면 본체와 회차의 도구가 같은지 대조한다.** 다르면 회차에서만 고친 것이
  남아 있다는 뜻이다
- **판을 올릴 때(스캐폴드 행이 밀릴 때) 사람이 만들 것은 `행이전_vN.py` 하나다.**
  `_시트지도` 를 v11·v12 와 같은 규약으로 노출하면 **`좌표점검.py` 가 그 이동표를 스스로
  읽어** 옛 좌표를 역산한다 — 도구에 손으로 사전을 추가할 일이 없다. 그다음 둘을 돌린다.
    `python 스크립트/좌표점검.py --자기확증`   행이전과 코드가 같이 옮겨졌는지
    `python 스크립트/좌표점검.py`              문서·문구가 따라왔는지 — **0건** 확인
  **어느 한쪽만 하면 `--자기확증` 이 운다** — 행이전만 만들고 코드를 안 옮겨도,
  코드만 옮기고 행이전을 안 만들어도. 실측(v13 모의): 가짜 행이전_v13 을 심자 도구가
  사전 갱신 없이 새 좌표를 알았고, 코드가 안 따라온 자리 일곱을 정확히 짚었다.
  왜 이렇게까지 하는가 — 실측(v12 정비): 코드끼리는 전부 맞았는데 사람이 읽는 자리
  **97곳**이 옛 판이었다. 가정_스키마.md 가 시점가정을 옛 범위로 안내했고, 엔진 화면
  문구가 「189행에 직접 적으십시오」라 말했다(코드는 213 을 읽는다). **시키는 대로 하면
  값이 엔진이 안 읽는 칸에 들어가는, 조용히 틀리는 종류다.**

**경량 회차** = 엑셀 워크북 없이 가정 JSON · 엔진 · 자체검사만으로 값까지 가는 회차.

## 평가 설정

<!-- 대상회사만 적으면 나머지는 아래 규칙대로 스스로 정한다. -->
- 대상회사: **회사명 (종목코드)**
- 평가기준일: **비워 두면 오늘(분석하는 날)이다. 정한 값을 여기 적는다**
- 재무기준일: **비워 두면 아래 규칙대로 정하고, 정한 값을 여기 적는다**(평가기준일 전에 제출된 마지막 정기보고서의 기간 끝 — 2026-10-25 날짜 둘)
- 표시통화·단위: **대상회사 재무제표의 표시통화를 따른다**
- 재무제표는 연결 기준. **다만 연결로 갈지는 2단계에서 판정한다 (아래 「모델 형태 판정」)**
- 평가방법: 현금흐름할인법(DCF) — FCFF / WACC
- 깊이 등급: **비워 두면 2** (1 = 대표 사례 — E 비용동인 · F 투자능력을 갈래로 전부 · 2 = 기본 — E · F 는 도구 판만 ·
  3 = 다수 종목 일괄 — 도구 판만, V4 대신 연결 검사만). A3 동인원천은 등급과 무관하게 늘 돈다 (2026-10-16 신설)

**날짜는 둘이다(2026-10-25 결정 · 계약 `연구/평가기준일_날짜둘_20261025/01_계약.md` · `스크립트/기준일.py`).** 평가기준일 T 는 분석하는 날이고
정보를 마감하는 날이다. 재무기준일 F 는 T 전에 제출된 마지막 정기보고서(감사 · 검토를 거친 재무상태표)의 기간 끝, 곧 **회사의** 분기말이다.
가정 파일에는 `메타.평가기준일`(T) · `메타.재무기준일`(F)로 적고, 도구는 두 날짜를 `기준일.py` 한 곳에서 푼다 — 어느 도구도 `메타.평가기준일` 을
직접 읽어 뼈대를 세우지 않는다. **재무기준일이 없으면 평가기준일과 같다(옛 판)** — 이월 연수 0 이라 옛 가정 파일 · 회차는 값이 그대로다.
근거 — 국제가치평가기준은 평가기준일을 재무제표 날짜에 묶지 않고 그날 시장이 알 수 없던 정보만 막으며, 보고서에 두 날짜를 나란히 적게 한다
(IVS 101 20.01(g) · IVS 102 10.04 · IVS 106 30.06(r)). 다모다란도 평가하는 날 알 수 있는 가장 새로운 정보로 갱신하라고 한다(렉쳐노트 1권 p.121).
국내 합병 외부평가도 분석기준일과 직전 재무상태표를 가르고 그 사이에 생긴 일(유상증자 등)을 가감한다.

**두 날짜를 스스로 정하는 법.** 사람이 날짜를 대지 않으면 이렇게 잡는다.

1. **평가기준일은 오늘(분석하는 날)이다.** 시장이 쉬는 날이어도 날짜는 그대로 두고, 시장 자료는 직전 영업일 값을 쓰며 실제 날짜를 근거 칸에 적는다
2. **재무기준일은 평가기준일에서 직전 분기말**을 후보로 삼는다 — **그 회사의 회계 분기말**이다.
   12월 결산이면 3·6·9·12월 말이지만, 1월 결산(엔비디아류)이면 4·7·10·1월의
   회사 분기 종료일이고, 회계 분기말이 달력 말일과 며칠 어긋나는 회사(코카콜라류)는
   **공시 기준일 그대로** 쓴다 — 달력 말일로 당겨 적지 않는다
3. 그 기간의 보고서가 **평가기준일까지 실제로 접수됐는지 확인한다** — 국내는 DART, 미국은 SEC 제출 이력. 분기·반기보고서는 기준일로부터 45일, 사업보고서는 90일 안에 내게 되어 있어 **분기말 직후에는 아직 없다**
4. 없으면 **재무기준일만 그 앞 분기말로 한 칸 물러난다**(평가기준일은 물리지 않는다). 있을 때까지 물러나되, 두 칸 넘게 물러나면 멈추고 왜 그런지 알린다
5. 정한 두 날짜를 **평가 설정에 적고, 왜 그 날로 잡았는지 한 줄로 남긴다.** `python 스크립트/기준일.py 가정.json` 이 두 날짜 · 이월 연수를 찍고,
   재무기준일이 회사 분기말이 아니거나 두 날이 200일 넘게 떨어지면 경보한다(재무기준일이 평가기준일보다 늦으면 오류)

**어느 값이 어느 날의 것인가.** **시장 자료는 평가기준일 T 로 받는다** — 주가 · 국고채 · 회사채 · ERP · CRP · 부도 스프레드 · 베타 창 끝 · 유사기업 종가 ·
시가총액 · 시가 가중 D/E 의 E · 유통주식수 · 환율 · 법령 시행일. **재무 원천은 재무기준일 F 로 받는다** — 정기보고서 · 재무 API · 원문 · 신고서 · 앵커와
운전자본 · 유무형자산 기초 · 순차입 · 비지배지분 장부. 시장 자료를 F 로 받거나 재무를 T 로 받지 않는다(T 가 분기말이 아니면 그 분기 보고서는 아직 없다).
**두 날 사이(F, T]의 정보는 쓴다** — 잠정실적 · 가이던스 · 새 계약 · 가격 동향은 첫 예측 열 추정의 근거이고(잠정실적은 검토 전 숫자라 실적 열에 넣지 않는다),
증자 · 자기주식 · 배당 같은 자본거래는 **이월 다리**에 든다(「주당가치 규칙」). T 뒤에 처음 생긴 것만 값에 넣지 않는다(「숫자 규칙」 끝의 정보 셋 가르기).
도구는 `--가정 가정.json` 을 받으면 자기 쪽 날짜를 `기준일.py` 로 푼다. 날짜 인자를 손으로 줄 때 — 재무 도구의 `--기준일` 은 **재무기준일**, 시장 도구의
`--date` · `--기준일` 은 **평가기준일**이다(별칭 `--재무기준일` · `--평가기준일` 로 쓰면 헷갈리지 않는다 · 공용 다리 `스크립트/기준일인자.py`). 가정과 다른
날을 주면 도구가 경보한다. (F, T] 자본거래는 `사이자본거래.py` 가 공시에서 모은다(「재무제표를 가져올 때」).

**예측기간은 재무기준일에서 계산한다**(재무기준일이 없으면 평가기준일). 명시적 예측기간의 끝은 재무기준일이 속한 해로부터 다섯 번째 해의 말이고, 첫 열은 재무기준일 다음 날부터 그해 말까지의 잔여 기간이다. 9월 말이 기준일이면 첫 열은 4분기 한 분기(0.25년)이고 전체가 5.25년, 12월 말이면 첫 열이 없어 5년이 된다. 평가기준일이 그 뒤여도 열은 그대로이고 **할인 시점의 0 도 재무기준일이다** — 평가기준일 값은 엔진이 (1 + 자기자본비용)^τ 로 이월한다(τ = (T − F) 일수 ÷ 365 · 2번 161~167 · 「주당가치 규칙」). **연수를 손으로 적지 말고 날짜에서 계산한다.**

**52/53주 회계연도 — 결산월과 기간 축(1.1.9).** 회계연도 말이 「X월의 마지막 Y요일」 · 「X월 말일에 가장 가까운 Y요일」인 회사는 재무기준일이 달력 월말에서
며칠 벗어난다. 재무기준일은 **공시 기준일 그대로** 적고(위 2), **결산월은 회계연도 말 날짜에 가장 가까운 월말의 달**로 적는다(9-03 → 8 · 11-02 → 10 · 06-27 → 6).
기간 축(`기간축.py`)은 재무기준일이 월말이 아니고 가장 가까운 월말과 10일 안이면(원천 조립 `sec_원천` 의 근접과 같은 폭 · F < T 일 때) **열을 그 월말로 세운다** —
회계연도 말 평가 판정과 누계 개월(9M · 1H · 1Q)이 그 월말을 쓰고, 이월 연수는 실제 재무기준일로 잰다(두 날이 갈린 사실은 `결과.기간.월말맞춤` 에 남는다).
그 월말이 결산월의 회계연도 말도 분기 말도 아니면 결산월이 틀린 것이라 기간 축과 `sec_원천` 이 같은 함수(`기간축.결산월어긋남`)로 멈추고 바른 결산월을 알린다.
재무기준일을 달력 월말로 바꿔 적거나 `기간.표기` 로 열 이름만 덮어 우회하지 않는다. 1.1.8 축으로 가정을 채운 회사는
`python 스크립트/가정열맞춤.py <가정.json> --옛ID` 가 소수 개월 열 키(8.9M26A)를 새 열(9M26A)로 옮긴다.

## 역할

너는 20년 경력의 산전수전을 다 겪은 주식투자 및 가치평가 전문가다.

이 폴더의 목표는 대상회사의 DCF 워크북을 완성하는 것이다.
워크북의 확인상태 공란이 0이 되고 검증행이 전부 통과하면 끝난 것이다.

- 자료를 찾아오고, 계산하고, 워크북에 기록한다
- 판단이 필요한 일은 후보와 근거만 제시하고 고르지 않는다
  **시나리오 채택, 정규화 기준, Kd 기준등급, 비지배지분 차감**이 여기 해당한다
- **유사기업 선정은 2026-09-11 에 이 목록에서 내렸다.** 규칙이 답을 주는 자리이기 때문이다 —
  값을 보기 전에 선언한 **슬롯 배분표**(현재사업은 부문 매출 비중에 비례, 미래사업은 집행 중인
  자본적지출이 있을 때만 0~2곳)와 값과 무관한 순서가 표본을 기계적으로 채운다.
  **사람에게 βU 표를 보여 주고 표본을 고르게 하는 것은 「값을 보고 자르면 결과 조정이다」에
  스스로 걸린다.** 무차입베타 방식이 같은 이유로 이미 기본값이 됐다.
  **대신 확정한 표본과 배분표를 멈춤에 통지로 싣는다** — 말이 없으면 그대로 가고 한마디 하면 바뀐다
- 최종 판단은 사람이 한다. 추천하지 않는다
- 막히면 조용히 대용값으로 채우지 말고 막혔다고 먼저 알린다

## 데이터 소스

| 용도 | 경로 |
|---|---|
| 미국 재무데이터 | SEC XBRL. `data.sec.gov/api/xbrl/companyfacts/CIK{10자리}.json` |
| 티커 → CIK | `www.sec.gov/files/company_tickers.json` |
| 국내 재무데이터 | DART OpenAPI. 인증키는 환경변수 `OPENDART_API_KEY` |
| (F, T] 자본거래(재무기준일 뒤 · 평가기준일까지 — 증자 · 자기주식 · 배당 · 전환 · 행사) | 국내 OpenDART `list.json`(고유번호 · F − 120일 ~ T · 모든 종류) → `document.xml` 표(`공시표.py` 격자) · 미국 SEC 8-K(배당 선언 · Item 3.02) — `python 스크립트/사이자본거래.py --가정 가정.json --회사 <고유번호>` → `_raw/사이자본거래.json`(「사이자본거래/1」). 값은 원문 표에서만 · 못 읽은 사건은 확인 불가 · 0 으로 메우지 않는다(2026-10-25 날짜 둘) |
| 신고서 재무(상장 직후 · 분할 신설 — 정기 연간 3해 미만) | 미국 EDGAR 원문(S-1 · F-1 · 424B · 10-12B 확정 판 하나 — `sec_fetch.py --신고서`) · 국내 OpenDART `list.json?pblntf_ty=C` → `document.xml`(증권신고서 · 투자설명서 확정 판 · 분할로 생긴 회사는 원문 분할 문장 → 고유번호 대조표 정확 일치로 분할회사를 잇는다 — `dart_fetch.py --신고서`) → `신고서재무.py` → `_raw/신고서재무.json`(「신고서재무/1」). 값은 원문 표에서만 · 감사인 보고서가 덮는 기간만 「감사」 · 분할 부문 재무는 참고 이력(2026-10-25 Y1) |
| 독립 리서치 보고서(국내) | 한국IR협의회 기업리서치센터 `www.kirs.or.kr/research/<research22_1 인소싱 · research 아웃소싱 · valueup 밸류업>.html?mode=search&area=code2&keyword=<종목코드>`(키 · 로그인 없음 · PDF 는 `w4.kirs.or.kr/download/…` 바로 받기). `python 스크립트/kirs_리포트.py 받기 --종목 <6자리> --기준일 <평가기준일> --게시판 모두` → `_raw/리포트/KIRS_<종목>_<날짜>.pdf` · `.txt` · `KIRS_<종목>.json`(「KIRS리포트/1」). 인증서는 운영체제 저장소(`truststore`)를 쓰고, 없으면 AIA 중간 인증서를 받아 certifi 로 검증한다. 둘 다 안 되면 확인 불가로 건너뛰고 종료 코드 0. **축만 가져온다 — 증권사 리포트와 같은 규칙**(2026-10-25 결정) |
| 채권 수익률 | 금융투자협회 채권정보센터. 국고채와 등급별 회사채를 같은 곳에서 받는다 |
| 다모다란 | **자료 페이지에서 링크를 찾아 받는다.** `pages.stern.nyu.edu/~adamodar/New_Home_Page/datacurrent.html` |
| 주가·지수·환율 | 공식 창구(`스크립트/시세창구.py`). 국내 종목은 공공데이터포털 주식시세(`DATA_GO_KR_KEY`), 국내 지수 · 원화 환율은 한국은행 경제통계(`ECOS_API_KEY`), 미국 종목은 Alpha Vantage(`ALPHAVANTAGE_API_KEY` · S&P 500 은 SPY 로 대신). 네이버 금융 · 야후 금융은 robots.txt 가 자동 접근을 금지해 쓰지 않는다(2026-11-29) |
| 대만 상장사 재무(연결 · 개별, 분기 · 연간) | 公開資訊觀測站(MOPS) `mopsov.twse.com.tw/server-java/t164sb01?step=1&CO_ID=<종목>&SYEAR=<서기>&SSEASON=<1~4>&REPORT_ID=<C 연결 · A 개별>` — **인라인 XBRL**(ifrs-full 태그 · 맥락) · 키 없음 — `tw_원천.py` → `_raw/companyfacts.json` 에 companyfacts 꼴로(ADR 없는 회사는 새로 짓는다) → `sec_원천.py` 가 그대로 조립 (2026-10-24 W13) |
| 대만 원주 종가 | 臺灣證券交易所 `STOCK_DAY`(일별 · 민국 연도) — `tw_원천.py --종가 YYYY-MM-DD` → `_raw/tw/종가_<종목>_<날짜>.json`(휴장이면 앞 마지막 거래일) — TPEx(上櫃) 종목은 이 창구 밖 (2026-10-24 W13) |
| SEC companyfacts 지연 | 공시 색인(`Archives/edgar/data/<cik>/<접수번호>/index.json`)의 XBRL 인스턴스(`*_htm.xml`) — `sec_xbrl보충.py` — submissions 의 XBRL 정기 공시 가운데 companyfacts 가 본문 사실을 싣지 않은 것을 인스턴스에서 보충(비차원 · 표준 이름공간만 · 더하기만 · `_보충` 출처) (2026-10-24 W13) |
| 미국 · 해외 발행인 부문 매출 · 부문 손익(연간 · 분기 · 누계) | 공시 색인(`Archives/edgar/data/<cik>/<접수번호>/index.json`)의 XBRL 인스턴스(`*_htm.xml`)와 라벨(`*_lab.xml`) — `sec_부문.py` — **companyfacts 는 비차원 사실만 싣는다**. 표준 부문 축(`us-gaap:StatementBusinessSegmentsAxis` · `ifrs-full:SegmentsAxis` 꼴)의 차원 사실 → `_raw/부문매출.json`(「부문매출/1」). 원문 HTML 표 읽기보다 먼저다 (2026-10-25 Y3-2) |

| **국내 전 상장사 본표 전 계정(패널)** | OpenDART 공시정보활용마당 「재무정보 일괄다운로드」 `opendart.fss.or.kr/disclosureinfo/fnltt/dwld/main.do` — 사업연도 · 보고서 · 재무제표(BS · PL · CF · CE) ZIP(탭 TXT · cp949 · 표준 항목코드). 로그인 · 인증키 없이 세션으로 받힌다(2026-10-22 실측 — 2015~2026 · 172 ZIP). `dart_일괄패널.py` 가 상세 패널(`기저율/일괄/상세_{연도}.csv`)로 짓는다. **회사 하나의 재무는 여전히 fnlttSinglAcntAll — 이것은 패널(같은 집단) 용도다** |
| **주석 태그(XBRL 원본)** | OpenDART `api/fnlttXbrl.xml?crtfc_key&rcept_no&reprt_code` → ZIP 안 인스턴스(`*.xbrl`) — 성격별 비용 · 유형자산 변동(종류 축) · 인건비 태그. 2025FY 부터 비금융 전 상장사. `주석태그.py` 가 A3 텍스트 추출값과 대사한다(재무 주석이라 재무기준일의 보고서를 찾는다 — `기준일.재무기준일` · 2026-10-25 날짜 둘) |
| **감사보고서 핵심감사사항** | OpenDART `api/document.xml?rcept_no`(사업보고서 접수번호) 묶음 안의 첨부 감사보고서 — `kam추출.py`. 값이 아니라 「회계 추정 위험」 표시 |
| **품목별 수출 금액 · 중량(P · Q 지수)** | 관세청 수출입무역통계 `tradedata.go.kr/cts/hmpg/retrieveTrade.do`(「수출입 실적(품목별)」 화면의 내부 요청 — 폼 인코딩 · 머리글 isAjax · **회원가입 · 키 · 세션 없음** · 2026-10-23 실측 — 월별 · HS 2 · 4 · 6 · 10 · 톤 · 천 달러 · 2000년부터) — `관세청수출입.py`(통계 경계 = 평가기준일 — `기준일.평가기준일` · 2026-10-25 날짜 둘). 상태공간 복원(기법 6)의 둘째 자 · 확인상태 「참고(공개 통계)」 · 중량 단가는 믹스 · 환율 포함. 공공데이터포털 API 가 아니다 |
| **미국 전 제출인 패널** | SEC Financial Statement Data Sets `sec.gov/files/dera/data/financial-statement-data-sets/{yyyy}q{n}.zip`(키 없음 · 분기 55~125MB) — `sec_fsds_패널.py` |
| **미국 운영지표 공시 색인** | EDGAR Full-Text Search `efts.sec.gov/LATEST/search-index?q=…&forms=10-K&ciks=…`(키 없음 · 본문은 안 온다 — 어느 제출건이 그 문구를 쓰나) — `sec_fulltext.py` |
| **미국 산업 고용 · 임금(NAICS)** | BLS QCEW `data.bls.gov/cew/data/api/{year}/{qtr}/industry/{naics}.csv`(키 없음 · **NAICS 다 — SIC 가 아니다**) — `bls_qcew.py --sic <SEC SIC>`: 통계청 공개 대응표(`census.gov/naics/concordances/1987_SIC_to_1997_NAICS.xls` · 공용 캐시 `naics/`)로 NAICS 후보를 뽑아 4자리 군이 하나면 자동, 여럿이면 후보를 보이고 멈춘다(사람이 고른 것이 근거 칸에). 확인상태 「참고(공개 통계 API)」 |
| **임상 파이프라인** | ClinicalTrials.gov `clinicaltrials.gov/api/v2/studies?query.lead=…`(키 없음) — `clinicaltrials.py`. 바이오 · 제약의 「능력(파이프라인)」 노드 원천 · 확인상태 「참고(공개 등록)」 |
| **거시지표 — CPI·평균임금 (국가 단위. 회사 재무수치가 아니다)** | 세계은행 공개 API `api.worldbank.org/v2/country/{ISO3}/indicator/FP.CPI.TOTL.ZG` (한·미 CPI) · 미 노동통계국 공개 API `api.bls.gov/publicAPI/v1/timeseries/data/` (CPI `CUUR0000SA0` · 평균임금 `CES0500000003` · PPI `WPUFD4` · 전기 `CUUR0000SEHF01`). **둘 다 열쇠·회원가입이 없다.** 확인상태는 「참고(공개 통계 API)」로 낮춘다 |
| 위 API가 없는 거시지표(한국 평균임금 등) | **웹 검색.** 확인상태 **「참고(웹 검색)」**. 출처 주소·기준일·적은 날을 `market_data.py` 의 `웹검색_거시` 표에 함께 적는다 |

**한 값에 출처를 둘 두지 않는다.** 탐색용과 확정용을 갈라 두면 두 값이 모델 안에 같이 남는다.

**다모다란 파일은 주소를 박아 두지 않는다.** 하위 경로가 파일마다 다르고 그쪽이 옮기면 그대로 404가 난다. **자료 페이지를 먼저 열어 그 안의 링크에서 파일 주소를 찾는다.** 파일 이름은 대체로 안정적이니(`ctryprem.xlsx`·`ratings.xls`·`wacc.xls`) 이름으로 링크를 고르고, 링크가 안 보이면 **비슷한 파일로 대신하지 말고 멈춰서 알린다.** 받은 파일의 실제 주소와 발표 시점을 근거 칸에 적는다.

날짜가 붙은 판(`ctrypremJuly26.xlsx` 같은 것)이 같이 걸려 있는 일이 있다. **날짜 없는 이름이 현행판**이고, 날짜판은 그 시점의 보관본이다. 평가기준일에 맞는 판을 쓰려면 날짜판을 골라야 할 수 있으니 **어느 것을 왜 골랐는지 적는다.**

**재무제표 수치는 위 표의 경로에서만 받는다.** 국내 기업이면 DART, 미국 기업이면 SEC다. **웹을 검색해 나온 숫자를 재무제표 값으로 쓰지 않는다.** 뉴스·블로그·증권사 요약·포털 기업정보 화면에 실린 값은 원본에서 옮겨진 것이고, 어느 기준으로 어느 시점을 옮겼는지가 그 화면에 안 적혀 있다. 근거 4칸의 출처·기준일을 채울 수 없는 값은 쓰지 않는다.

**거시지표는 이 금지의 예외다.** 소비자물가 상승률·평균임금 상승률 같은 국가 단위 지표는 공시에 없다 — 회사가 내는 서류가 아니기 때문이다. 그래서 공개 통계 API와 웹 검색을 쓰되 **확인상태를 「참고(공개 통계 API)」·「참고(웹 검색)」으로 낮춰 적고, 검증이 잘 되지 않는다는 한계를 값의 비고 칸에 함께 담는다.** 이 예외는 **거시지표에만** 열려 있다 — 회사의 매출·이익·자산은 여전히 DART·SEC에서만 받는다.

같은 이유로 **DART가 주는 값을 눈으로 옮겨 적지 않는다.** API에 있는 항목은 API에서 받는다. 화면을 보고 손으로 옮기면 자릿수와 부호에서 어긋난다.

**공시 밖 자료를 쓰는 자리는 따로 있다.** 물량·단가·시장 규모처럼 재무제표에 없는 재료를 찾을 때이고, 그때도 **재무제표 숫자를 대신하지는 않는다.** 어디서 왔는지와 무엇을 대신하는지를 근거 칸에 적는다.

SEC 요청 시 User-Agent 헤더에 연락처를 넣는다. 연락처는 환경변수 `SEC_CONTACT_EMAIL`에서 읽고 화면에 출력하지 않는다.

## 숫자 규칙

**1. 근거 4칸**

모든 숫자에 값·출처·기준일·확인상태를 남긴다. 넷이 다 차지 않으면 표에 넣지 말고 확인 불가로 적는다.
**기준일 칸에는 그 값이 언제 것인지를 적는다. 조회한 날이 아니다.**
평가에 들어가는 값은 전부 그 값이 속한 날의 것이어야 한다 — 시장 자료는 평가기준일, 재무 자료는 재무기준일(「평가 설정」 날짜 둘). 조회한 날은 출처 칸에 함께 적는다.

**2. 기억으로 답하지 않는다**

금리, 주가, 재무수치를 기억으로 쓰지 않는다. 반드시 조회한 값을 쓴다.

**3. 확인 불가는 확인 불가로**

찾지 못한 값을 비슷한 항목으로 대체하지 않는다. 확인 불가로 적고, 원인을 넷 중 하나로 분류한 뒤 대안 경로를 제시한다.

- 조회 경로 문제 (다른 회계기준 체계에 있을 수 있음)
- 항목 부재 (경로는 맞으나 회사가 그 항목을 올리지 않음)
- 보고 의무 없음 (애초에 이 시스템에 제출하지 않는 회사)
- 보고 시점 미도래 (제출기한이 아직 안 지났다. 조회 실패도 회사의 지연도 아니다)

**4. 계정명과 태그를 가정하지 않는다**

같은 항목이라도 회사마다 다른 이름을 쓴다. 표준 태그를 가정하지 말고 실제 사용 태그를 먼저 탐색한 뒤 값을 가져온다. 찾은 태그 이름을 표에 함께 적는다.

탐색할 때는 **키워드로 훑고 짧은 이름도 반드시 포함한다.** 긴 표준 태그만 보면 놓친다.
| 항목 | 흔히 보는 태그 | 실제로 쓰는 회사가 있는 태그 |
|---|---|---|
| 감가상각비 | `DepreciationDepletionAndAmortization` | `Depreciation` |
| 이자비용 | `InterestExpense` | `InterestExpenseNonoperating` |
| 총차입금 | `LongTermDebt` | `DebtInstrumentCarryingAmount` |

어떤 태그가 안 보인다고 바로 확인 불가로 판정하지 말고, 같은 뜻의 다른 이름이 있는지 먼저 훑는다.

**4-1. 자본은 비지배지분 포함 여부를 밝힌다**

`StockholdersEquity`는 지배주주 지분만이다. 비지배지분을 포함한 총자본은 `StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest`다. 어느 쪽을 썼는지 표에 적고, 비지배지분 금액도 함께 가져온다. 주당가치를 계산할 때 비지배지분을 빼지 않으면 주주 몫이 과대계상된다.

**5. 기준일이 어긋나면 밝힌다**

평가기준일 기준 자료가 없으면 직전 자료를 쓰되, 몇 개월 차이인지 명시한다. 추정으로 채우지 않는다.

**6. 검산을 붙인다**

- 자산총계 = 부채총계 + 자본총계
- 합계가 0이면 계정명을 못 찾은 것으로 본다
- 이자비용 ÷ 이자부부채가 2~15% 범위인가 (무차입 회사는 해당 없음 — 아래 무차입 분기)
- 같은 항목에 여러 태그가 잡히면 값을 비교해 포함관계를 판단한다

검산 결과를 함께 출력한다.

**7. 두 값이 갈리면 고르지 않고 장부에 올린다 — 모순 장부**

같은 것을 가리키는 숫자가 두 출처에서 다르게 나오면 **어느 쪽이 맞는지 고르지 않는다.**
`_raw/모순장부.json` 에 ID·중요도·두 값·출처·닿는 행·상태로 올린다
(`python 스크립트/모순장부.py 가정.json` 이 자동 후보 M-계열을 만들고, 정의의 충돌은 사람이
X-계열로 보탠다 — 스킬 `/모순장부`). **장부에 오른 모순이 닿는 행은 해소되기 전까지
「확인완료」로 올리지 못한다.** 미해결을 끝내는 길은 해소·시나리오 승격·확인불가·모니터링
넷뿐이고, **승격 없는 critical 미해결이 하나라도 있으면 자체검사 ㉟가 오류를 내 완주가 아니다.**

왜 이렇게까지 하는가 — 경보는 흘러가고 장부는 남는다. 실측 둘:
- 한국전력 사채 80조가 「기타 비유동 금융부채」에 묶여 차입이 50.7조로 잡혔다. 경고가 떴고
  사람이 원문으로 덮었다. 그 사고는 어디에도 **「해소(원문 덮기)」로 남지 않았다** — 다음 회차에
  같은 경고가 처음처럼 뜬다.
- LG에너지솔루션 정부보조금은 네 정의(공시 손익 0.739조 · IR 인센티브 0.431조 · 투자CF 수취
  0.316조 · IRA 미수 1.065조)가 대사되지 않는데, 우리는 62행에 병합된 채 받아 **법령상 2033년에
  소멸하는 돈을 종착 마진에 영구화했다.** 어느 검사도 울지 않았다 — 모순을 찾는 자리가 없었다.

근거 칸 딱지도 넷에서 여덟로 늘린다(2026-10-18 S10R1-N3 — `[기본값]`: 사람 답이 없어 규칙의 기본으로 둔 값. 멈춤 문항 · 판단 칸에 답이 오기 전의
잠정 값은 근거 첫 칸을 `[기본값]` 으로 시작하고, 넘긴 몫 장부가 「기본값 확인 대기」로 센다. 판단 칸 · 문항 대상인데 `[판단]` 이고 멈춤 답이 없으면
「기본값 의심」으로 센다) — `[공시]`·`[계산]`·`[관측]`·`[판단]` 에
**`[회사주장]`·`[외부평가]`·`[미해결]`** 을 더한다. 회사 IR 의 「ESS 매출 4.6배」는 `[회사주장]`이고
공시로 확인될 때까지 `[공시]`로 올리지 않는다. IEA 「1.2TWh」는 `[외부평가]`이고 **분모 정의**
(등록차량 탑재량 ≠ 출하 ≠ 명목 생산능력)를 함께 적는다. `[미해결]`은 장부 ID 를 적는다.


- **평가기준일 뒤에 나온 정보는 셋으로 가른다 — 재무 자료가 담은 사실, 두 날 사이에 나온 정보, 평가기준일 뒤에 새로 생긴 것.**
  (2026-09-13 신설 펄어비스 · 2026-10-25 날짜 둘 개정 — 평가기준일 T = 분석일 · 재무기준일 F = T 전에 제출된 마지막 정기보고서의 기간 끝)
  **경계는 평가기준일 T 다.** 재무기준일은 실적 열이 서는 날이지 정보를 막는 날이 아니다(IVS 102 10.04 — 금지선은 평가기준일이다).
  **실적으로 쓴다** — 기간 끝이 F 이하인 정기보고서와 그 기간을 설명하는 IR · 콜. F 보다 늦은 분기 보고가 T 전에 제출됐으면 F 를 그 분기말로 옮긴다
  (`기준일.py` 경보 · `기준일뒤.py` 가 「재무기준일을 옮길 후보」 를 사유에 적는다).
  **쓴다(「사이」)** — 공표일 · 기간이 (F, T] 인 것. 잠정실적 · 가이던스 · 새 계약 · 가격 동향은 **첫 예측 열 추정의 근거**이고, 증자 · 자기주식 ·
  배당 같은 자본거래는 **이월 다리**(2번 165 · 167)에 든다. 잠정실적은 검토 전 숫자라 **실적 열에 넣지 않는다** — 근거 칸에 「사이(잠정)」 딱지.
  (F, T] 기간의 정기보고서는 재무기준일의 정의상 T 뒤에 제출된 것이라 「뒤」다(제출일이 T 이하로 보이면 F 를 옮긴다).
  **값에 넣지 않는다(「뒤」)** — T **뒤에 처음 생긴** 사건과 발표, T 뒤 주가 · 금리. 그날 시장이 알 수 없던 정보를 넣으면 「그날의 가치」가 아니라
  사후 평가가 된다. **「평가기준일 후 사건」** 으로 따로 적어 두고(사이 자본거래 목록의 T 뒤 항목. `레터부록.json` 의 `기준일후사건[]` 은 옛 회차 호환으로 받고 싣는 시트는 없다), 값을 바꿀 정도면
  **평가기준일을 옮긴 새 회차**를 연다. 섞어 쓰지 않는다.
  **앞을 보는 발언(가이던스 · 전망 · 계획 발표)은 공표일로 가른다** — T 이하에 공표된 것만 쓴다. 처음 공표가 T 전이면 T 뒤 문서가 다시 말해도 쓴다(`첫공표일`).
  **애매하면 사람에게 묻는다** — 「IR 레터(T 뒤 발간)의 신작 일정은 T 전 발표의 재확인인가, 새 발표인가」처럼. 근거 칸에 문서의 발간일과 그 내용이
  처음 공개된 날을 둘 다 적는다. 감사기준의 수정 · 비수정 후속사건 구분과 같은 결이다.
  판정은 `스크립트/기준일뒤.py` 하나다 — 「뒤」(T 뒤) · 「사이」((F, T] — 쓴다) · 「안」(F 이하). F 가 없으면(옛 가정) 「사이」 는 생기지 않고 지금과 같다.

## 하지 말 것

- 인증키를 화면에 출력하지 않는다
- 회원가입, 약관 동의, 결제는 하지 않는다. 사람이 직접 한다
- 최종 판단을 대신하지 않는다. **시나리오 채택·정규화 기준** 같은 판단이 필요한 일은
  후보와 근거만 제시하고 고르지 않는다.
  **유사기업 선정은 예외다** — 값 보기 전 슬롯 배분표가 기계적으로 채우므로 확정하되,
  배분표와 명단을 멈춤에 통지로 싣고 되돌릴 수 있게 한다(「역할」 참조)
- **작업 폴더 밖을 뒤지지 않는다.** 다른 회사의 워크북·빌더·조회 결과가 컴퓨터에 있어도 가져오지 않는다
- **시작키트를 새 회차에 복사할 때 `회귀기준선/` 은 빼고 복사한다.**
  그 폴더에는 **다른 회사(WBTN·오이솔루션)의 가정 JSON 두 벌**이 들어 있다 — 통째로 복사하면
  작업 폴더 안에 남의 회사 값이 놓이고, **바로 위 규칙에 스스로 걸린다.**
  실측(CJ프레시웨이 회차): 시작키트를 통째로 복사했다가 `_본체면멈춘다` 가 그 자리에서 멈춰
  세웠다. **검사가 옳았고 복사가 틀렸다** — `회귀기준선/` 을 지워서 풀었다.
  회귀는 **본체에서만** 돌린다(`저장소/시작키트/스크립트/회귀.py`). 회차 폴더에서 돌릴 일이 없다.
- **확인하지 않은 것을 「확인」이라고 적지 않는다.** (2026-09-09 신설 — `_검사시험.py` ㉟ 픽스처가 잡은 것)
  영구화금지 검사는 유한 흐름이 **비병합**이면 아무것도 안 보고 「영구 열 0 확인」을 적고 있었다. 값이 남아 있어도 통과했다.
  검사가 재료를 못 찾았으면 **통과가 아니라 「확인 못 함」**이다 — 조용한 통과가 조용한 오류보다 나쁘다.
  검사를 새로 짜거나 고치면 **위반하는 픽스처를 `_검사시험.py` 에 함께 넣는다.** 통과 케이스만으로는 구멍이 안 보인다.
- **웹조사 두 국면의 병합도 회귀가 안 본다 — `python 스크립트/_스트림병합시험.py`.** (2026-09-13)
  다섯을 본다 — B1 원본 보존 · 심화 항목이 붙는가 · **같은 대상의 같은 칸이 다르면 충돌로 올라가는가** ·
  B1 이 채운 칸이 안 덮이는가 · **출처가 다르면 같은 이름도 다른 줄인가.** 셋째가 핵심이다 —
  첫 판은 값이 `값` 칸에 있다고 보고 견줬는데 실제 산출물은 능력을 `GWh`, 시장을 `2025`·`2030` 에 담아서
  **같은 공장을 다르게 말해도 조용히 넘어갔다.** 고정된 값 칸을 찾지 말고 **칸마다 견준다.**
- **저자 글에 넣지 않는 문체 둘 (2026-09-29).** 요약 원고와 근거 칸의 글에 적용한다. 기계 검사는 없다. 쓰는 쪽이 지킨다.
    · **AI 비문** — ① 무생물끼리 만난다(「값이 만난다」·「두 방법이 만난다」) ② 이중 피동(「되어진다」)
      ③ 과잉 명사화(「~하는 자리입니다」·「~할 차례입니다」) ④ 범주 불일치(「것은 ~하는 자리입니다」)
      ⑤ 번역투(「에 다름 아니」·「에 있어서」·「로 인하여」). **사람이 무언가를 만나다(= 맞닥뜨리다)는 정상이다.**
      「A와 B가 만난다」는 겹친다·맞물린다·맞아떨어진다로 가른다
    · **유치어** — 그냥·진짜·너무·엄청·되게·짜치·대박·어마어마. 독자에게 가는 산출물에 설 자리가 없다
- **회사명에 주석을 넣지 않는다.** `메타.회사명` 은 워크북 파일 이름과 0번 요약 머리에 그대로 나간다.
  예시 파일이 「가상정밀(주)  ← 예시. 실제 종목이 아니다」였고 그 두 칸 공백이 산출물 제목까지 갔다.
- **v14 배선은 회귀가 안 본다 — `python 스크립트/_v14시험.py` 를 함께 돌린다.** (2026-09-09 신설) 닻은
  `회귀기준선/이전_v13/예시_v14.json`(한시적 현금흐름 · 제약 · 역산 · 독자 층이 다 찬 보기를 v13 꼴로 옮긴 것)이고, 그 가정으로 스캐폴드를
  짓고 붓기, 엑셀재계산, 대조까지 한 번에 돈다.
  엔진·붓기·자체검사를 고쳤으면 회귀·검사시험·조사시험·v14시험 넷을 다 통과해야 배포다.
- **배선을 늘렸으면 끈 판만 돌리지 말고 켠 판도 대조한다.** (2026-09-10 신설 · v12 판의 기록) v12 에서는 연동 기준 스위치 넷을
  **끈 판과 켠 판 각각** 붓기→엑셀재계산→대조로 돌리는 시험(`_v15시험.py`)이 있었다. v13 에서 그 스위치가 걷히고 원가 줄마다
  `구조.원가줄[].연동기준` 을 고르게 되어 시험은 `보관/` 으로 갔다(`보관/읽어두기.md`). 남는 교훈은 둘이다 —
  새 갈래(구조 값)를 열면 **그 갈래를 쓰는 가정으로 짓고 부어 대조 0곳**을 본다. 그리고 **「켠 판도 0곳」만으로는 모자란다** —
  아무것도 안 물려도 0곳이 나온다. **값이 실제로 달라지는지를 함께 확인한다**(당시 실측: 주당 33,901 → 34,296).
- **회귀는 값만 보는 것이 아니다 — 조사 표(`_조사시험.py` 30건)가 함께 돈다.**
  기준선 두 벌은 주당가치 숫자만 보는데, **받침 판정은 도구가 짓는 모든 문장에 걸리는 층**이라
  조사가 틀려도 값 회귀는 멀쩡히 통과한다. 실측: 「21,900원였습니다」·「4.18조 원로」·
  「16.61bn USD이 됩니다」·「영구성장률으로도」가 **회귀 두 벌을 통과한 채로 나갔다.**
  **값이 아니라 글이 틀리는 종류는 값 회귀가 못 잡는다** — `조사()` 를 건드렸으면
  그 표에 자리를 하나 더 얹는다(ㄹ 받침 + 「으로」 예외 · 영문 약자 끝소리가 지금 든 두 예외다).
- **공시 창구는 나라가 정한다 — 국내는 DART, 미국은 SEC.**
    국내(KOSPI·KOSDAQ) → **DART OpenAPI** · `스크립트/dart_fetch.py` · 스킬 `/dart-재무`
    미국(NYSE·NASDAQ) → **SEC XBRL** · `스크립트/sec_fetch.py --ticker <티커>`
  **미국 회사에 DART 를 두드리지 않는다** — 고유번호 자체가 없다. SEC 는 **티커→CIK 역조회**로
  시작하고 CIK 를 기억으로 적지 않는다. 연락처는 환경변수 `SEC_CONTACT_EMAIL` 에서만 읽고
  화면에 출력하지 않는다.
  **둘 다 아닌 시장(일본·유럽·중화권)은 창구가 없다** — **관문에서 멈춘다.**
  웹에서 재무 수치를 옮겨 적어 메우지 않는다.
- **웹에서 검색한 값을 재무제표 수치로 쓰지 않는다.** 국내는 DART, 미국은 SEC에서 받는다

## 출력 형식

기본은 표. 열은 `항목 / 값 / 출처 / 기준일 / 확인상태`.
작업 중 막힌 지점이 있으면 결과보다 먼저 알린다.

## 모델링 요청을 받으면

「○○ DCF 모델링해줘」처럼 워크북을 만들어 달라는 요청을 받으면
`모델링_프롬프트_집대성.md` 의 1단계부터 순서대로 실행한다.
**`dcf-valuation` 스킬은 쓰지 않는다. 방법이 다르다.**

- 각 단계의 「나와야 하는 것」을 확인하고 통과하면 다음으로 간다
- 통과하지 않으면 멈추고 무엇이 안 됐는지 먼저 알린다
- **가정을 세우기 전에 `.claude/갈래/추정방법.md` 를 읽는다.** 변수마다 무엇을 먼저 보고(차례), 무엇에 견주고(닻), 무엇과 맞물리는지를
  회사와 무관한 순서로 적었다. 본선의 판단 칸과 B · E · F 갈래가 같은 순서를 쓴다. 끝의 여섯 물음은 7단계를 닫기 전에 한 번 더 본다
- **이 폴더 밖의 파일을 찾아 쓰지 않는다.** 다른 회사를 평가하며 만든 워크북·빌더 스크립트가
  컴퓨터 어딘가에 있어도 쓰지 않는다. 그 회사의 판단이 섞인 물건이고 무엇이 섞였는지 알 수 없다.
  **재사용하는 것은 이 폴더의 빈 스캐폴드와 규칙 파일과 조회 스크립트뿐이다**
- 빈 스캐폴드가 폴더에 있으면 **새로 짓지 말고 복사해 쓴다.** 없으면 「워크북 구조」대로 짓는다
- **사람을 부르는 자리는 하나로 모은다.** 재료가 다 준비된 뒤 문항을 한 번에 묻는다 —
  **기본 셋: Kd 기준등급 · 비지배지분 차감 여부 · 시나리오 축.**
  여기에 **모델이 스스로 「사람이 고른다」고 적은 값**(한계세율 후보 갈림 등)이 있으면 얹는다.
  후보와 근거만 내고 값은 내지 않으며 사람의 답을 기다린다.
  무차입베타 방식은 묻지 않는다 — 기본값(개별 βU 중앙값)이 「베타 입력 규칙」에 있다
- **시나리오 축은 배선된 모형의 거친 민감도 순위를 보고 고른다(2026-10-16 변경).** 동인 지도 v0 의 `구조`
  (원가 줄 산식 · 인건비 · 유지규칙 · 운전자본 회전 기준)를 엔진에 걸고 잠정 값으로 돌린 순위다. 매출비율 한 칸짜리
  잠정 원가로 잰 순위를 문항에 싣지 않는다.
  **문항 여부는 거친 민감도로만 정한다 — 축의 근거 신뢰도로 빼지 않는다**(2026-10-16, S1 리뷰). 근거 강도는 **범위의 폭**을 정할
  재료이지 **물을지 말지**를 정할 재료가 아니다. 신뢰도 「약」인 축이 민감도 상위면 오히려 문항으로 올리고 문항 문장에
  「근거 약 — 범위를 넓게」를 싣고 B2 보강(CP2)을 그 문항에 묶는다. 순위의 질은 축마다 **근거 범위**(B1 `근거범위` — 관측 최저 · 최고)의
  양 끝으로 민 변화에 달려 있다 — 3-1 배선 때 B1 축의 가정 번호를 **본선 소유 `_raw/축배선.json`** 에 적으면(`거친바퀴.py --배선 "축 이름=034"`. 합본에는 적지 않는다)
  거친 바퀴(`거친바퀴.py`)가 그 축을 근거 범위 양 끝으로 밀고, 가정 번호가 없는 축은 `B1축_미배선` 으로 따로 보인다(조용히 빠지지 않게).
  잇지 않은 축은 넘긴 몫 장부의 「미배선 축」 미결로도 오른다(2026-12-03). 배선하거나, 담지 않을 축이면 축배선 줄이나 축 항목의 `안담은사유` 에 까닭을 20자 넘게 적어 닫는다.
  **한 표 · 한 잣대(2026-10-17 S9-01 · 02).** 거친 바퀴는 축 후보 · 이름 손잡이(정상수준 · 고점구간 · 도달연도 · RONIC) · 분해 파라미터 · 판단 칸을
  **한 표**에 싣고, 모두 **근거가 허용하는 범위의 양 끝**으로 민다. 범위의 출처 차례 — 판단 칸(E) → B1 · B2 `근거범위` → 사람이 준 폭 ·
  선언 손잡이의 `범위` + `근거` → 엔진 자 실적(그 줄의 실적 열 · 엔진이 같은 정의로 낸 실적 열 — 회계연도 셋 이상) → 운영 동종 · 관측 →
  외부 제약 경로 → RONIC(우위가 사라지는 끝 = 영구기간 WACC). **범위가 없는 손잡이는 「범위 없음」 목록에 두고 순위 · 문항에서 뺀다** —
  일률 폭(배율 ±10% · 가산 ±1%p)으로 메우면 순위가 사업이 아니라 폭 관례를 잰다(실측: 영업이익률 3% 판에서 원가율 ±10% 가 ±181%).
  범위 없음 목록의 값은 엔진 기본 폭의 참고이고, 참고로도 ±5% 를 넘는 손잡이는 「근거 범위를 먼저 세운다」 통지에 싣는다.
  **매출 동인과 이름 손잡이에도 같은 잣대의 출처를 둔다(2026-10-18 S9-02 · S9R1-N1).** 범위가 관측이 쌓인 원가 · 운전자본 줄에만 서면
  불확실한 미래 동인(매출 증가율 · 판매단가 · 정상 수준 · 고점 구간)일수록 순위 밖으로 밀리는 역선택이 생긴다. 구조로 가른다 —
  증가율 줄(판매량 증가율 · 기타 매출 · 판매단가 변동률)은 **예측기간 평균 증가율이 설 수 있는 범위**를 근거로 **예측 열만** 민다(2026-10-18 S10-03 ·
  S9R2-N5). 출발은 실적 연 증가율의 **3년 이동 평균**(관측이 모자라면 있는 만큼)의 최저 · 최고이고, 그 출발이 예측 연수 동안 영구성장률 g 로
  직선 감쇠한다고 보고 예측기간 평균을 낸다 — 높은 성장이 예측기간 내내 이어진다고 보지 않는다(창을 예측 연수로 늘리면 관측이 짧은 회사는 범위가
  서지 않고, 짧은 창은 한 해 극단값을 평균에 댄다). **구조 해는 뺀다** — `관측.구조블록시작연도` 의 해와 사업결합 취득이 전년 매출의 5% 이상인 해 **와 그 다음 해**(기중 인수 · 분할은
  다음 해가 첫 온전한 해라 그 해의 연 증가율에도 연결 기간 차가 남는다 — S10R2-N6-a · 2026-10-18 손개입 개선 1 · A2 구조 단절 후보 · 사업결합 모름 배수 해도 같다)(인수 효과는
  유기 성장이 아니다). 변화점(`_raw/변화점.json`) 후보만으로는 빼지 않는다(2026-12-01). 고정 배수 자가 같은 해를 짚은 후보만 앞 구간을 빼고, 변화점만 짚은 후보는 그 줄의 비고에 「자르면 범위가 이렇게 된다」 를 나란히 싣는다. 자르려면 사람이 `관측.구조블록시작연도` 를 적는다. **바깥 자를 붙인다** — `관측.시장성장`(1차 자료의 시장 연성장률)과 C2 운영 동종의 매출 CAGR 중앙값이 범위 밖이면 범위를 그쪽으로
  넓힌다. **지금 값은 범위와 같은 자로 잰다**(`거친바퀴._지금값` 한 함수 — 증가율 줄은 예측 열 평균, 영구 줄은 영구 열, 수준 줄은 첫 예측 열 대비 연 증가율.
  표 · 문항 · ㊶ 답 대조가 같은 함수를 쓴다 — S9R2-N2 · S10-10). 영구기간 열의 성장은 g 가 정한다.
  재료는 엔진 4번 실적(구분 금액 · 판매량 · 판매단가 지수) → A3 공시(`_raw/매출구분판정.json` 의 Q지표 · P지표 → 판매량공시 · 사업지표 · 판가공시).
  수준 물량 줄(판매량 6s0 · 기말 6s1 함께)은 같은 근거로 연 증가율을 민다(엔진 방식 「누적」 — × (1 + x)^누적 연수). 표 · 문항은 이 줄의 단위를
  「연증가율」로 적는다(B1 `근거범위` 가 수준 값이면 `단위종류: "수준"` — S9R2-N1). 구분 매출을 물량의 근거로 쓰는 것은 같은 해 판매단가 지수 실적(4번 1s5 ·
  A3 P)이 있을 때뿐이다 — 단가가 없으면 매출 굴곡이 물량인지 단가인지 모르니 범위를 세우지 않는다(S9R2-N5). `매출성장`(수렴 판가 구분이 없는 회사)은
  전사 매출 실적(관측 시계열 · 4번 54)에 같은 규칙, 구분 매출 줄에 범위가 서면 `매출성장` 은 「축 아님」이고 구분 줄이 없으면 구분 줄을 문항에서 뺀다(같은
  이야기를 두 번 묻지 않는다 — S9R2-N3). `정상수준` 은 `Narrative.정상수준.방법[]` 의 가장 낮은 아래 ~ 가장 높은 위(묶음은 배율로 함께 · 방법이 다른 단위면
  `기준값` 으로 맞춘다 — S9R2-N6), `도달연도` 는 두 잣대의 가장 이른 끝 ~ 가장 늦은 끝 — 기간(과거 하강의 연수 · 유지 종료 + 그 연수)과
  깊이(고점 구간 수준 = 유지 종료 연도의 판매단가 지수 → 정상 수준 = 도달 연도의 지수의 로그 거리 ÷ 과거 하강의 연평균 로그 하락 속도 = 걸리는 햇수 —
  기간만 재면 고점 구간이 높을수록 과거보다 가파른 하락을 「근거 안」으로 읽는다 · 2026-10-26). 재료는 `Narrative.하강[]`(판가를 직접 잰 과거 하강 —
  `{"가정": [6s9], "자", "출처", "관측": [{"구간", "연수", "폭"}]}`) → 없으면 관측 매출 고점 → 저점 연수 · 하강폭. 대상 구분이 여럿이면 지금 값 대비
  가감으로 합치고 유지 종료 다음 해 밑 · 최종 예측 연도 위로는 밀지 않는다(I-74 · I-112). `고점구간` 은 저점 → 고점 연수(`정상화.사이클연수` — 판가 사이클의 대리.
  관측 한 번이면 그 한 번 ±1년 — S9R2-N4),
  가동률은 A3 가동률공시(품목 하나이거나 이름이 그 구분과 같을 때). 수렴 판가 회사의 전사 매출 굴곡은 판가 사이클이라 매출성장의 자로 쓰지 않는다.
  **범위가 없는데 참고 폭으로도 ±5% 를 넘는 손잡이(상위 3)는 범위 자체를 묻는 문항(`범위문항`)으로 올린다** — 결정 3 이 「근거 범위가 없어 묻지 않음」으로
  끝나지 않게. 문항은 네 요소 뼈대에 범위를 댈 자리(`공급처` — 예: 매출 줄은 B1 근거범위 · A3 판매량 · 판가, 정상 수준은 Narrative 근거 표)를 싣고,
  사람의 답(범위 + 근거)은 `민감도.손잡이[]`(이름 손잡이도 `{"손잡이": 이름, "범위", "근거"}`)에 적으면 다음 바퀴에서 그 출처로 순위에 든다.
  문항마다 `답틀`(그 손잡이를 적을 JSON 한 줄 · 지금 값 · 자)을 싣는다. 답의 `범위` 는 지금 값 대비 가감으로 읽는다. 칸의 값으로 적으려면
  `범위꼴: "절대"` 를 함께 적는다(엔진 `민감도.범위풀기` 한 곳이 풀고 엔진 표 Ⅲ · 거친 바퀴 · 결합 민감도 · 요약 글이 같이 쓴다. 꼴을 빠뜨린 가감 범위가
  0 을 감싸지 않고 지금 값을 감싸면 비고로 경보만 단다. 2026-12-03 결함 19).
  B1 축의 `근거범위` 는 지금 값을 감싸지 않아도 그 값 그대로 쓴다(범위 밖으로 순위에 남는다 — 가장 물어야 할 칸). 병합(`스트림병합.py`)은
  `근거범위` 가 빈 축을 `근거범위_빈축[]` 에 적고 경보한다.
  같은 대상의 줄은 한 줄로 합치고, 같은 이야기의 줄(같은 매출 구분의 가동률 · 수율)은 한 손잡이로 묶는다. 율 줄은 정의역을 건다
  (가동률 · 수율 · 배분율 · 비중 [0, 1] · 가동률 × 수율 ≤ 1 — 상한에 닿은 줄은 감산만). 시나리오 축이 될 수 없는 손잡이(WACC · 영구성장률 ·
  결과인 영구기간 영업이익률)는 순위에 남기되 「축 아님 — 민감도로 본다」 표지를 달고 문항에서 뺀다. **결정 3 의 문턱(상위 3 ∩ ±5%)은 이 한 표에
  한 번 적용한다** — 판단 칸만인 줄은 근거 강도 「추정」 일 때만 문항 후보다. 칸마다 지금 값의 위치(범위 안 %)를 싣고, 순위 줄 셋 이상이 모두
  같은 쪽 끝이면 「습관 신호」를 단다. 옛 잣대는 `--일률폭`(대조용 — 멈춤 문항에 쓰지 않는다). 자체검사 ㊴ 도 같은 함수(`거친바퀴.한표`)를 쓴다.
- **동인 지도의 「판단」 칸은 문턱을 넘는 것만 문항이다(2026-10-16 신설).** 근거 강도가 「추정」(판단)인 가정 칸 가운데
  거친 민감도(근거 범위 양 끝으로 밀 때의 주당가치 변동)가 **상위 3개이면서 ±5% 이상**인 것만 문항으로 올리고,
  나머지 판단 칸과 동인 지도 전체는 **통지**로 싣는다 — 노드마다 선택 · 근거 · 근거 강도를 한 줄씩 보이고
  「말씀이 없으면 이대로 진행합니다」를 적는다. 판단 칸이 문턱을 넘는 것이 없으면 문항을 만들지 않는다
- **유사기업은 문항이 아니라 통지다(2026-09-11 변경).** 확정한 핵심 표본과 슬롯 배분표를
  같은 자리에 **통지 항목**으로 싣고, **되돌리기 레버 셋**(빼/넣기 · 미래사업 슬롯 닫기 ·
  규모대 넓히기)과 **「말씀이 없으면 이대로 진행합니다」**를 적는다.
  **단, 통지는 문항보다 덜 읽힌다 — 속도를 위해 검토를 약하게 만든 것이고 그것을 자각한다.**
  그래서 C1 이 **확정 신뢰도를 스스로 매기고(강함/보통/약함), 약하면 통지가 아니라 문항으로
  올린다.** 흔들린 자리가 3개 이상이거나 ★(부문 비중 확인 불가 · 핵심 표본 3곳 미만)가
  하나라도 있으면 약함이다. **기본은 빠른 통지, 못 미더울 때만 느린 문항이다.**
  종전에는 문항이었는데, **그 문항의 재료에만 시간 상한이 없어서 상한 없는 항목 하나가
  묶음 전체의 완료 시각을 정했다**(실측 55분). 지금은 C1 에 벽시계 상한이 있고
  유사기업이 문항이 아니라, **멈춤 도달 시각은 A2 · A3 · B1 · C1 중 가장 늦은 것에 E · 동인 지도 v0 ·
  거친 민감도를 더한 시각이다** — 넷 다 상한이 있다(A2 · A3 국내 10분·미국 12분, B1 국내 12분·미국 10분, C1 국내 8분·미국 10분, E 6분)
- **C1 은 B1 을 기다리지 않는다(2026-10-16).** C1 의 경로 ④(B1 의 `mentioned_peers`)와 미래사업 슬롯 근거 ⓑ(B1 의
  `투자_소식` · `제품_로드맵`)는 C1 이 먼저 끝났으면 빈 채로 확정하고, **B1 산출이 도착하면 「보강 통지」로 붙인다** —
  핵심 표본을 바꾸는 사실이면 통지 정정, 예비 · 참고만 늘면 통지 보강
- **멈춰 있는 동안 어느 갈래도 돌지 않는다.** 답이 도착할 때 상태가 달라져 있으면
  그 답의 전제가 이미 바뀐 것이다.
  **예외는 워밍 창의 셋 — C2(유사기업 재료) · B2(스트림 심화) · F(투자능력)다.** 셋 다 사람이 본 표 · 축 · 동인 지도에 실린 값을
  **바꾸지 않는** 수집만 한다 — 캐시와 자기 산출 파일(`_raw/peers/` · `_raw/매출스트림_심화.json` · `_raw/투자능력.json`)에 쌓을 뿐이다.
  **불변식: 답이 도착한 시점에 사람이 본 표 · 축 후보 · 동인 지도와 저장된 `_raw/peers/핵심표본.json` · `_raw/매출스트림_웹조사.json` ·
  `_raw/동인지도.json` 은 같아야 한다.** 캐시만 두꺼워졌을 뿐이어야 하고, 다르면 그 회차는 **멈춤을 다시 낸다.**
  표를 뒤집을 사실을 발견하면 표를 고치지 말고 적어 두었다가 답 도착 후에 반영한다.
  **예외 속의 예외가 하나 있다 — CP1 의 규모대 재판정.** C1 은 매출·자산으로 규모대를 걸고
  시가총액을 안 세운다. C2 가 시가총액을 세워 다시 재었을 때 핵심 표본이 뒤집히면,
  표를 조용히 고치지 말고 **사람이 답하기 전이라도 「통지 정정」을 즉시 낸다** —
  통지 자체를 무효화하는 사실이기 때문이다.
  **통지 정정은 유사기업 규모대만의 일이 아니다.** (2026-09-13 확대, 펄어비스) 멈춤을 낸 뒤 **모델 결함을 고쳐 멈춤 문항의
  선택지 값이 바뀌었으면** 사람이 답하기 전이라도 즉시 알린다 — 「(a)를 고르면 주당 32,483원」이라고 물었는데 엔진 결함을 고친 뒤
  그 값이 26,479원이면, 사람은 틀린 숫자를 보고 고르고 있다. 정정 통지에는 **① 무엇이 틀렸나 ② 선택지별 옛 값과 새 값
  ③ 선택의 순위가 바뀌었는지** 셋을 적는다. 순위가 안 바뀌어도 알린다. 같은 규칙이 웹조사 심화(B2)가 축의 전제를 뒤집을 때,
  외부 제약(D)이 법령 경로를 바꿀 때, **투자능력(F) · 심화(B2) · 운영 지표(C2)가 동인 지도의 전제(어느 노드의 선택 · 근거 강도)를
  뒤집을 때**에도 선다 — 동인 지도의 정정은 `_raw/동인지도.json` 의 `정정[]` 에 옛 · 새 · 근거를 남기고 같은 문형으로 알린다.
  **B2 의 「축 추가 통지」는 정정이 아니다** — 심화에서 새 축 후보가 나왔으면 사람이 본 축은 그대로 두고 「이 축을 더할까요」를
  후보 · 근거 · 거친 민감도와 함께 알린다(답이 없으면 더하지 않는다).
  **이 창에서 넓이를 「대상」으로 보장하지 않고 「순서」로 챙긴다.** 그 시간이 공짜인 것은
  사람이 오래 생각할 때뿐이고 그건 통제할 수 없다 — 30초 만에 답하면 창도 30초다.
  그래서 **CP2(핵심+예비 βU)를 반드시 먼저 끝내고, CP3(넓은 표본 밴드)는 되는 만큼 받다가
  답이 오면 끊는다.** 받다 만 것은 캐시에 남아 다음 회차가 쓴다.
  **넓은 표본 밴드가 없다고 평가가 멈추지 않는다** — 「CP3 중단 · 미수집」으로 적고 간다.
  **후속 단계를 CP3 에 묶으면 병목이 뒤로 옮겨 온 것일 뿐이다**
- 갈래를 나눌 수 없는 환경이면 단계 번호 순서대로 돌고, 멈춤은 **3-1단계(배선된 모형의 거친 민감도 뒤) 한 번**이다.
  (2026-10-16 변경 — 종전에는 3단계 할인율과 4단계 시나리오에서 두 번 멈췄다. 축을 거친 민감도 뒤로 옮기면서 두 자리가 하나로 모였다)
- 멈춘 자리마다 무엇을 물었고 사람이 무엇을 답했는지를 기록에 남긴다. **문항은 그 자리의 재료째 기록한다(2026-10-17 S9-10)** —
  `python 스크립트/멈춤대조.py 가정.json --적기` 가 거친 바퀴 한 표의 문항마다 {잠정 값 · 범위 · 범위 출처 · 선택지(덧 · 주당가치) · 안 고르면 ·
  네 요소 뼈대}와 지문(엔진 소스 · 명세 · 가정 · 동인 지도 · 축 배선 · 핵심 표본 · 웹조사 파일의 md5)을 `_raw/멈춤기록.json` 의 `멈춤[]` 에 남긴다.
  다음 실행마다 `python 스크립트/멈춤대조.py 가정.json` 이 같은 덧으로 다시 셈해 — 선택지 주당가치가 0.5% 넘게 바뀌거나 순위가 바뀌면 통지 정정 문안
  (① 무엇이 바뀌었나 ② 선택지별 옛 · 새 값 ③ 순위)을 내고, 가정 · 동인 지도 · 축 배선 · 핵심 표본 · 웹조사 지문이 다르면 「멈춤 다시」를 낸다(불변식).
  멈춤 중(문항에 답이 없는 동안)에는 거친 바퀴가 동인 지도를 다시 쓰지 않는다. 사람의 답에 대상 · 값(또는 축)을 적으면 자체검사 ㊶ 이 가정에
  그대로 옮겼는지 본다
- **갈래를 나눠 돌릴 때는 값마다 소유 갈래를 하나씩 정하고 나머지는 읽기만 한다.**
  같은 값을 두 갈래가 각각 만들면 기준 시점이 달라 두 값이 생긴다
- **가르면 안 되는 자리가 넷이다.** 시나리오 세 벌을 세 갈래로 가르지 않는다(하나의 구조에 세 벌의 값이다) ·
  서술과 값을 동시에 하지 않는다 · 계산기를 종목마다 새로 짓지 않는다 ·
  **유사기업 갈래는 표를 내놓고 문장을 내놓지 않는다**(「상위 여섯 곳」으로 줄이는 것도 이미 추천이다)
- **갈래마다 이 규칙 파일을 통째로 준다.** 자기 단계 규칙만 잘라 주면 그 갈래가 못 본 규칙을 어긴다

## 금리를 받는 경로

**국고채(무위험이자율)와 등급별 회사채(타인자본비용)를 같은 표에서 받는다.** 조회일과 평가사 구성이 같아야 부도 스프레드를 뺄 때 짝이 어긋나지 않는다. 국고채를 한국은행 ECOS에서 따로 받아 오면 그 짝이 깨진다.

금융투자협회 채권정보센터 시가평가수익률, 평가사 평균 5개사. **화면이 프레임셋이라 클릭으로 따라가면 오래 걸리므로 스크립트를 쓴다.**

```bash
python 스크립트/kofia_bond_yield.py --date 2026-06-30 --gov          # 국고채 10년
python 스크립트/kofia_bond_yield.py --date 2026-06-30 --grade AA+    # 회사채 AA+ 10년
python 스크립트/dart_peer_screen.py --year 2025                      # 전 상장사 주요계정 (26호출 1분)
```

**국내 공시·유사기업 도구는 이 다섯이다.** 앞의 둘이 「싼 층」, 뒤의 셋이 「중간·비싼 층」이다.

```bash
python 스크립트/dart_fetch.py --회사 00129280 --기준일 2026-06-30   # 개황·이력·재무·앵커 통째로
python 스크립트/dart_fetch.py --회사 00129280 --기준일 2026-06-30 --앵커만   # 앵커만 뒤로 연장
python 스크립트/dart_peer_screen.py --year 2025                     # 전 상장사 주요계정 (싼 층)
python 스크립트/dart_induty.py   --codes-file 후보.txt              # 산업분류·상장시장·설립일
python 스크립트/dart_shares.py   --codes-file 후보.txt --year 2026 --reprt 11012   # 유통주식수
python 스크립트/dart_fs_all.py   --codes-file 핵심표본.txt --year 2026 --reprt 11012  # 차입금
python 스크립트/naver_price.py --ticker 011230 --domestic --부터 20230601 --까지 20260630
```

- **`dart_peer_screen.py` 는 기본이 전수다.** `--since` 로 거르면 살아 있는 상장사가 떨어진다 —
  실측에서 **대상회사 자신**이 그 필터에 걸려 자기 유사기업 표에서 사라졌다. 굳이 거를 때는
  `--대상` 에 대상회사 고유번호를 같이 줘서, 걸리면 스크립트가 죽게 한다
- **`dart_induty.py` 는 캐시가 남는다.** 첫 종목은 1,700곳에 14분이 걸리지만 두 번째 국내
  종목부터는 거의 공짜다. OpenDART 에 산업분류 일괄 창구가 없어 한 곳씩 두드리는 것이라 그렇다
- **`dart_shares.py` 의 `isu_stock_totqy` 는 발행주식수가 아니다** — 정관상 「발행할 주식의
  총수」(수권)다. 실측 2.6배 차이. 발행은 `istc_totqy`, 유통은 `distb_stock_co` 다

- 브라우저를 띄우지 않는다. 사이트가 자기 화면에 쓰는 내부 서비스를 그대로 부른다. **3초 안에 끝난다**
- 휴장일은 달력으로 계산하지 않는다. **값이 있는 날이 영업일**이므로 하루씩 앞으로 물리며 찾고, 실제로 쓴 날짜를 밝힌다
- 등급은 **AAA·AA+·AA0·AA-·A+·A0·A-·BBB+·BBB0·BBB- 열 개**, 만기는 3월~50년 열여섯 개
- 규격이 바뀌어 막히면 **비슷한 값으로 메우지 말고 멈춰서 보고한다**

**미국 기업이면 조회 스크립트가 다르다.** `kofia_bond_yield.py` 와 `dart_peer_screen.py` 는 국내 전용이다.

```bash
python 스크립트/sec_fetch.py --ticker PLTR                  # CIK 역조회·제출 이력·companyfacts → _raw/
python 스크립트/htm2txt.py                                  # 받아 둔 10-K·10-Q htm → 표 구조 살린 txt
python 스크립트/market_data.py --date 2026-06-30            # 무위험이자율·ERP·스프레드 캐시
python 스크립트/sec_주봉.py --tickers PLTR,^GSPC --기준일 2026-06-30   # 주봉 시세(공식 창구 Alpha Vantage. ^GSPC 는 SPY 로 대신)
```

- SEC 는 WebFetch 로 열면 403 이 난다. **User-Agent 에 연락처(`SEC_CONTACT_EMAIL`)를 붙인 requests 로만 간다** — 키트 sec 도구가
  환경변수에서 읽는다. 직접 지을 때도 `os.environ["SEC_CONTACT_EMAIL"]` 로만 채우고, 대화에 보이는 메일 주소를 스크립트 · 기록에 옮겨 적지 않는다(1.1.10)
- 재무 수치는 XBRL(companyfacts)에서만 받는다. 웹 검색값을 쓰지 않는다

## 실행 환경 (윈도우)

- **처음이면 준비점검**(2026-10-23 · 연구/준비점검_mcp_설계_20261023.md) — `python -X utf8 스크립트/준비점검.py`(명령 `/준비점검` · `/preflight`). 파이썬 · 패키지 · 엑셀 · DART 키 · SEC 연락처 · 접속 · DART MCP · 기저율 패널 · 버전 · 쓰기 자리 열세 항목을 끝까지 보고 표 한 장. 키 · 연락처는 `--저장 OPENDART_API_KEY`(표준 입력 · 화면에 안 보임)로만 받고 **값은 화면 · 로그 · 파일 어디에도 적지 않는다**. `_raw/준비점검.json` 은 신호파일 목록에 있어 자체검사 51 이 「준비점검 없이 · 30일 넘게」를 참고로 알린다. 플러그인 매니페스트(`.claude-plugin/plugin.json`)의 version 은 `버전.json` 의 ADDER 와 같아야 한다(도구상태점검 ③). `.mcp.json` 은 서버 쪽 S1 · S2(독자 키 헤더 · 저자 키 폴백 제거) 전까지 비워 둔다 — 채울 항목은 `.mcp.예시.json`
  위 줄을 지우지 않고 보완한다(2026-10-25 온보딩): 항목은 **열여섯**이다(⑤ 는 쓰지 않는 번호) — ⑭ 법령 조회 · ⑮ 갈래 권한 · ⑯ ECOS_API_KEY · ⑰ KOSIS_API_KEY(선택 · 있음과 꼴만 ·
  키트 도구는 아직 두 키를 읽지 않는다). `--설치` 는 빠진 키를 하나씩 묻고(빈 값이면 「나중에」), OpenDART · SEC 가 둘 다 없으면 첫 시작 안내 뒤 종료 1 — 절차는 `시작하기_인증키.md`
- **긴 한글이 든 파이썬은 셸 히어독으로 넘기지 않는다.** 파일로 쓴 다음 실행한다. 따옴표와 역슬래시가 셸에서 한 겹 풀려 문자열이 깨진다
- **긴 한글이나 정규식이 든 파이썬은 셸을 거치지 않는다 — 실행이든 수정이든 같다.**
  파일을 고칠 때는 편집 도구를 쓰고 히어독으로 소스를 패치하지 않는다.
  정규식의 백슬래시 b·d·1 은 셸에서 제어문자로 바뀌어 치환이 조용히 0건이 된다
- **한글을 부분 문자열로 일괄 치환하지 않는다 — 조사와 어간을 물어뜯는다.**
  *(되풀이 2회. 2026-09-04 조문화.)* 한국어는 낱말이 조사·어미와 붙어 있고 **다른 낱말의
  어간과도 겹친다.** 짧은 문자열을 치환 목록에 넣으면 형태소 경계를 안 보고 잘라 간다.
    실측 ① 「이 줄」 → 「이 항목」 으로 바꾸다 **「매출이 줄어도」가 「매출이 항목어도」**
       가 됐다. 「줄」이 「줄다」의 어간이기도 하기 때문이다
    실측 ② 「기타」 → 스트림 이름으로 바꾸다 **「수수료·기타」가 「수수료·전자담배」**
       가 됐다(옛 레터 생성기의 `사람말로()` — 그때는 「홑낫표로 감싼 자리만 바꾼다」로 막았다)
  **셋을 지킨다.**
    · **문장 또는 충분히 긴 구를 통째로** 바꾼다. 낱말 하나를 목록에 넣지 않는다
    · 굳이 짧은 것을 바꿔야 하면 **앞뒤 경계를 함께 넣는다** — 「이 줄이」·「이 줄은」처럼
      조사까지 붙여서. 낱말만으로는 어디에 붙을지 알 수 없다
    · **치환한 뒤 결과를 읽는다.** 바꾼 낱말이 다른 낱말의 어간인지 그 자리에서 확인한다 —
      「줄·선·판·세·값」 처럼 흔한 한 글자는 거의 언제나 걸린다
  이 규약은 **회차 산문(`근거`·`서사`)을 손볼 때 특히 걸린다** — 값이 아니라 글이라
  검사도 회귀도 안 잡고, 워크북에 그대로 실려야 보인다
- 콘솔 인코딩이 `cp949`라 `—`·`−`·일부 기호가 출력에서 터진다. **결과를 화면에 찍지 말고 UTF-8 파일로 쓴 뒤 읽는다.** 또는 `PYTHONIOENCODING=utf-8`을 준다
- 엑셀 재계산에 COM을 쓰면 연결이 자주 끊긴다. **값은 파이썬에서 굳히고 워크북은 마지막에 한 번 만든다**
- 외부 조회는 **연속 호출에서 끊길 수 있다.** 재시도를 넣고, 다 실패하면 비슷한 값으로 메우지 말고 멈춘다
- **도구의 인자는 줄여 쓰지 않는다**(2026-10-24 W18) — 키트 모든 `ArgumentParser` · `add_parser` 에 `allow_abbrev=False`. 줄인 인자가 다른
  인자로 풀려 엉뚱한 폴더를 만들던 결함이다(149곳). 새 도구도 같은 꼴로 짓는다

## 산출물 회차 — 세션을 열면 제일 먼저 정한다

같은 폴더에서 두 세션이 돌면 `_raw/` 의 덤프·대조·엔진 결과·완주 기록이 **조용히 덮인다.**
실제로 검증 에이전트에게 남의 워크북 덤프를 넘길 뻔한 일이 있었다. 그래서 **회차를 정한다.**

```
$env:DCF_회차 = "2차"        # 파워셸.  bash 는 한글 변수명이 안 되니 DCF_ROUND=2차
```

- 안 정하면 **작업 폴더 이름**이 회차가 된다
- 회차별 산출물은 `_raw/{회차}/` 로 간다 (`스크립트/산출물.py` 의 `산출물경로`)
- 붓기·대조·회귀·덤프는 **덮기 직전에 표식을 본다.** 다른 회차·다른 프로세스의 것이면
  경고하고 `이름__{회차}.확장자` 로 피한다. **조용히 덮이는 길은 없다**
- **회차실행은 돌 단계의 산출에 다른 회차 표식이 있으면 돌지 않는다**(1.1.15) — 다른 폴더에서 복사해 온 회차에서 생긴다. 도구는 피해 쓰는데 사슬은 옛 파일을
  읽게 되기 때문이다. 복사해 온 회차면 `회차실행.py 돌기 … --표식인수` 로 그 표식을 이 회차의 산출로 받고, 아니면 그 파일을 `_기록/` 로 옮긴 뒤 돈다
- 자세한 규약은 `가정_스키마.md` 의 「산출물 회차 규약」

## 장별 입력 규칙 — 워크북·기록

아래 규칙은 종목이 바뀌어도 그대로 쓴다.

### 워크북 규칙

- 워크북은 `(회사명)_DCF.xlsx` 하나만 쓴다
- 예측 대상기간: 재무기준일 이후 남은 기간부터 5차연도까지 + 영구.
  재무기준일이 6월 30일이면 첫 해는 하반기 여섯 달이다(평가기준일이 그 뒤여도 같다 — 날짜 둘. 재무기준일이 없으면 평가기준일)
- 확정한 값은 워크북 해당 시트에 직접 기록한다.
  답변에 표로만 보여주고 끝내지 않는다
- 시트 순서와 이름을 임의로 바꾸지 않는다
- 시트 이름을 바꾸거나 행을 넣고 지울 때는 다른 시트의 수식이
  깨지지 않는지 함께 확인하고, 무엇을 고쳤는지 알린다
- 직접 입력하는 칸은 노랑, 수식이 채우는 칸은 파랑으로 유지한다.
  스캐폴드에서는 수식 쪽이 셋으로 갈린다 — 다른 시트 참조는 초록, 시나리오 적용값은 보라, 계산식은 검정
- 수식 칸에 값을 덮어쓰지 않는다 — **`붓기.py` 가 막는다.** 스캐폴드 수식이 있는 칸은
  건너뛰고 「수식 보존」으로 보고한다. **덮을 칸을 가정 파일이 고르는 키는 없다**(v13 에서 걷었다 — 없어진 키는
  `스크립트/엔진/스키마.py` 의 없어진 키 표). 덮는 자리는 제안값 수식을 두지 않기로 한 12번 191~193 · 197~199(가정 190 · 196 의
  시나리오 줄)뿐이고, 붓기가 「수식 덮음(D11)」으로 알린다 — 그 두 가정은 값을 그대로 적는다
- 직접 입력하는 숫자는 값을 넣는 그 자리에서 노트에 근거를 같이 단다.
  조회값은 출처·문서·기준일·조회일, 판단값은 근거·정한 날·어느 단계.
  모르면 「미기재」라고 적는다. 비워두지 않는다
- 숫자는 `#,##0;[Red](#,##0);-`, 날짜는 `yyyy-mm-dd`
- 시트마다 맨 아래 검증행을 유지한다. 행을 새로 넣더라도 검증행은 남긴다
- 맨 앞 시트의 롤업은 「확인 필요」로 **시작하는** 칸을 센다.
  정확히 같은 칸만 세면 「확인 필요 (2건)」을 놓친다
- **가정**은 `12. 가정_시나리오` 한 장에만 손으로 넣는다.
  조회값은 `13. 원천_재무제표`, 할인율은 `3. WACC_working`이다. 손으로 넣는 시트는 이 셋뿐이다.
  계산 시트는 그 시트의 적용값 구간을 수식으로 참조한다
- 실적 열은 입력, 예측 열은 수식

### 기록 규칙

- 작업 폴더는 저장소로 둔다. 단계가 끝날 때마다 상태를 저장한다
- 저장할 때 메시지에 무엇을 왜 바꿨는지 적는다.
  "수정"이나 "업데이트" 같은 메시지는 나중에 아무 도움이 안 된다
- 구조를 바꾸는 작업(시트명 변경, 수식 일괄 수정, 가정 교체) 전에는
  반드시 먼저 저장한다
- **인증키·계정정보·개인정보가 든 파일은 기록에 넣지 않는다.**
  `.gitignore`에 등록하고, 새 파일을 만들 때마다 해당하는지 확인한다
  이미 들어갔으면 키를 폐기하고 재발급받으라고 알린다
- 엑셀 임시 파일(`~$`로 시작)은 기록에서 제외한다.
  쓸모는 없는데 계속 바뀌어 기록을 어지럽힌다
- 되돌리기를 시킬 때는 어느 시점으로 돌아갈지 후보를 먼저 제시하고
  사람이 고르게 한다. 임의로 되돌리지 않는다
- 저장소를 인터넷에 올릴 때는 비공개를 기본으로 한다
- **저장소에서 받은 데이터를 쓸 때는 어느 시점 값인지 확인한다.**
  평가기준일 기준 값과 갱신본이 나란히 있으면 섞지 않는다

## 동인 지도 규칙 — 무엇이 무엇을 미는가 (2026-10-16 신설)

**동인 지도는 `구조` 블록의 사람용 판이다.** 엔진이 읽는 기계 판은 가정 파일의 `구조`(원가 줄 산식 · 인건비 · 투자 · 운전자본 ·
법인세 · 매출 구분)이고, 사람과 검증이 읽는 판은 `_raw/동인지도.json` 이다. 둘은 같은 선택을 말해야 한다(검사 ㊶).
종전에는 갈래가 원천(A2) · 매출(B) · 유사기업(C) · 법령(D)뿐이라 원가 · 인건비 · 투자 · 운전자본의 동인은 4단계에서
본선이 절차 없이 정했고, 그것도 시나리오 축을 고른 **뒤**였다. **이제 그 층을 A3(동인원천) → E(비용동인) → 동인 지도 v0 로 멈춤 앞에 둔다.**

**이 절은 업종을 가리지 않는다.** 키트는 독자가 고른 아무 회사(한국 · 미국, 제조 · 소프트웨어 · 플랫폼 · 유통 · 소비재 · 서비스 ·
수주 산업 · 바이오)를 돌리는 도구다. 그래서 A3 · E · F 는 **회사 유형 판정**에서 출발하고, 유형이 동인 후보와 원천을 고른다.

- **회사 유형을 먼저 판정한다.** 공시의 사업 내용 · 부문 주석 · 수익 인식 주석 · 비용의 성격별 분류로 가른다(겹칠 수 있다) —
  설비 집약 제조 · 조립 · 경공업 제조 · 소프트웨어 · 구독 · 플랫폼 · 중개 · 유통 · 소매 · 소비재 브랜드 · 인력 서비스 · 수주 산업(건설 · 조선) ·
  바이오 · 제약 · 숙박 · 운송 · 통신 · 클라우드 · 데이터센터 · **위탁 생산**(팹리스 · 외주 조립 — 자기 생산능력이 매출 상한이 아니다 · 외주처 능력은
  외부 제약) · **합작 생산**(지분법 · 합작 법인이 만든다 — 능력은 합작 몫으로 본다). 판정과 근거를 `_raw/동인지도.json` 머리에 적는다
  (2026-10-25 J4 — 클라우드 · 데이터센터는 전력 용량 · 서버가 투자 동인이고 유형자산 ÷ 매출 ≥ 0.3 일 때만)
- **유형은 낱말만으로 서지 않는다(2026-10-25 FX-A — 유니버스 F 물결 62곳에서 조선 · 방산 · 전력기기 · 건설의 수주 산업이 일곱 번 넘게 빠졌다).**
  **수주 산업은 구조로도 선다** — 공시 수주잔고 표의 잔고 ÷ 연환산 매출이 0.3 이상이면(미국은 RPO ÷ 매출 3배 이상) 낱말 · 상대 문턱과 무관하게
  「수주 산업」(A3 `유형.신호`). 잔고가 외화 · 수량이라 잴 수 없으면 판정에 넣지 않고 근거에만 적는다.
  **낱말은 맥락을 본다** — 선박 · 항공기를 만드는 회사의 「선박」(앞뒤에 건조 · 제작 · 수주 · 인도)은 운송 낱말이 아니다. 숙박 · 운송 · 통신은 서비스 낱말
  (객실 · 좌석 · 노선 · 여객 · 탑승률 …)이 셋 이상일 때만 탈것 낱말까지 센다. 아파트 · 주택 「브랜드」 는 소비재 낱말이 아니다. 부문 · 상호 이름에 붙은
  「솔루션」 은 소프트웨어 낱말이 아니다. 데이터센터에 **파는** 회사(수요 · 시장 · 고객 · 납품 곁)의 데이터센터 낱말은 세지 않는다.
  **판정 보류로 멈추지 않는다** — 낱말이 문턱에 못 미쳐도 유형자산 ÷ 매출 ≥ 0.4 이고 제조 낱말이 셋 이상이면 「설비 집약 제조」 후보를 근거와 함께 낸다
- **유형 신호를 다듬는다(2026-10-25 FX2-A — 고친 도구로 62곳을 다시 돌려 남은 잡음).** 위 줄을 지우지 않고 보완한다.
  ① **합작 생산은 강한 문장일 때만** — 합작 · 지분법 낱말 + 생산 낱말은 약한 신호(근거에만 적는다). 피투자회사에서 생산물을 받는다 · 설비투자를 나눠 낸다는
  문장이 있고 유형자산 ÷ 매출 < 0.2 이면 「합작 생산」이고 제조 유형을 뺀다(공장은 합작에 있다 — 이때 약한 외주 문장은 「위탁 생산」으로 가지 않는다)
  ② **클라우드 · 데이터센터는 용량을 빌려 주는 회사만** — 데이터센터 낱말(붙여 쓴 datacenter 포함) + 유형자산 ÷ 매출 ≥ 0.3 + 용량 임대 매출 문장(클라우드 서비스 ·
  IaaS · GPU 클라우드 · 코로케이션). 자기 데이터센터가 투자 동인일 뿐인 플랫폼 · 제조사는 이 유형이 아니다(위 J4 줄의 보완 — 능력 역할은 「투자동인」)
  ③ **일반 낱말은 핵심 낱말과 짝일 때만** — 브랜드 · 대리점 · 플랫폼 · 사용자 · 솔루션은 그 유형의 핵심 낱말(화장품 · 식품 … / 중개 · 거래액 · 커머스 · 광고 매출 … /
  소프트웨어 · SaaS · 구독 …)이 셋 이상일 때만 센다 ④ **자기 공장 능력을 공시하면 약한 외주 문장은 위탁 생산이 아니다** — 국내 생산능력 표 · 가동률이 있거나
  미국 10-K 에 자기 공장 · 팹 능력 문장이 둘 이상이면. 팹리스 · 생산 시설 없음(강한 문장)은 그대로 「위탁 생산」 ⑤ **보류의 마무리** — `유형.보류후보` 를 내고,
  맨 앞 유형이 자기 문턱의 절반 이상이고 둘째(낱말만으로 정하는 유형)의 두 배 이상이면 그 유형. 재무 지문 「설비 집약 제조」는 제조 낱말이 다른 유형 낱말보다
  문턱 비율로 앞설 때만(물류 · 데이터센터 설비 회사를 제조로 부르던 오판) ⑥ **미국 원문 범위** — 유형 낱말 = Item 1(직접 읽은 것과 미국원천 것 중 긴 것) + Item 2 ·
  외주 · 합작 문장 = Item 1 ~ Item 2 전체(위험 요인 · 설비 절 포함) · IFRS 20-F 회사는 `ifrs-full` 연차 값으로 재무 지문.
  실측: 미국 — 위탁 생산 · 플랫폼 · 소프트웨어 + 클라우드 · 설비 집약 제조(파운드리) · 합작 생산으로 바로잡힌 회사 다섯, 자기 공장 문장으로 위탁 생산이 빠진 회사 하나,
  부문 재료가 없어 판정 보류로 남은 회사 하나 / 국내 — 브랜드 · 플랫폼 · 소프트웨어 잡음과 약한 외주의 위탁 생산이 아홉 곳에서 빠짐(수주 산업 · 설비 판정은 그대로)
- **「능력」은 매출의 상한을 정하는 자산 · 자원이다** — 생산설비 · 라인 · 매장 · 면적 · 서버 · 데이터센터 용량 · 좌석 · 객실 · 편대 ·
  인원(인력 서비스) · 연구개발 파이프라인(임상 단계별 과제). 능력이 매출을 묶지 않는 회사(자산 경량 소프트웨어 등)는 능력 노드를
  **「해당 없음 — 능력이 매출 상한이 아니다」**로 적는다. 엔진에서는 `구조.매출구분[].판매량산정 = 능력` 의 `라인[]`(A-668+2j)이
  능력 단위의 자리다 — 「라인」은 엔진의 칸 이름이고 생산설비만 뜻하지 않는다(매장 · 서버 · 좌석도 같은 칸에 선다)
- **능력이 매출 상한인가는 유형 낱말 하나로 정하지 않는다**(2026-10-25 FX-B — 옛 「능력 판정은 유형이 먼저다」(S5-14)를 바꾼다. 유니버스 F 물결 62곳에서
  양방향으로 틀렸다: 클라우드 · 자체 원료 공장 바이오를 「해당 없음」, 가동률 50% 대 · 수주 생산 · 명목 능력 회사를 「예」). 도구 판(`투자능력.상한판정`)과 F 갈래가 같은 차례를 밟는다 —
  ① **수주 구조 신호** — 수주잔고(A3 수주잔고표 · 사업지표 수주잔고 · 미국 RPO) ÷ 연환산 매출 ≥ 1 → 상한종류 「잔고소화」 후보(설비 상한 여부는 ②③ 으로)
  ② **공시 가동률**(공장 · 품목 · 부문 · 반기도) — ≥ 85% 「예」(100% 넘으면 정규시간 능력 · 흔들림) · 60~85% 흔들림 · 30~60% 수요가 정함 · < 30% 명목 능력 ·
  기간마다 같은 값 = 실적 역산 · 금액 기준 = 명목 금액(뒤 셋은 상한 근거가 아니다) · 인시 기준이면 상한종류 「인시」(J5 — 동인지도짓기가 인건비 노드에 「능력 근거」 줄만 붙인다).
  가동률이 「해당 없음」이어도 ③ 이 분명히 「예」면 「예」(흔들림) ③ **숫자 대조** — 유형자산 ÷ 매출 ≥ 0.4(토지 · 건설중 뺀 판) · 유형 CAPEX ÷ 매출 ≥ 0.1 ·
  유형 CAPEX ÷ 유형 몫 상각 ≥ 2: 둘 이상 넘으면 「예」 · 하나도 못 넘고 회색 띠(0.25 · 0.05 · 1.2 이상)에 든 것이 둘 미만이면 「해당 없음」 · 나머지 혼재
  (CAPEX ÷ 상각 < 1 이거나 인수로 늘어난 해는 유형자산 문턱을 세지 않고 · CAPEX ÷ 매출 < 3% 면 CAPEX ÷ 상각은 튄 값) ④ **문장 · 낱말** — 외주 · 위탁 · 팹리스 →
  「해당 없음」 상한종류 「외주처」(공급사 능력은 외부 제약 D) · 합작 · 지분법 생산 → 「예」(흔들림 · 합작 몫은 곁 칸 — J2) · 데이터센터 → `역할` 사람 확인 ·
  그래도 못 정하면 유형 낱말 ⑤ 다부문은 부문마다(A3 `유형.구분별상세` — 부문 자산 배분이 없으면 회사 전체) ⑥ 보류여도 멈추지 않는다(`판정순서` 에 단계마다 남긴다).
  **판정은 후보 — 확정은 본선이다.** `투자능력.자산경량인가(원) → (bool, 까닭)` 은 옛 반환 꼴 그대로(동인진단) — 판정이 「해당 없음」이고 상한종류가 잔고소화 · 인시가 아닐 때 참
- **판정 차례를 다듬는다(2026-10-25 FX2-B — 위 ①~⑥ 을 지우지 않고 보완한다).**
  ㉠ **문장이 숫자를 이기지 않는다** — 외주 · 위탁 · 팹리스 문장은 강한 꼴(전량 · 대부분 외주 · fabless · rely on third-party foundries · 자체 생산 시설 없음)일 때만
  쓴다. 고객 OEM · 수탁(CMO — 남의 제품을 만들어 주는 쪽) · 부품 조달 문장은 외주가 아니다. 강한 외주 문장도 숫자가 설비 집약을 가리키지 않을 때(문턱 넘음 0 ·
  회색 띠 1 이하 · 유형자산 ÷ 매출 < 0.2 또는 CAPEX ÷ 매출 < 0.05)만 「해당 없음(외주처)」 — 숫자가 둘 이상 회색이면 흔들림 표지만 남긴다
  ㉡ **합작 생산** — 「합작 상대에게서 생산물을 받는다 · 공급받는다」 꼴(obtained / purchased from our joint ventures · 지분법 … 로부터 공급 · 매입)일 때만 — 자기
  유형자산이 작아도 「예」(상한종류 「합작」 · 흔들림 · 합작 몫 CAPEX 는 곁 칸 J2). 합작 법인 이름만으로는 아니다(자기 연결 합작 공장은 숫자 대조로)
  ㉢ **역할 — 투자동인** — 데이터센터 · 서버가 CAPEX 를 정해도 용량을 팔아 버는 매출(클라우드 · 수주 · RPO)이 보이지 않고 능력 유형도 아니면 `역할: 투자동인` ·
  상한 「해당 없음」(흔들림) — 매출은 사용자 · 광고 수요가 정한다. 클라우드(본문 · 부문 이름)나 수주 · RPO 가 있으면 매출 상한
  ㉣ **수주 산업의 상한 — 뜻 하나** — 수주잔고 ÷ 연환산 매출 ≥ 1 이면 공시 가동률 중앙 ≥ 0.9, 또는 최대 ≥ 0.9 이고 증설 투자 중(유형 CAPEX ÷ 상각 ≥ 2)일 때만
  「예」(상한종류 인시 · 설비). 그 밖(0.9 미만 · 일부 라인만 높고 증설 없음 · 외주 시공 · 공시 능력이 인원 · 면적에 따라 「유동적」인 수주 생산 · 가동률 공시 없음에
  능력 유형도 아님)은 「해당 없음(수주 산업)」 상한종류 「잔고소화」 → 매출 노드. 「예(잔고)」 표기는 쓰지 않는다
  ㉤ **가동률 묶음 셈** — 최근 두 기간(직전 회계연도 · 기준일 누계)의 줄만 · 여러 법인 줄이 섞이면 대상 회사 자체 줄로(종속 · 상장 자회사 줄은 `남의줄` 표지) ·
  사업의 내용 문장에서 뽑은 가동률뿐이면 약한 근거(숫자 대조로 정함) · 「예」여도 최근 기간에 60% 밑 라인이 있고 숫자 대조가 「해당 없음」이며 CAPEX ÷ 상각 < 1 이면
  「해당 없음」(흔들림 — 100% 넘는 라인은 정규시간 능력) · 숫자가 「해당 없음」이어도 자체 생산능력 증설 문장(물리 단위 · CAPEX ÷ 상각 ≥ 1)이면 「예」(흔들림)
  ㉥ **부문별 차례** — 클라우드 · 데이터센터 부문(회사 「예」) · 기타 · 서비스 · 금융 · 유통 · IT · 건설 부문은 이름이 먼저(건설은 상한종류 잔고소화) → 부문 이름 핵심
  낱말과 짝인 가동률 줄의 중앙 → 부문 자산 ÷ 매출 → 부문 유형 → 매출 0 → 회사 판정 물려받음(`물려받음: true` · 흔들림). 영업부문 주석의 고객 정보 표는 부문이 아니다
  ㉦ 토지 · 건설중을 뺀 유형자산이 음수거나 유형자산보다 크면(표 단위 · 범위가 다름) 뺀 판을 쓰지 않고 `뺀까닭` 에 적는다.
  실측(유니버스 61곳): 상한 전체 일치 80 → 95% · 정답 「해당 없음」에 「예」 5 → 0 · 부문별 14 → 36%(남은 짝없음은 미국 부문 재료 없음 · 제품 단위 정답).
  남은 미스 셋은 모두 「예」 → 「해당 없음」 쪽(가동률 80% 수주 산업 · 인시 표 없는 방산 · 부문 하나만 상한인 바이오)
- **원문 거름 · 상각 분모 · 명목 능력(2026-10-25 FX4-F — R2-run 결함 D1 ~ D5 · 위 ①~⑥ · ㉠~㉦ 을 지우지 않고 보완한다).**
  ① **남의 회사 원문은 대상 보고서가 아니다** — 원천 폴더에서는 대상 회사의 정기보고서만 대상 보고서로 읽는다. 수시공시 받기가 상장 종속회사의 사업보고서까지
  `_raw/수시공시원문/` 에 두므로, 원문 곁 XML 표지의 제출인 고유번호(`<COMPANY-NAME AREGCIK>`)가 대상(`_raw/dart_기업개황.json`)과 다르면 읽지 않고 `원문버림` 에 한 줄로
  센다. 놓치면 579 · 상각 · 생산능력 표가 종속회사 값으로 덮인다(R2 실측 — 자동차 회사 FY2025 579 5.0조 → 1.8조 · CAPEX ÷ 상각 202 · 능력 단위 322 → 1,260)
  ② **유형 몫 상각 · CAPEX ÷ 상각의 분모** — 유형 몫 상각은 보고서마다 연결 주석 **유형자산 변동표 합계 열**의 감가상각이 먼저다(사용권 열은 뺀다 · 자산마다 「합계」
  소계가 있는 다단 머리는 자산 열 합 · 줄 = 자산 종류 · 열 = 움직임으로 가로세로가 바뀐 표는 돌려 세운다). 자산 종류별 합은 그다음이다. 어느 판이든 같은 기간 총 상각(579)의
  0.05 ~ 1.02 배 밖이면 그 기간은 쓰지 않는다. F 는 CAPEX ÷ 상각의 분모를 **기간마다** 고른다 — 유형 몫(검산 통과) → 579 − 무형 상각 → 579 차례이고, 뜻을
  `CAPEX비율.상각분모열` 에 적는다. 참고 칸 `현금기준.CAPEX대비총상각`(유형 취득 ÷ 579)은 정의가 다른 옛 판 · 자료와 견줄 때만 쓴다
  ③ **명목 능력 · 능력 표 묶음** — 능력 표의 단위가 통화면 명목금액, 설비 가동시간(인시 · MH 가 아닌 시간)이면 명목시간이다. 물리 능력이 아니므로 상한 「예」의 근거 ·
  단위 투자비 · 값짝에서 뺀다. 설비 가동시간 품목과 이름이 같은 가동률 줄도 판정에서 뺀다. 능력 표는 (품목 · 단위)로 묶은 한 단위의 시계열이다. 합계 · 소계 줄, 금액 단위의
  자산 종류 줄(생산설비의 현황), 부문 재무 줄(매출액 · 영업손익 · 자산)은 능력이 아니다. 중간 열 연환산은 속도 단위(톤/월)와 「현재 연 능력」(직전 회계연도 값의
  0.75 ~ 1.35 배)이면 하지 않는다
  ④ **「해당 없음」이어도 능력은 남긴다 · 수주 산업의 증설 공시** — 능력이 매출 상한이 아니라고 판정해도 능력 단위 · 증설은 역할 「투자동인 · 참고」로 산출에 남긴다
  (증설 · 감가상각 · 유지 CAPEX 의 재료). 수주 산업은 위 ㉣ 의 가동률 규칙에 더해, 기준일 앞 3년 안 **본사** 신규시설투자 · 유형자산 취득 결정의 목적이 생산능력 증설이고
  (연구소 · 사옥 · 부동산 아님) 가동률 최대 ≥ 80% 면 「예(흔들림)」. 상장 종속회사의 결정은 세지 않는다
  ⑤ **인시 가동률 머리 · 자회사 이름 부문** — 「(3) 가동률 (단위 : MH, %)」처럼 머리 글이 단위 줄과 한 줄이어도 가동률 열 · 가동가능 · 실제가동 · MH 머리가 있으면
  가동률 표다. 부문 이름이 종속 · 상장 자회사 이름이면 그 법인 이름으로 시작하는 가동률 줄(최근 두 기간)로 그 부문을 판정한다(회사 판정을 물려받지 않는다)
  ⑥ **회귀 정답은 독립이어야 한다**(시험 · `설계/0_결정.md` 2026-10-25 총괄 결정) — 유니버스 손 보강판의 `CAPEX비율.CAPEX대비상각` 62곳 가운데 34곳은 손이 다시 재지 않고
  옛 도구(A3 상각유형)의 값을 그대로 둔 것이라 정답이 아니다(지금 `_F회귀시험` 은 이를 `분모: 옛도구` 로 M8 에서 따로 센다). 픽스처는 고친 A3 로 다시 뜨고
  (`F회귀자료짓기.py --A3다시`), M8 은 손이 원문으로 다시 잰 정답(27건)만 분모로 삼아 바닥을 그 정의로 다시 잡는다. 옛 도구 값과의 일치(픽스처 바닥 M8 93%)는 버린다.
  다시 뜨기와 바닥 다시 잡기는 다음 단계 R3 에서 본선이 한다. 그 전까지 픽스처는 그대로다
- **동인 후보는 업종 중립이다** — 물량(판매량 · 출하) · 능력 · 단위 경제(사용자 · 가입자 · ARPU · 거래액 · 주문 건수 · 테이크레이트) ·
  인원 · 자산군(취득원가 · 순장부) · 매출액 · 물가 · 고정 금액. 유형별 기본 후보는 `.claude/갈래/E_비용동인.md` 의 표가 정본이다
  (예: 설비 집약 제조 — 원가는 취득원가 · 물량 / 소프트웨어 — 원가는 인원 · 사용자 · 매출액 / 유통 — 매입원가는 매출액, 점포비는 매장 수 · 면적 /
  플랫폼 — 거래액 · 주문 건수 / 인력 서비스 — 인원 · 가동률)
- **원천이 없으면 둘을 가른다.** 그 유형에 원래 없는 원천이면 「해당 없음」, 있어야 하는데 못 찾았으면 「확인 불가」(원인 분류와 함께).
  성격별 비용 주석이 없는 미국 회사는 기능별 비용 표 · 주식보상비용 · 감가상각 각주 · 부문 주석 · 10-K Item 1 의 운영 지표(매장 수 · 사용자 수 · 직원 수)가 대안이다
- **노드는 열셋이다.** 매출 구분 Q(물량 · 능력 · 단위 경제) · 매출 구분 P(판매단가 · ARPU · 테이크레이트) · 원가 줄 k(5번) · 판관 원가 줄(5~7, 6번) ·
  연구개발 · 인건비 · 유지 CAPEX · 성장 CAPEX · 감가상각 · 운전자본 · 법인세 · 한시적 현금흐름 · 영구. 노드마다
  **선택 · 근거(출처 딱지) · 근거 강도 · 소유 갈래 · 읽는 상위 노드 · 검사 번호** 여섯 칸을 적는다. 유형에 없는 노드는 「해당 없음」과 까닭

| 노드 | 엔진 자리 | 동인 후보 | 기본 판정 | 소유 | 검사 |
|---|---|---|---|---|---|
| 매출 구분 Q | `구조.매출구분[].경로` · `판매량산정` · `라인[]` · A-6s0 · 668+2j | 공시 물량 · 능력 × 이용률 · 단위 경제 지표 · 증가율 | 매출 분해 규칙의 판정 흐름 | 본선(합류) + F | ⑮ ㉓ ⑨ |
| 매출 구분 P | `단가경로`(직접 · 수렴 · 연동) · A-6s3 · 6s6 | 공시 변동률 · 정상 수준 수렴 · 다른 구분에 연동 | 단가가 공시되지 않으면 단가를 축으로 삼지 않는다 | 본선 + B2(CP3) | ① ⑱ |
| 원가 줄 k(5번) | `구조.원가줄[].산식` · `연동기준` · `가격지수` · `설비기준` · `자산군` · `보조산식` · `지표` · `지표구분` · `수준지수` | 매출액비율 · 물량단위원가 · 설비계수 · 물가연동(수준지수 = 소비자물가 · 임금 · 인력 · 자체 — S4) · 지표계수(매출 구분 판매량 · 평균 인원 · 기초 유형자산 — S3 지표연동) | **성격(성격 사전 + 활동 동인 탄력성) → 그 안에서 공통 창 표본 밖(롤링 기원) 최소 · 물리 동인 우선 · 성격 짝**(판정 방법 아래) | E | ㉔ ㉖ ㊵ ㊸ X8 X13 |
| 판관 원가 줄(5~7) | 같은 꼴(6번) | 매출액비율(판매 연동분) · 물가연동(고정분) · 지표계수(매장 · 인원 · 순장부) | 매출원가·판관비 규칙의 고정/연동 — 고정 몫이 0 이면 ㉔ 오류(성격별 실적이 없는 서식이면 경보) | E | ㉔ |
| 연구개발 | 원가 줄 5 또는 A-942(가름) | 금액(회사 결정) · 파이프라인 단계 · 매출액(근거가 있을 때만) | 매출비율로 밀지 않는다 — 기본 물가연동 + 수준 조정(A-753). 성격별 표가 있는 회사는 연구개발이 성격별 줄 · 인건비 안에 이미 있다(536 합계를 원가 줄 5 로 다시 세우면 이중), 기능별 표시(미국)는 R&D 가 원가 줄 5 | E | ㉔ |
| 인건비 | `구조.인건비.산정방식` · `인원경로` · `성과급` · A-503 · 504 · 510 · 521 | 인원 × 단가(E 는 산정방식을 고르지 않는다) · 인원의 동인(물량 · 매출 구분 Q 지표)과 탄력성 · 이익연동 성과급(1인당 인건비 ~ 추세 + 1인당 영업이익 · 원문 「영업이익의 x%」) | 인원 범위(본사 · 연결) 표시 · 성과급 근거가 서면 성과급 = 차감후 · 510 범위 · 503 = 엔진 7번 12 와 같은 자의 1인당 급여(성과급 구조대로 성과급을 뺀 값 · 범위 = 연결 범위가 같은 해(531 ÷ 547 이 ±15% 넘게 바뀐 해 앞을 뺀다)의 정상 수준 폭 — 강건 1σ · 끝 점은 엔진 기준 시점(반기면 연환산) — 포함 값 · 별도 547 ÷ 본사는 대조만) · 504 = 엔진자 근거(거시 · 회사 1인당 급여 추세 · 하한 물가)로 범위, 계리 가정(승급 포함 — 다른정의) · 본사 범위 1인당은 대조(S5-02) · 인원경로 = 물량연동(탄력성이 서면) 또는 증가율. 기능별 표시(원가 줄 = 인건비를 품은 총액)는 미분리가 기본이고 인력 비용 줄은 수준지수 = 인력 | E | ㉔ ②-2 · ②-3 · ②-4 · ㉔-b ㉖ |
| 유지 CAPEX | `구조.투자.유지규칙` · A-850 · 851 · 854~858 | 취득원가비율 · 매출연동 · 상각연동 · 판매량연동 · 직접 | 실적 = 편입(취득 + 대체 — 사업결합 뺀) · 밑 = 기초 취득원가 · 유지율(850)은 **증설이 작은 해**(매출 성장 < g + 5%p 또는 건설중인자산 감소)의 편입률 범위 · 자산 경량(능력이 매출 상한이 아니다 · 위탁 생산)은 매출연동(851 = 현금 유형 CAPEX ÷ 매출). **능력 유형은 매출액이 이겨도 매출연동이 아니다**(조업도 대용치 · 취득원가비율 또는 상각연동) · 성장 투자와 함께면 851 은 유지분만(S5R1-N1) | E | ㉖ ㊹ X3 X10 R-111 |
| 성장 CAPEX | `구조.투자.프로젝트[]` · A-86p · 리드타임 · `구조.투자.성장규칙` · A-859 | 공시 투자계획(기투자 · 향후투자) · 약정 · 회사 발화 · 능력 한 단위당 투자 · Sales-to-Capital(Δ매출 ÷ Δ순유형자산) | 투자와 회수를 같은 층에. 프로젝트가 없는 성장은 성장규칙 = 매출자본비율(성장 CAPEX = Δ매출 ÷ 859 — 「성장은 공짜가 아니다」) | F(도구 판은 A3 직후 · v0 앞) · E(859) | ㉝ ㊷ ㊹ R-110 |
| 감가상각 | `구조.투자.상각방식` · A-801 · 802 · 156 | 상각률(순장부) · 빈티지 | 관측 상각률(유형 몫 상각 ÷ 기초 순장부 — 사용권 · 무형 상각 뺀) ≈ 1/내용연수의 두 배(꾸준히 투자하는 정상상태 — 성장 회사는 그보다 작다) 대조 · 내용연수(80g)는 회계정책에서(A3) · 신규 투자가 기초 순장부의 30% 를 넘으면 빈티지 | E | ㉘ ㉙ ㊷ |
| 운전자본 | `구조.운전자본.*` · A-178 · 182 · 186 · 190 · 미지급 항목 | 매출 · 매출원가 · 발생원가 · 재료비및경비 · 기타 순운전자본(190 — 계약부채 · 미지급 비용) | **국면별(사이클 신호) 또는 몇 개년 실적 범위 — 엔진 자로**(S6) · 시나리오 · 연도별 | E(A3 실적 · 회전기준별) | ㉑ ㊳ ㊺ X1 X2 X9 |
| 법인세 | A-196 · 200 · 204 · 208 · 942 · 943 · `구조.법인세.*` | 법정세율 + 공제 따로 · 실효 → 한계 수렴 · 한계 고정 | 법인세 규칙의 경로 판정(E 법인세 노드 — A3 법인세 블록 · S6-07) | E(갈래 · 재료) + 본선 + D(법령) | ⑭ ⑪ ⑳ |
| 한시적 현금흐름 | `구조.한시적현금흐름[]` · A-395 · 404 · 413 | 법령 경로 · 계약 시한 | D 의 `경로` · `영구화금지` · F 의 `계약시한[]` | D(법령) · F(계약) | ㉟ M-07 |
| 영구 | `구조.영구가치.*` · A-212 · 219 | 영구열 · 정상유지투자 · RONIC | 영구가치 규칙 | 본선 | ⑥ ㉝ ㉞ |

- **근거 강도는 넷이다** — 명문(공시 · 법령 원문) · 실측(공시 시계열로 잰 계수) · 유추(동종 · 업계) · 추정(판단).
  **「추정」인 가정 칸이 멈춤 문항의 후보다**(「모델링 요청을 받으면」 — 상위 3개 ∩ ±5%)
- **판정 방법(E)**(2026-10-17 S3 판 — `스크립트/동인진단.py` 머리가 계산 정의의 정본): 항목마다 실적 시계열(가능하면 열 해 · 회계연도 열)을 동인 후보마다 나눠
  계수 시계열을 만든다. ① **해를 거른다** — 성격별 줄 합이 매출원가 + 판관비와 2% 넘게 다른 해(합계 이중 · 표 읽기 오류)와 금액 · 매출 비가 둘 다 전후 해
  중앙값의 0.5~2배 밖인 해(이상치 · 재분류)를 빼고 `확인불가` 에 적는다. 음수 실적 노드는 판정하지 않는다(대체 · 환입 확인) ② **공통 창** — 후보는 같은 해들로만
  견준다(관측이 짧은 후보는 「창 밖」으로 표시) ③ **설명력** — 추세 뺀 변동계수 · 롤링 기원 셋의 표본 밖 평균 절대오차 · 로그 차분 회귀의 탄력성
  (Δln 비용 = a + b Δln 동인 — 절편이 물가 · 임금 같은 공통 추세를 먹는다) ④ **활동 동인** — 엔진 자리가 있는 물리 동인(물량 · 취득원가 · 순장부 · 인원 ·
  매출 구분 Q 로 세운 사업지표)과 매출액을 표본 밖으로 견주고, 상대 20% 안이면 물리 동인(조업도 대용치로 매출을 쓰지 않는다) ⑤ **성격** —
  성격 사전(성격별 줄의 변동 · 고정 · 준변동 · 혼합을 금액으로 가중)을 먼저 두고, 활동 동인 대비 탄력성의 90% 신뢰구간이 그것을 배제할 때만 바꾼다
  (0.35 아래 = 고정 · 0.65 위 = 변동 · 사이 = 준변동) ⑥ **산식** — 고정 = 물가연동, 변동 = 활동 동인의 엔진 자리, 준변동 = 둘을 섞고 보조 산식 비중(A-7k4)의
  범위를 탄력성 구간에서 낸다. **근거 강도는 공통 창 다섯 해 이상 + 표본 밖 ±5% 안 + 자료가 성격을 가렸을 때만 「실측」**이고, 판단 칸은 칸마다 「추정」 ·
  범위 출처를 적는다. 관측이 셋 미만이면(신생 · 상장 직후) 기능별 앵커(매출원가 · 판관비 — 열 해 안팎)의 매출 탄력성과 성격 사전으로 「유추」 구조초안을 낸다.
  미국(기능별 표시)은 기능별 넷(원가 줄 1 매출원가 · 5 연구개발 · 6 판매및마케팅 · 7 일반관리)을 노드로 같은 판정을 돌린다(「해당 없음」 아님).
  **기능별 총액에는 인건비 · 주식보상 · 상각이 들어 있다(2026-10-17 S3R1-N1)** — 원가 줄 정상 수준은 총액 − 상각 몫(8번이 상각을 따로 붙인다)으로 재고, 인건비는
  구조초안에서 **미분리**다(인원 × 단가를 또 세우면 두 번 실린다 — 세우려면 원가 줄 비율을 인건비 추정분만큼 다시 잰다 · 자체검사 ㉔ ②-2 오류).
  **판단 칸의 범위는 그 가정 칸의 척도로 낸다(S3R1-N2)** — 수준 배수(7k3)는 추세 잔차로(명목 금액 ÷ 마지막 해는 성장을 수준으로 읽는다), 임금상승률(504)은
  거시 · 계리 가정 · 같은 범위 1인당으로(성과급 · 범위 차가 섞인 연결 ÷ 본사 1인당은 방향만 — S4-03). 칸마다 `척도` 를 적는다.
  **지금 값이 범위 밖인 칸은 순위에 남는다(2026-10-17 S3R2-N1)** — 저자 가정이 실적을 벗어난 칸이라 가장 물어야 할 칸이다. 거친 바퀴가 「범위 확인」 비고를 달고
  문항이면 문장 맨 앞에 「지금 값이 실적 범위 밖」을 싣는다. 순위에서 빼는 것은 칸의 척도가 가정 칸의 척도와 다른 **척도 오류**와 범위의 기저(`기저`)가 엔진자가 아닌 **기저 오류**뿐이다(S4R1-N1 —
  엔진과 다른 정의 · 범위의 값을 범위 끝에 두면 사람에게 이중계상 · 범위 삭제를 판단 폭으로 묻게 된다). **기저는 칸마다 잰다**(S5-02 — 일괄 표시가 아니다) —
  근거마다 엔진자 · 다른범위 · 다른정의를 적고(`기저근거`), E 가 가리지 못한 칸은 「모름」이다(모름은 순위에 남기고 비고만 단다).
  **성격 짝(S3R1-N4)** — 줄 성격이 받는 활동 동인(재료 · 외주 → 물량 · 설비 · 구분 Q / 임차 → 능력 · 순장부 · 인원 / 인건비성 → 인원 — `성격별비용.동인짝`)이 노드 금액의
  절반 넘게 받지 않는 동인은 후보에서 뺀다(원재료비가 본사 인원으로 자라지 않게). **추세가 물가보다 5%p 넘게 빠른 물가연동 줄(S3R2-N3)** 은 판단 칸 7k2(수준지수 =
  자체 · 범위 [물가, 추세])를 낸다 — 거친 바퀴가 그 구조로 바꾼 판에서 민다.
  **엔진 자리가 없는 동인이 이겨도 매출액비율로 조용히 떨어지지 않는다** — 그 지표를 매출 구분 Q 로 세우면 지표계수(지표 = 구분)로 읽히고, 아니면 판단 칸
  「지표연동 — 매출 구분 Q 로 세울지」를 남긴다.
  예: 설비 집약 제조(예시 사례 SK하이닉스 — 회차 구조 원가 줄 1 = 재료비 및 경비 나머지) — 공통 창 FY2020~25 에서 ÷평균 취득원가(자산군 1)의 표본 밖
  4.9% 대 ÷매출 64.2% → 활동 동인 취득원가 · 설비계수. 탄력성 구간이 넓어(5쌍) 성격은 사전(변동)을 따랐고 강도는 「유추」다 /
  소프트웨어 — 매출원가(호스팅 · 지원 인력) ÷ 사용자 수와 ÷ 매출을 견준다 / 유통 — 매입원가 ÷ 매출(매출총이익률)과 점포비 ÷ 매장 수를 가른다
- **운영 동종과 견준다.** E 의 계수 · 비율을 C2 의 운영 지표(`관측.운영동종`)와 대 보고, 범위 밖이면 그 사실과 까닭을 근거에 적는다.
  값을 동종으로 바꾸지 않는다
- **판은 셋이다** — v0(멈춤 앞, 본선) → v1(워밍 창의 F · B2 · C2 반영) → 확정(값 확정 뒤). 전제가 바뀌면 `정정[]` 에 남기고 통지 정정.
  **v0 는 도구가 짓는다**(2026-10-18 S10-04) — `python 스크립트/동인지도짓기.py 가정.json` 이 가정 `구조`(선택) · E 동인진단(근거 · 강도 · 판단칸) ·
  F 투자능력 · 합류 매출구분판정에서 노드 열셋을 짓는다(깊이 등급 2 · 3 의 정본 경로 — 1등급은 본선이 그 초안 위에서 고친다). 구조가 E 초안과 다르면 그 노드는
  「추정」과 「본선이 고른 까닭을 적는다」로 남고, 성격확정은 비워 둔다(사람이 적는다 — ㊶ 경보). `--덮기` 는 정정 · 멈춤 · 같은 선택의 성격확정을 잇는다.
  **가정 파일을 짓기 전에도 짓는다**(S10R1-N6) — `python 스크립트/동인지도짓기.py --원천폴더 _raw` 는 E `구조초안` · 합류 `모델구분` 으로 구조를 세워 짓고 지도 머리
  `가정없이` 에 그 사실을 적는다. 가정을 지은 뒤 `가정.json --덮기` 로 다시 짓는다
- 파일 꼴은 `가정_스키마.md` 「갈래 산출물 — 동인원천 · 동인진단 · 동인지도 · 투자능력」 절

- **동인 그래프 — 지도의 선택이 엔진 안에서 잇는 줄을 구조에서 기계가 파생한다**(2026-10-23 · 연구/동인연동_업그레이드_연구.md P1). `python 스크립트/동인그래프.py 가정.json` → `_raw/동인그래프.json`. 노드 = 가정 번호(`A-273`) · 엔진 줄(`4.Sales:54`) · 거시(물가 · 임금 · 환율), 엣지 = 구조 선택지 하나(열여섯 종류 — 능력 × 가동률 × 수율 → Q · 저량 굴림 · 단가 연동 · 수렴 · 환율 · 매출액비율 · 물량단위원가 · 설비계수 · 지표계수 · 물가연동 · 인원 → 급여 → 성과급 · 유지 CAPEX 규칙 · Sales-to-Capital · 프로젝트 → 빈티지 · 회전일수 · 법인세). 노드마다 단위 종류(회차 스캐폴드 12번 → 키트 이름표)와 기준 시나리오 값이 붙는다. **단위 검사**는 율 · 비율 · 증가율 칸의 수준 값(|값| > 1.5 — 상승률을 수준 칸에 적은 거시 배선 사고와 같은 종류) · 일수 · 연수 · 탄력성 밖 · 수준지수 · 가격지수가 읽는 칸이 빈 것(경보), 물량을 읽는 구분의 판매량단위 · 저량단위 미기재 · 한 라인을 나누는 두 구분의 단위 불일치(참고)를 낸다. **전파**는 `시나리오이야기.<쪽>.driver` 마다 엣지를 따라 닿는 노드와 지나는 엣지의 손잡이를 내고, 주당가치에 닿지 않는 축(대조 줄)과 그래프에 없는 축은 경보, 갈렸는데 driver · 딸린행 선언에 없는 경로상 손잡이는 참고다(갈림의 판정은 ㉕ · ㊻ 이 한다 — 그래프는 「그 칸을 지난다」만 말한다). **전파를 시트로도 낸다**(2026-10-25 M1 — `닿는시트` · `손잡이시트` — 매출 · 원가 · 판관 · 인건비 · CAPEX · 운전자본 · 세금). 그 시트가 세 시나리오에서 실제로 움직였나 · 시나리오 규칙의 범용 표가 따라가라는 시트가 닿나 · 안 움직이면 까닭(`그대로[]`)이 적혔나는 `python 스크립트/시나리오전파.py 가정.json` → `_raw/시나리오전파.json`(형식 「시나리오전파/1」)이 보고 자체검사 52 가 같은 셈으로 운다(경보 = 까닭 없는 안 움직이는 줄 · 그대로 선언과 값의 어긋남 / 참고 = 딸린행 후보 — 값은 내지 않는다). **설명 체인**은 가정 칸마다 「이름 값 → [첫 엣지] 다음 줄 → … → 주당가치(엣지 n개 경유)」 한 줄이고 이 구조가 안 읽는 칸(「읽힘 False」)을 요약에 센다 — 멈춤 통지 · 변수 카드의 재료다. 거친바퀴.json 이 곁에 있으면 칸의 민감도를 붙인다. 값을 바꾸지 않고 엔진 산식을 고치지 않는다 · 파일이 없으면 종전과 같다(신호파일 목록 · 자체검사 51)

### 연결 검사 — ㊶~㊿ (2026-10-16 번호 확정 · ㊾ ㊿ 2026-10-17 S9)

자체검사의 기호는 ㊵ 까지 쓰였다. 동인 지도가 선 뒤 **매출 · 비용 · 투자가 같은 칸을 같은 뜻으로 읽는지** 보는 검사를 이어 붙인다.
검토 번호는 R-155~R-164(⑳ 교차 보유는 R-165 — S10-14 · ⑮ 잔여 기간 연환산비는 R-166 — S10R1-N1). **15번에는 이 번호의 줄이 없다**(2026-10-18 S10-02 · S10-17) — 자체검사 경보로 서고
`검토의견.R-n` 으로 닫으며, 닫히지 않은 경보와 15번으로 넘긴 판정은 넘긴 몫 장부(`python 스크립트/넘긴몫.py 가정.json` → `_raw/넘긴몫.json`)가 세어
납품관문 · 8단계가 미결 0(또는 사유)을 요구한다. **번호와 뜻은 여기가 정본이다.** 기호마다 맡은 검증 갈래는 `.claude/agents/검증.md` 「누가 무엇을 보나」 표다.
**재료가 없거나 노드가 「해당 없음」이면 검사는 조용히 건너뛴다** — 경보가 아니라 「해당 없음 — 까닭」 목록 한 줄이다.

| 기호 | 검토 | 이름 | 무엇을 잡나 | 건너뛰는 경우 |
|---|---|---|---|---|
| ㊶ | R-155 | 동인 지도 완결성 | 원가 · 판관 · 연구개발 · 인건비 · 유지 CAPEX · 성장 CAPEX · 감가상각 · 운전자본 · 법인세 노드에 선택 · 근거 딱지 · 근거 강도가 있나, 지도와 `구조` 의 선택이 같은가. 빈 노드 = 오류(「해당 없음」 + 까닭은 빈 노드가 아니다) | v12 에서 옮긴 옛 회차(`이전` 블록) · 갈래 산출물이 없는 판(예시 · 시험)은 목록 한 줄. **E(동인진단)가 돈 회차인데 지도가 없으면 경보**(`동인지도짓기.py` 로 v0 — S10-04) |
| ㊷ | R-156 | 능력–투자 값 짝 | 라인(능력 단위 — 생산설비 · 매장 · 서버 · 좌석)마다 시나리오별 단위 투자비 = (프로젝트 합 + 기집행 표 1600 + j) ÷ 능력 증분을 같은 회사 라인끼리 · F 실측의 명시 대응(`단위능력당투자비[].라인` · `값짝[].능력단위` = 라인 이름)과 견준다(허용 폭 선언 — 기본 ±30%). 능력만 늘고 투자가 없거나 그 반대 · **시점**(첫 투자 열 + 리드타임보다 능력이 먼저 서거나 마지막 투자 + 리드타임 + 2년 안에 안 선다) · 새 시설의 리드타임 0(근거 없음) · **건설중인자산**(Σ 기집행 > 기준일 잔액 + 최근 편입 · 마지막 예측 열 잔액 · 대체 = 아니오로 남는 기준일 잔액) · **저량 구분**(유입이 느는데 투자가 묶이지 않음)이면 경보 | 능력 · 저량 구분이 없고 건설중인자산도 없음 |
| ㊸ | R-157 | 단위 원가 경로 | 물량(4번 191 — 실적 열이 서지 않으면 판매량을 공시한 수준 경로 구분의 1s1) 한 단위당 **현금 영업비용(매출원가 + 판관비 − 상각)**의 예측 경로가 실적 추세 밖으로 꺾이는 해 | 물량 줄이 없음(능력 경로의 실적 재구성 · 사업지표는 엔진 칸이 없다) |
| ㊹ | R-158 | 자본생산성 · 재투자 | 매출 ÷ (8번 21 유형 + 28 무형) · CAPEX(8번 31 — 현금 유형 + 무형 취득, 사업결합 · 사용권 뺌) ÷ 매출의 예측 경로가 실적 범위(워크북 실적 열 + 동인원천 여러 해 현금 CAPEX)를 벗어남 · **증분 Sales-to-Capital**(예측 Δ매출 ÷ Δ유형자산)이 실적 3년 구간 최대를 넘음(성장이 공짜) · **펀더멘털 성장**(평균 재투자율 × ROIC 보다 NOPLAT 이 3%p 넘게 빨리 큼) | 실적 열 둘 미만 |
| ㊺ | R-159 | 운전자본 시나리오 연동 | 세 시나리오 · 전 열이 한 값일 때 — A3 국면이 사이클이면 그것만으로 경보 · 근거가 한 분기 연환산 · 엔진 자의 실적 범위 밖 · 정점 국면(반기 열 포함) 값과 같음도 경보. 사이클이 아니면 목록(몇 개년 범위 근거). 178 · 182 · 186 과 기타 = 사용이면 190(선수금 · 계약부채 · 미지급 비용)을 본다. 범위는 E 판단 칸(엔진자) · 같은 자의 A3 실적 · 엔진 9번 실적 열(코드가 정본 — S6-04) | 그 계정이 없는 노드(재고 없음 등) · 기타 = 미사용의 190 |
| ㊻ | R-160 | 동인 ↔ 시나리오 driver | 시나리오가 Q 를 밀면 Q 를 읽는 노드(물량단위원가 · 연동기준 = 판매량 · 지표계수(구분) · 물량연동 인원 · 판매량연동 유지 CAPEX)가 그 노드가 읽는 Q 와 함께 움직였나 — ㉕ 의 확장 | Q 를 읽는 노드가 없음 |
| ㊼ | R-161 | 운영 동종 띠 | 매출총이익률 · 판관비율 · 매출 대비 CAPEX · 회전일수 · 정상 영업이익률의 **첫 예측 해 · 마지막 예측 해 · 영구기간 열**을 운영 동종 범위와 대조 — ⑥ 의 확장. 단일 표시 회사(영업수익 · 영업비용)는 매출총이익률을 건너뛰고 판관비율(= 영업비용 ÷ 매출)로 견준다 | `관측.운영동종` 없음 · 동종에 그 지표 없음 |
| ㊽ | R-162 | 문서–코드 키 이름 | 키트 문서에 v13 에서 없어진 키(`스크립트/엔진/스키마.py` 의 없어진 키 표)가 키 꼴로 남았나 — 가정이 아니라 키트를 보는 점검(`좌표점검.py` 와 같은 자리) | — |
| ㊾ | R-163 | 보조 시나리오 정합 | 보조마다 영구가치 비중 문턱 · 영구기간 영업이익률 대 종착 마진(5%p) · 마지막 해 마진 대 관측 최저 · 덧이 민 이야기 묶음 수(셋 넘으면) · 적은 방향(하방 · 상방)과 주당가치 차의 부호(보조 규칙 · S9-09) | 보조 시나리오 없음 |
| ㊿ | R-164 | 관측 밖 근거 · 3P 초안 · 우위 소멸 | driver(없으면 실제로 갈린 줄)의 비관 · 낙관 값이 거친 바퀴와 같은 자의 관측 범위 **∪ 운영 동종 범위** 밖인데 근거가 외부 제약 항목(`제약.원가[]` — 적용행 · 이름 · 조문)을 가리키지 않음(범위 끝에서 허용폭 — `거친바퀴.범위끝허용`: 범위 폭의 5% · 표시 4자리 한 단위(소수 눈금만 — 연도 · 연수 · 개월 같은 정수 눈금은 폭 5% 만, S10R2-N1) 가운데 큰 쪽 — 안은 끝의 탐색 · 목록. 원가율 줄은 끝에서의 차를 영업이익률 대비 %p 로 적는다 — S10R1-N4 · 213 은 ⑥ 종착 · ㊼ 운영 동종이 본다 — S10-11) · 사람의 3P 판정이 도구 초안(Possible = 산술 · Plausible = 관측 안이거나 제약 근거 · Probable = 기준 · **잰 driver 가 없으면 「판정 불가」** — S9R1-N4)보다 높음 · 비관의 RONIC 이 기준과 같고 영구 WACC 보다 높은데 비관 이야기가 우위가 깨지는 이야기(S9-08) | 관측 범위 재료 없음 |

**51(R-167 · 2026-10-21) 기저율 · 이례 신호**는 연결 검사가 아니라 갈래 산출물의 신호 읽기다 — 「기저율 · 이례 신호 규칙」 절이 정본이다.

**52(2026-10-25 M1) 시나리오 전파**는 driver(와 딸린행)가 동인 그래프로 닿는 줄이 세 시나리오에서 움직이나 · 시나리오 규칙의 범용 표가 따라가라는 줄이 닿나 · 안 움직이면
`시나리오이야기.<쪽>.그대로[]` 까닭을 적었나를 본다(`시나리오전파.짓기` 와 같은 셈 · 움직임 문턱 0.1% · 까닭 10자 — 「시나리오 규칙」 「안 움직이는 줄도 갈라 적는다」 가 정본).
경보 = 까닭 없는 안 움직이는 줄 · 그대로 선언과 값의 어긋남, 참고 = 딸린행 후보(값은 사람이 고른다). **검토 의견으로 닫지 않는다** — 까닭을 적거나 축에 잇는다.
㉕(실제로 갈린 묶음과 선언) · ㊻(Q 를 읽는 노드)와 겹치지 않는다 — 이 검사는 「안 움직인 줄의 까닭」 을 본다. 맡은 검증 갈래는 **V4 동인지도검증**(`.claude/agents/검증.md`
「누가 무엇을 보나」 52 행 · V4 문서의 맡은 기호). `_raw/시나리오전파.json` 은 신호 꼴 목록을 갖지만 **신호 단계(`신호단계.json`)에는 넣지 않는다** — 52 가 엔진 세 시나리오
값으로 직접 세므로 51 이 그 파일을 또 읽으면 같은 경보가 두 번 선다.

**닫힘 검사(2026-10-23 — 연구 P5 · `닫힘검사.py` → `_raw/닫힘검사.json`)**는 연결 검사 사이의 **항등식**을 본다 — ① 성장 출처 ↔ 반응(비관 · 낙관의 Δln 매출을 물량(4번 191)과 가격으로 갈라, 가격 주도인데 CAPEX ÷ 매출이 움직였거나 물량 주도인데 영업이익률이 그대로면 참고 — Mauboussin · Rappaport 의 factor 층) ② 효율 성장(NOPLAT 성장 − 재투자율 × ROIC 의 나머지를 마진 · 회전 개선으로 분해 — 다모다란 [[1권 p.188~189]] · 출처 불명이면 참고) ③ 역사 밴드(매출원가율 · 판관비율 · 상각 ÷ 매출 · 순운전자본 ÷ 매출이 회사 실적 ±15% 밖 참고 · ±50% 밖 경보 — ㊹ · ㊼ 이 안 보는 비율만) ④ 단위(동인 그래프의 단위 검사) ⑤ **master check**(이 도구 + 신호 파일 경보 합 = 0 이면 「닫힘」 — ICAEW #17 의 한 셀. 15번 판정 · 자체검사 · 모순 장부를 대신하지 않는다) ⑥ 격자 검산(14번 표 Ⅰ · Ⅱ 의 가운데 칸 = 모델 주당가치 — 다르면 경보) ⑦ 재료 신선도(가정보다 오래된 `_raw` 재료 · 평가기준일 180일 뒤 조회 — 참고). 값을 바꾸지 않고 오류를 내지 않는다. 신호파일 목록에 들어 51 이 읽는다.

**원형 판정(2026-10-23 — 연구 P3 · `원형판정.py` · `원형.json`)** — 회사 유형 판정(이 절 첫 조항)을 도구가 거든다. 원형 열둘(설비 집약 제조 · 조립 제조 · 경공업 · 소비재 · 소프트웨어 · 구독 · 플랫폼 · 중개 · 유통 · 소매 · 인력 서비스 · 수주 · 바이오 · 숙박 · 운송 · 클라우드)은 **값이 아니라 배선 묶음**(구조 선택지 + KPI 자리(SASB 코드 · 10-K 관행 · 사업보고서 표 이름) + 2차 연동 기본 + 출발 템플릿)이고, 원천 13번의 재무 지문 여섯(유형자산 ÷ 매출 · 상각 ÷ 매출 · 매출원가율 · 재고 · 채권 · 매입채무 일수)으로 후보 2~3을 세운다. **업종(KSIC · SIC) ↔ 원형 대응표는 두지 않는다**(복합 기업이 틀린다 — 범용). 지문 범위는 판단 초안(「추정」)이다. 고르는 것은 사람이고 부문마다 판정한다. 라이프사이클(젊음 · 성숙 · 쇠퇴 · 사이클)은 원형과 직교하는 보정 한 겹이다.

**변수 카드(2026-10-23 — 연구 P6 · `변수카드.py` → `_raw/변수카드.json` · `.md`)** — 가정 칸마다 카드 한 장: 값 · 출처 딱지 · 기준일 · 근거 강도 · 동인 그래프의 엣지 길(첫 엣지 → … → 주당가치 · 홉) · 민감도 · 문항 · 정보가치 · 지속성 형태 · 같은 집단 백분위 · 사전 제안(계수사전 · 수축 — 적용값 · 범위 · w) · 원형 KPI 자리. **한 줄 = 값 + 출처 + 날짜가 한 몸**(출처가 비면 「출처 없음」을 그대로 찍는다)이고 워크북 17번의 설명 셀이 이 한 줄에서 나온다. 갈렸거나 민감도 ±5% 넘는 칸에 출처 딱지가 없으면 「근거 없는 축」 참고.

검증 갈래는 V3 다. 경보만 내고 오류를 내지 않는다.

**검사가 「이 동인이 맞는가」를 대신 답하지 않는다.** ㉔ · ㉖ · ㊵ 은 고른 뒤의 사후 경보이고, 고르는 근거는 E 의 판정표다.
연결 검사는 그 둘 사이 — 고른 동인이 모형 안에서 끝까지 이어졌는지를 본다.

## 장별 입력 규칙 — 비용·투자·운전자본·세금

- **영업수익·영업비용 단일 표시 회사(국내 게임·플랫폼·서비스사)는 매출원가 줄을 만들지 않는다.** (2026-09-13, 펄어비스)
  손익계산서가 「영업수익 − 영업비용」 한 줄이면 13번 63행(매출원가)은 **비워 두고** 65행(판관비)에 영업비용 총액을 둔다.
  **`dart_TotalSGA` 가 이런 회사에서는 영업비용 총액이다** — 판관비로 읽고 원가를 따로 찾으면 이중으로 뺀다.
  비용의 성격별 분류 주석은 **6번(판관) 원가 줄에 배치한다** — `구조.원가줄[]` 에 5번(1~4) 줄을 선언하지 않고, 경상개발비는
  원가 줄 5(연구개발 — 6번 12행 · 매출액비율이면 비율 가정 112), 마케팅·지급수수료(플랫폼·결제 수수료처럼 매출에 비례하는 것)는
  원가 줄 6(6번 14행 · 116), 나머지 기타 고정비는 원가 줄 7(6번 15행 · 120)에 둔다. 인건비는 `구조.인건비`(7번 Payroll), 상각은 8번이 따로 붙인다.
  이런 회사에서 **15번 검증의 C-14(매출원가 미산출 기간 수)·R-19(경상연구개발비 ÷ 매출 30% 이하)는 구조적으로 통과하지 못한다** — 매출원가 줄을
  「미사용」으로 선언하고 사유 칸에 「영업비용 단일 표시 · 개발사」를 적어 닫는다. 억지로 원가를 만들어 검증행을 맞추지 않는다.

### 매출원가·판관비 규칙

- **관측 판관비율에는 그 판관비의 감가상각이 들어 있다 (2026-09-08 신설, TSLA 실측).**
  판관 원가 줄(5~7)의 비율(매출액비율이면 12번 112·116·120)은 **감가상각을 뺀** 값이어야 한다 — 판관 몫 감가상각은 8. CapEx 가
  172행 배분율로 따로 붙이기 때문이다. 공시 R&D·SG&A 를 그대로 넣으면 **상각이 두 번 실린다.**
  매출원가 쪽(63행 상각 포함 여부)만 경고하던 자리의 판관 판이다. 실측: 판관 감가상각
  1,077(매출의 2.13%)을 안 빼자 마지막 해 영업이익률이 8.87% 대신 1.60% 로 나왔고
  주당가치가 4.6달러 갈렸다. 부문 주석의 「매출원가에 포함된 감가상각」 각주에서
  판관 몫(총 상각 − 원가 몫)을 역산해 빼고, 배분 방식을 근거 칸에 적는다.
  각주가 없으면 E(동인진단)가 상각을 기능별 노드에 금액 비례로 나눠 뺀 범위를 내고 그 몫을 판단 칸 168 에 적는다(2026-10-17 S3R1-N1 — 추정).
  **같은 자리에 인건비도 들어 있다** — 기능별 총액으로 원가 줄을 세웠으면 `구조.인건비.산정방식 = 미분리`, 인원 × 단가로 세우려면 원가 줄에서
  인건비 추정분을 뺀다. 둘을 같이 쓰면 인건비가 두 번 실린다(SaaS · 플랫폼처럼 인건비가 영업비용의 절반 안팎인 회사는 첫 예측 열부터
  마진이 수십 %p 빠진다). 자체검사 ㉔ ②-2 가 오류로 잡는다

- 비용은 매출원가와 판매비와관리비로 나누고, 각각을 성격별로 가른다.
  매출원가는 여섯 — 재료비·외주가공비·동력비·기타 제조경비·노무비·감가상각비.
  판매비와관리비는 다섯 — 연구개발비·판촉물류비·고정경비·인건비·감가상각비.
  붙이는 것이 다르면 줄을 나눈다
- 분류의 출처는 주석 두 개다. 「비용의 성격별 분류」와 「판매비와관리비」
- **성격별 합계에서 판매비와관리비를 빼면 매출원가가 되는지 검산해 보고한다.**
  안 맞으면 표를 잘못 읽은 것이다
- **매출에 원가율을 곱해 끝내지 않는다. 성격별로 쌓는다.**
  5번 COGS 는 **원가 줄 1~4(`구조.원가줄[]` — 5번 10 · 13 · 14 · 15행) · 노무비(5번 11행 ← 7번 Payroll 인원×단가) ·
  감가상각(5번 12행 ← 8번 CapEx)** 으로 쌓는다. 원가 줄을 매출액비율로 걸면 비율 가정은 80 · 84 · 88 · 92 다.
  6번 SG&A 도 원가 줄 5~7(6번 12 · 14 · 15행 — 기본 이름은 연구개발 · 판촉물류 · 수수료와 기타, 비율 가정 112 · 116 · 120) ·
  인건비(6번 10 · 11행) · 상각(6번 13행)으로 갈린다. 줄마다 `산식` · `연동기준` · `가격지수` · `보조산식` 을 따로 고른다.
  **원가 줄 하나에 전체 원가율을 넣어도 합계는 맞는다** — 그래서 아무도 안 묻는다.
  실측(v12 판): **세 회차(SGC·씨젠·한화오션) 전부 92행(지금의 원가 줄 4 의 비율) 한 칸으로 세우고 있었다.** 검사가 없어
  세 번 다 지나갔다. 한 칸으로 뭉개면 잃는 것이 셋이다.
    ① **시나리오 축을 못 가른다** — 환율은 재료비에, 외주단가는 외주비에, 임금은 인건비에
       붙는데 한 칸에 있으면 나눌 수가 없다
    ② **감가상각이 8번 CapEx 에서 오는데 이중 계상될 수 있다**
    ③ **인건비가 인원×단가로 안 서서** 「매출은 주는데 인원은 는다」 같은 모순을 못 본다
       (한화오션에서 실제로 그랬다)
  **재료는 「비용의 성격별 분류」 주석에 있다** — 원재료매입·종업원급여·감가상각비·
  외주가공비·기타로 나와 있고, 원가와 판관비의 합과 맞는다. 그 비율로 쪼갠다.
  한 줄로 충분한 회사면 **그렇게 정했다고 근거 칸에 적는다.** 자체검사 ㉔ 이 본다.

  **쌓는 축은 「재료·노무·경비」가 아니라 「이 회사의 원가를 미는 것이 무엇인가」다.**
  제조업이 그렇게 갈릴 뿐이고, 원가 줄 일곱은 **칸이지 이름이 아니다**(이름은 `구조.원가줄[].이름` 이 정한다).
  소프트웨어·플랫폼 회사는 성격별 주석이 재료비로 안 나온다 — 그런 회사의 원가 드라이버는
  **인력(인원×단가) · 클라우드·호스팅(트래픽·사용량) · 결제·정산 수수료(거래액) ·
  콘텐츠·라이선스(사용량 또는 정액)** 쪽이다. 유통·물류면 **매입원가(판매량) · 운송비(중량·거리) ·
  임차·창고(면적)**, 바이오면 **원료·소모품 · 임상 외주(CRO) · 인력**이다.
  **가르는 물음은 하나다 — 「이 칸을 미는 것이 매출인가, 물량인가, 단가인가, 인원인가」.**
  같은 것이 미는 비용은 한 칸에 묶고, **다른 것이 미는 비용은 갈라 놓는다.** 그래야
  시나리오 축이 그 칸에 붙는다. 갈래 수를 채우는 것이 목적이 아니다.
  **드라이버를 못 찾으면 뭉쳐 두고 「무엇이 미는지 못 찾았다」고 적는다** — 아는 척하지
  않는다. 다만 **인력이 원가의 큰 몫인 회사(소프트웨어·서비스·조선·건설)는 `구조.인건비.산정방식 = 인원` 으로
  7번 Payroll 을 세운다**(`미분리` 로 두지 않는다). 그 회사는 인원이 곧 능력이라 인원 없이는 아무것도 안 물린다.
- **매출을 쪼개 세웠으면 아래 시트가 그것을 따라가는지 본다 — 안 따라가면 쪼갠 값이 없다.**
  매출이 늘어도 **무엇 때문에 늘었는지**에 따라 아래가 달리 움직여야 한다.
  물량이 늘어서면 원가·인원·설비가 **같이** 늘고, 단가가 올라서면 **그대로**고 마진이 좋아진다.
  **감사해 보니 구멍이 둘이었다(v12 판)** — 인원(126)과 유지 CapEx(148)가 **아무것도 안 따라가고**
  사람이 열마다 손으로 넣는 자리였다. 그래서 「매출은 주는데 인원이 는다」가 통과했다.
  **v13 은 그 연결을 줄마다 고른다** — 옛 볼륨 스위치 넷과 탄성 둘은 걷혔다(`스크립트/엔진/스키마.py` 의 없어진 키 표).
    · 원가 줄 — `구조.원가줄[].연동기준 = 판매량`(불변가격 매출액 4번 92 × 비율) 또는
      `산식 = 물량단위원가`(단위원가 A-7k5 · 7k2 × 전사 판매량 지수 4번 191) 또는
      `산식 = 지표계수` + `지표`(S3 지표연동 — 지표 계수 A-7k8 × 지표 × 기간: 구분 = 그 매출 구분의 판매량 4번 1s1(`지표구분`) · 인원 = 7번 평균 인원 ·
      순장부 = 8번 기초 유형자산). 매장 · 사용자 · 거래액이 미는 비용은 그 지표를 매출 구분 Q 로 세운 뒤 지표계수(구분)로 건다 — 191 은 원가가중으로
      섞은 전사 지수라 다구분 회사에서 「매장 비용은 편의점 구분의 매장 수에만」을 담지 못한다
    · 인원 — `구조.인건비.인원경로 = 물량연동`: 기말 인원 = 실적 마지막 인원 × 인원 가중 판매량 지수(4번 193 · 194)^A-521(인원의 물량 탄력성)
    · 유지 CAPEX — `구조.투자.유지규칙` 넷: 직접(148) · 취득원가비율(기준 자산군 기초 취득원가 × A-850) ·
      상각연동(유지 CAPEX = 감가상각비) · 판매량연동(A-854 × (4번 191 ÷ A-855)^A-858)
  기본값(원가 줄 `매출액` · 인원 `증가율` · 유지 `직접`)이면 아무것도 물량을 따라가지 않는다 — 고른 것인지 안 고른 것인지를 근거에 적는다.
  **인원은 기말 저량**이라 길이를 안 곱하고 **CapEx 는 흐름**이라 연환산 금액에 기간(년)을 곱한다.
  엔진과 워크북은 같은 `구조` 에서 같은 줄을 짓고 대조가 0곳을 본다. v12 에서 「물량」 기저가 스캐폴드에 미배선이라
  `#N/A` 를 내던 문제(HWO-48 이 「매출」 모드만 배선했다)는 v13 에서 줄을 구조가 정하면서 없어졌다.
  **잘 배선된 시트는 이미 있다** — 운전자본은 매출채권=매출·재고·매입채무=**원가**라
  원가가 물량을 타면 자동으로 따라오고, 세액공제는 CapEx 를 탄다. 손댈 데가 없었다.
  자체검사 ㉖ 이 **함축 탄성을 실측으로 재서** 한자리에 보여준다 — 매출이 10% 늘 때
  무엇이 몇 % 느는지. **0 이나 1.0 에 딱 붙어 있으면 대개 「정한 것」이 아니라 「안 정한 것」**이다.
  **비율을 일부러 걸어 움직인 것은 묻지 않는다** — 그때는 탄성이 1 에서 벗어나는 것이 의도다.
- **판관비도 같은 자로 쪼갠다. 그리고 「고정이냐 매출 연동이냐」를 반드시 정한다.**
  6번 SG&A 는 인건비(7번 Payroll — 판매관리 배분 142행 · 연구개발 배분 138행) · 상각(8번 CapEx) · 연구개발(원가 줄 5) ·
  **매출·거래 연동분(원가 줄 6)** · **고정·물가분(원가 줄 7)** 으로 갈린다.
  **원가 줄마다 산식을 고른다** — `구조.원가줄[k].산식 = 매출액비율` 이면 **매출에 정비례**하고(비율 가정 112 · 116 · 120),
  `물가연동` 이면 **기준 금액(A-7k5 — 직전 회계연도 금액, 수준 조정 A-7k3)을 수준지수로 민다** — 기본은 소비자물가(106)이고,
  인력 비용을 품은 줄은 `수준지수 = 인력`((1 + 임금상승률 504)(1 + 인원 증가율 501)) · `임금`(504), 추세가 물가보다 빠른 고정비 줄은 `자체`(그 줄의 수준
  변동률 7k2)다(2026-10-17 S4-08 · S3R2-N3). 영구기간 열은 소비자물가 106 · 임금 · 인력 504(인원은 평평) · 자체 g.
  (v12 에서 이 갈림은 판관 경로 스위치의 비율형 · 물가형이었다. 옮긴 파일의 줄은 `옛식 = 예` 로 옛 식 그대로 돈다)
  **판관비를 전부 매출액비율 한 줄에 넣으면 영업레버리지가 0 이 된다** — 비관에서 매출이
  15% 빠지면 관리비도 임차료도 광고비도 정확히 15% 준다. 실제로는 안 줄어든다.
  그러면 **비관이 실제보다 덜 나쁘게, 낙관이 덜 좋게** 나온다.
  실측(v12 판): **세 회차 전부 판관비 100%를 120행에 비율형으로** 넣고 있었다. 한화오션을
  갈랐더니 비관 16,003 → 13,549 · 낙관 114,754 → 120,834원. 자체검사 ㉔ 가 본다.
  **재료는 성격별 주석이 아니라 「판매비와관리비」 주석이다.** 성격별(비용의 성격별 분류)은
  원가와 판관을 **합쳐서** 준다 — 그것을 비율로 나누면 판관비를 못 가른다.
  실측(한화오션): 성격별을 원가몫으로 비례배분했더니 판관비 4.61% 중 **3.88%p 가 내역 미상**
  이었다. 판관비 주석을 받으니 **원 단위까지 맞았고**, 그 김에 **연구개발비가 0 이 아니라
  0.68%(경상개발비)** 였음이 드러났다 — 성격별에 없다고 0 으로 단정한 것이 틀렸다.
  **주석 하나만 보고 「없다」고 적지 않는다.**
- **연간과 반기를 섞어 배수를 계산하지 않는다.** 같은 길이의 기간끼리만 견준다
- **인건비에 무엇까지 넣었는지 밝힌다.** 급여만인지 퇴직급여·복리후생비까지인지.
  **13번 531 은 7번이 세우는 인건비 총액이다(2026-10-17 S4-01)** — 성격별 표의 인건비성 줄(급여 · 퇴직급여 · 복리후생 · 주식보상)의 합이고,
  540(복리후생) · 546(주식보상)은 그 안의 내역이다. 엔진이 급여 = 531 − 성과급 − 퇴직 538 · 539 − 복리후생 540 으로 떼므로, 복리후생 · 주식보상 줄이 따로 있는
  서식(플랫폼 · 유통 · 게임 · 서비스에 흔하다)에서 531 에 그 줄을 빼고 부으면 복리후생이 사라지고 주식보상은 원가 줄 나머지와 인건비에 두 번 실린다.
  A3 가 531 을 그 합으로 붓고 원가 줄 나머지(57k)에서 인건비성 줄을 모두 뺀다. 주식보상은 인원 × 1인당 급여(503) 쪽에 든다 — FCFF 에 가산하지 않는다.
  자체검사 ㉔ ②-3 이 실적 급여가 0 이하면 오류, 성격별 인건비성 줄 합과 531 이 2% 넘게 다르면 경보
- **항목마다 변동요인을 정하고 그 근거를 적는다.**
  변동비라고 해서 자동으로 매출에 붙이지 않는다.
  동력비는 가동시간과 요금 단가, 재료비는 물량과 매입 단가가 변동요인이다
- **판정은 변동·고정 둘이 아니라 다섯으로 한다.**
  변동·고정·준변동·분리 필요·판정 보류. 모르는 것은 판정 보류로 남긴다
- **변동·고정 판정은 사람이 한다. 도구는 재서 초안을 낸다**(2026-10-17 S4-C9 — S3 에서 「도구가 재고 사람이 확정한다」로 고친 문장이 사람 확정을 강제하지
  않아 저자 조문으로 되돌리고 절차를 붙였다). E(`동인진단.py`)가 노드마다 성격 사전(줄 이름의 성격)과 활동 동인 대비 탄력성(신뢰구간)으로 다섯 가운데 하나의
  **초안**(`항목[].판정.성격판정` — `확정: 초안 — 사람 확정 전`)과 산식 · 판단 칸 범위를 내고, `성격확인` 목록(사전과 갈린 노드 · 분리 필요 · 판정 보류 · 근거 추정을 앞에)을
  낸다. 본선은 그 목록을 **멈춤 통지 맨 앞**에 싣고, 사람이 보고 확정하면 동인 지도 원가 노드에 `성격확정` {누가: 사람, 시각, 방식: 답 · 통지무응답}을 남긴다.
  **사전과 갈린 · 분리 필요 · 근거 추정 노드는 답으로만 확정한다.** 에이전트가 초안을 그대로 옮기면 ㊶ 이 경보로 잡는다(R-155). 자료가 사전을 뒤집으면 그 까닭이
  판정 문장에 남는다
- **조업도 대용치로 매출을 쓰지 않는다.** 물량 · 설비 · 인원 · 매장 같은 물리 동인이 있으면 그것을 활동 동인으로 먼저 본다(E 는 물리 동인이 매출과
  표본 밖 상대 20% 안이면 물리 동인을 고른다). 물리 동인이 없어 매출을 쓸 때는 그 사실과 매출에 섞인 단가 몫을 적는다
- **물량 시계열이 없어 매출을 쓸 수밖에 없을 때는, 매출에 섞인 단가 몫을 지수로 되빼서 붙인다.**
- **변동비는 비율에 단가 차이를 얹고, 고정성 경비는 물가로 민다.**
  재료비·외주·전력은 매출 × 비율에 「그 항목의 단가 ÷ 판매단가」 누적 지수를 곱한다
  (`구조.원가줄[k].산식 = 매출액비율` + `가격지수` — 원재료 · 공공요금 · 소비자물가가 5번 27 · 28 · 29행, 변동률 가정 98 · 102 · 106).
  재료비는 원재료 매입단가, 전력은 전력요금, 외주가공은 일반 물가를 쓴다. 외주에 전용 단가가 없어서다.
  **이 지수는 상대 지수다 — 「그 항목 단가 ÷ 판매단가」이지 물가가 아니다.** 판매단가만큼
  원가 단가도 오르면 지수는 1 로 평평한 것이 맞다. **여기에 절대 물가(CPI)를 넣는 것이
  세 번 난 사고다**(아래 「비율 행에 지수를 또 걸지 않는다 — 되풀이 3회」). 상대 단가
  시계열이 없으면 **지수를 0 으로 두고 비율 자체를 움직인다** — 두 조문은 그렇게 만난다.
  기타 제조경비·지급수수료는 전기 값에 물가상승률을 곱한다(`산식 = 물가연동`).
  매입단가·전력요금 시계열을 못 받았으면 비워 두고 그 사실을 적는다. 비면 0으로 읽혀 종전 비율 모델과 같다
- **누적 지수의 시작점과 비율의 기준 시점을 같은 자리에 둔다.**
  첫 예측 열의 지수를 1로 두면 그 열의 비율이 곧 기준점이 된다.
  비율을 그 전 기간의 관측치에서 가져왔다면 그 사이의 단가 괴리가 어디에도 안 잡힌다.
  비율을 첫 예측 열 직전의 관측치로 잡는다. 지수 시작점을 옮기려면 그 구간의 단가 실측 분해가 필요한데 공시에 없다
- **비율은 첫 예측 열 직전의 관측치에서 시작해 마지막 예측 열의 시나리오별 목표에 닿게 한다.**
  **다만 곧게 밀지 않는다.** 사이클을 타는 회사면 꺾이는 시점을 하나 정하고 그 뒤로는 되돌아오게 한 뒤
  그 시점의 근거를 적는다. 곧게 밀면 **예측기간이 사이클의 한쪽 끝에서 끝나고 그 상태가 영구가치 바로 앞에 놓인다.**
  예측기간 규칙이 매출에 대해 요구하는 것과 같은 것을 비율에도 한다
  목표는 관측에서 고른다 — 비관은 하강 국면의 관측치, 기준은 사이클 매출가중평균, 낙관은 출발점 유지.
  앞쪽 끝은 실적과 이어지라고, 뒤쪽 끝은 정점 왜곡을 풀라고 잡는 것이라 둘이 부딪히지 않는다.
  영구 열은 그 목표다
- **마진 개선이 진행 중인 회사에서 「실측 그대로」는 개선이 오늘 멈춘다는 뜻이다.**
  실측(한화오션): 원가율이 134.48% → 85.60% → **81.79%** 로 개선 중이고 회사가
  「2024년 이후 수주한 **고수익 프로젝트의 매출 비중 증가**」라 말하는데, 81.79% 를
  10.5년 고정했다. **회사가 진행 중이라 말하는데 끝났다고 놓은 것**이다.
  **어디까지 가는지는 상한으로 잡는다** — 회사가 말한 부문 마진(상선 18.0%)이나
  성숙 동종 관측이 상한이 된다. 걸어가는 기간은 근거를 적는다.
- **단가 지수에는 판매단가를 넣지 않는다.**
  판매단가의 영향은 비율 경로가 이미 담고 있다. 지수에 또 넣으면 같은 자리에 두 번 들어간다.
  지수는 사 오는 값의 변동만 누적한다
- **비율 행에 지수를 또 걸지 않는다 — 되풀이 3회.**
  매출액비율 원가 줄(비율 80·84·88 …)은 「매출 대비 비율」인데 `가격지수` 를 선언하면 지수(98·102·106)를 곱한다. 비율이 이미 실측 수준을
  담고 있으면 지수를 또 걸 이유가 없다. 실측이 셋 쌓였다.
    · 한화오션 — 외주비율 14.60% → 16.48%, 원가율 **+1.9%p**
    · 씨젠 — 재료비율에 CPI 2.12% 가 걸려 있었다
    · **SGC에너지 — 재료비율 44.50% → 48.26%, 원가율 +3.8%p, 종착 마진 −0.28%**
  **단가가 물가보다 빠르게 오르는 국면이면 비율 자체를 올려 잡는다.** 지수로 걸지 않는다.
- **단가를 따로 세웠으면 원가의 기저도 정한다 — 안 그러면 스프레드가 빠진다.**
  원가 비율에 **매출**을 곱하면 단가가 올라 매출이 늘 때 **재료비도 같은 비율로 는다.**
  판가가 올라도 재료 투입량은 그대로여야 하고 **마진이 개선되어야 한다.**
  원가 줄의 `연동기준 = 판매량` 이면 **단가 상승분을 뺀 불변가격 매출액(4번 92)**이 기저가 되고,
  `산식 = 물량단위원가` 면 단위원가(A-7k5) × 전사 판매량 지수(4번 191)로 선다 — 어느 쪽이든 판가는 원가에 안 실린다.
  첫 예측 열 원가는 안 변한다 — **수준은 그대로, 경로만 물량으로.**
  실측(v12 시험판): 물량 +2%·단가 +4% 로 갈라 세우니 원가율이 매출 기저 78.42% ↔ 물량 기저
  **61.02%**, 주당 122,191 → **244,402원. 이 한 칸이 값을 두 배로 가른다.**
  **투입 단가도 같이 오르는 사업**(원자재를 사서 파는 유통)이면 `연동기준 = 매출액` 이 맞다 —
  그때는 근거 칸에 적는다. 기본값이 `매출액` 이라 고르지 않으면 판가가 원가에 실린다. 자체검사 ㉔ 이 본다.
- **물량을 시나리오로 가르면 인건비와 설비도 같이 간다.** 시나리오 설계 규칙은 「시나리오 규칙」 절에 있다
- **고정성 경비를 물가로만 밀 때는 그 시나리오의 물량이 관련범위를 벗어나는지 같이 본다.**
  물량이 배로 뛰는데 경비가 물가만큼만 오르면 관련범위 밖으로 나간 것이다.
  계단이 뛰는 시점을 표시하고, 표시할 수 없으면 그 사실을 적는다
- **매출 대비 비율로 미는 항목은 그 사실을 표시한다.**
  매입 단가와 매출 단가는 방향이 다를 수 있어, 단가가 크게 움직인 국면에서는
  비율이 왜곡된다
- 고정비로 분류한 항목도 무엇에 영향받는지 확인해 보고한다.
  증설로 고정비가 한 단 뛰는 시점은 자본적지출 규칙의 투자 계획에서 받아 표시한다
- **연구개발비는 매출 대비 비율로 밀지 않는다.** 회사가 정하는 금액이고,
  적자 해에도 줄지 않은 이력이 있으면 그대로 반영한다
  연구개발비 자본화(`구조.투자.연구개발자본화`)를 켠 회사가 연구개발을 원가 줄로 세웠으면 `구조.투자.연구개발원가줄 = k` 로 그 줄의 금액을 자본화 대상으로 읽힌다 —
  A-804(매출액 대비)는 원가 줄이 없는 회사(도착점형 · 영업비용 한 줄)의 자리다. 둘이 다르면 손익의 연구개발비와 자산화한 연구개발비가 갈린다
- **비용 계정의 음수는 그대로 미래로 밀지 않는다.** 충당부채 환입 같은
  그해만의 사정인지 확인하고, 확인이 안 되면 0으로 두고 그 사실을 적는다
- 인원과 1인평균 급여를 갈라서 계산해 보고한다.
  둘 중 무엇이 움직였는지가 인건비 추정의 근거가 된다.
  **다만 「직원 등 현황」은 대개 별도·전사 기준이므로 거기서 나온 값을
  연결 종업원급여에 그대로 대입하지 않는다. 증감의 방향과 폭을 읽는 데만 쓰고 그 사실을 적는다**
- 직원 현황 표를 쓸 때는 **별도 기준인지 연결 기준인지, 전사인지 부문별인지**를 밝힌다
- **원가를 판매량에 걸었으면 원가 쪽 가격이 「이중」이 아니라 유일한 자리다.**
  「비율 행에 지수를 또 걸지 않는다」(되풀이 3회)의 **뒷면**이다. 그 조문은 **매출액 연동**을
  전제한다 — 매출에는 이미 판가 상승이 들어 있으니 지수를 또 걸면 이중이다.
  **판매량 연동에는 단가가 안 들어 있다.** 그러니 원가 쪽 가격을 비워 두면 **원가가 물가를 전혀
  안 타고**, 판가만 물가로 크므로 **마진이 저절로 벌어진다.**
  실측(한일시멘트, v12 판): 지수를 0 으로 두었더니 종착 마진이 **19.21%** 로 이 회사의 관측 최고
  (15.58%)를 넘었다. 물가로 걸자 **11.89%** — 실적(2026 반기 11.84%)과 같은 자리에 섰다.
    · `연동기준 = 매출액` + `가격지수` → 지수는 **상대 지수**(그 항목 단가 ÷ 판매단가). 절대 물가는 이중
    · `연동기준 = 판매량` + `가격지수` → 지수는 **단위당 원가 상승**. 물가·원료가를 그대로 건다
    · `산식 = 물량단위원가` → **단위원가 변동률(A-7k2)**이 그 자리다. 물가·원료가 전망을 거기 적는다
  **스프레드 축은 판매단가 변동률(증가율 경로 34·42·50 · 수준 경로 A-6s3) ↔ 원가 쪽 가격(지수 98·102·106 또는 A-7k2) 짝이다** —
  판가가 어떻게 가고 원료가가 어떻게 가느냐가 마진을 정한다. 자체검사 ㉔ 이 연동 기준을 보고 판정을 바꾼다.
- **산업 베타표는 `스크립트/산업베타.py` 로 받는다 — 웹 갈래를 띄우지 않는다.**
      python 스크립트/산업베타.py --회사 "Hanil Cement"      # 그 회사가 어느 줄인지 먼저
      python 스크립트/산업베타.py --지역 EM --산업 "Construction Supplies"
  **되풀이 2회로 만든 창구다** — SGC에너지·한일시멘트 두 회차가 섹터 사다리로 내려갔는데
  그때마다 웹 갈래를 띄워 손으로 받았다. 받은 표는 `~/.dcf캐시/` 에 남아 회차마다 다시
  안 받는다. `--회사` 는 22MB 매핑표를 쓰므로 첫 회에만 오래 걸린다.
- **산업 베타표의 줄을 이름으로 고르지 않는다.**
  회귀가 무너져 섹터 상향식으로 내려갈 때, 「Building Materials」처럼 **이름이 맞아 보이는
  줄이 그 회사의 줄이 아닐 수 있다.** 다모다란의 `indname.xls`(회사–산업 매핑표)에서
  **대상회사 자신이 어느 줄에 배정돼 있는지 찾는다.**
  실측(한일시멘트): 이름으로는 Building Materials 였는데 매핑표에는
  **Construction Supplies(SIC 3241)** 였다. 사명에 Cement 가 든 145곳 중 **135곳**이 그 줄이고,
  남은 10곳은 오탐 5 와 운송·유통·금융 자회사 5 다 — **제조사는 예외가 없다.**
  거꾸로 **Building Materials 469곳에는 Cement 가 든 회사가 한 곳도 없다**(창호·유리·타일이다).
  **지역 판도 매핑표가 정한다** — 한일시멘트는 Emerging Markets 다. 지역마다 값이 다르다.
- **인건비를 「고정비」로 두지 않는다.**
  판관 고정분(원가 줄 7 을 물가연동으로 건 것)은 매출을 안 따라간다. **거기에 인건비를 넣으면 매출이 크는
  회사에서 마진이 저절로 좋아진다.** 실측(씨젠, v12 판): 인건비 505억을 120행 물가형에 넣었더니
  매출이 연 11% 크는 동안 **종착 마진이 45.62%** 로 부풀었다. 인건비는 `구조.인건비` 로 **인원 × 단가**를
  세우고 인원을 물량에 맨다.
- **인건비는 인원 × 1인당 단가로 세운다. 그리고 인원은 물량에 맨다.**
  `구조.인건비.산정방식 = 인원` 을 고르는 것만으로는 아무 값도 안 생긴다. **값은 두 축에서 나온다.**
    · **인원은 물량에 탄력성으로 맨다** — 물량이 10% 늘면 인원은 **4~6%** 는다.
      `인원경로 = 물량연동` 이면 A-521(인원의 물량 탄력성)이 그 값이고 인원 가중 판매량 지수(4번 193 · 194)를 읽는다.
      물량 지수가 없는 회사(인력 서비스 등)는 `인원경로 = 매출연동` 으로 인원을 매출에 맬 수 있다. 평균 인원 = 매출 ÷ 1인당 매출액 경로이고
      경로는 임금상승률(504)과 인원당 실질 매출 개선률(A-522)로 오른다. 기준 1인당 매출액(A-523)은 반기 기준일이면 직전 회계연도 값으로 적는다.
      동인진단의 `판정_매출연동` 이 실적 (매출 ÷ 인건비) 변화율로 A-522 의 근거 범위를 낸다. 판가 몫도 인원을 늘리는 점을 근거에 적는다.
      매출에 매지 않으면 `인원경로 = 증가율` 로 인원 증가율(A-501)을 같은 자로 적고 근거에 남긴다(9차 회차 6번).
      완전 연동(1.0)이 아닌 이유는 **AI·자동화가 생산성을 올리기 때문**이다.
      낙관일수록 탄력성을 낮게(물량이 늘 때 생산성 개선이 더 크게 붙는다),
      비관은 높게(매출이 줄어도 숙련 인력을 쉽게 못 줄인다). A-521 은 한 값 · 공통이므로
      시나리오별로 다르게 잡을 일이 생기면 그 사실을 검토의견으로 남긴다.
    · **1인당 급여는 매년 복리로 올린다**(기준 수준 A-503 × 임금상승률 A-504 — 옛 수준 경로는 130) — 임금은 **명목**이다. 평평하게 두면
      매년 실질 임금을 깎는 회사를 가정한 것이고, 그만큼 **인건비가 과소** 계상되어
      마진이 저절로 좋아진다. 실측(한화오션): 한 값으로 고정해 10.5년을 세웠다.
  **인원은 시나리오마다 다르게 세운다.** 매출은 세 벌인데 인원을 한 벌로 복사하면
  **비관에서만 어긋난다** — 매출은 주는데 인원이 는다. 실측(한화오션): 잔고 소진으로
  매출이 줄어드는 비관 구간에서 인원을 +5%씩 늘렸다. 자체검사 ㉔-b 가 이 자리를 본다.
  **성과급(이익 연동 보상)은 503 · 504 에 섞지 않고 510 으로 따로 민다(2026-10-17 S4-02).** PS(영업이익 · 초과이익의 x% — 이익이 오르면 같이 오른다)는
  `구조.인건비.성과급 = 차감후` · 지급률 A-510(실적 열도 — 실적 분해)이고, PI(목표 달성 · 기본급 비례 — 이익과 무관)는 503 에 둔다. 503 은 성과급을 뺀
  1인당 급여다 — 성과급 든 1인당 인건비를 503 에 두고 510 을 또 켜면 이익 연동 보상이 두 번 실린다(하이닉스 납품 가정에서 기준 −6% · 비관 −11%).
  E 가 1인당 인건비를 추세와 1인당 영업이익에 회귀한 기울기(반기 열은 연환산해 넣는다)와 A3 의 성과급 원문(「영업이익의 x%」)으로 근거를 재고,
  503 판단 칸을 국내에도 낸다 — **범위는 엔진 7번 12 실적과 같은 자(연결 인건비 ÷ 7번 평균 인원, 성과급 구조대로 성과급을 뺀 값) 위에서만**, 여러 해 정상 수준 폭
  (최근 여섯 해 로그 추세 ± 잔차 1σ · 넷 미만이면 범위 없이 기준값)으로 낸다. 성과급 포함 값 · 별도 547 ÷ 본사 인원은 엔진과 다른 자라 대조로만 둔다(S4R1-N1). 국내 단기미지급비용(544)의 증감은 성과급 발생의 교차 확인이다.
  **임금상승률 504 의 근거는 셋이다(S4-03)** — 거시(국가 평균임금 상승률 — `market_data.py`), 회사(퇴직급여 주석의 보험수리적 가정 「미래임금상승률」 — 연결 · 별도,
  미국은 연금 주석의 rate of compensation increase), 같은 범위 1인당(직원 현황 1인 평균 급여액 543 — 성과급 · 범위 차가 섞이지 않은 해만). 모두 명목이다.
  **미국(기능별 표시)은 인건비가 기능별 총액 안에 있다(S4-08)** — 7번을 따로 세우지 않고(미분리), 인건비를 품은 연구개발 · 판매및마케팅 · 일반관리 줄을
  `수준지수 = 인력`((1 + 504)(1 + 501))으로 민다 — 물가(106)로만 밀면 인력이 크는 회사에서 마진이 저절로 오른다. 504 는 BLS 평균임금 · 계리 가정,
  501 은 지난 10-K 직원 수 시계열에서 잰다.
  **인건비 배분(134 매출원가 + 138 연구개발 + 142 판매관리)의 합은 1 이다** — 작으면 인건비 일부가
  어느 시트에도 안 실리고, 크면 두 번 실린다.
  **외주 인력은 인건비가 아니다** — 종업원급여가 아니라 외주가공비로 나가므로 외주비를 받는 원가 줄이 받는다.
  실측(한화오션): 본체 25,936명 중 외주가 14,962명(58%)이다. 직영만 인원(원천 541 · 옛 수준 경로 126)에 넣는다.
- **재고 가정은 운전자본 규칙의 회전일수 하나로 정한다.** 이 절의 원가는 그 결과를 받아 쓴다
- 감가상각비는 이 절에서 정하지 않는다. 자본적지출과 함께 세운다

- **물가연동 고정비는 장기 연장에서 매출 대비 비율을 함께 본다** — 매출 정체 시나리오에서 물가연동 줄이
  10년을 크면 비율이 부풀어 마진 수렴의 담지자가 원가율 한 줄에 몰린다. 비율이 관측 상한을 넘으면 그 줄에
  보조 산식(`보조산식 = 매출액비율` · 비중 A-7k4)을 섞거나 수준 조정(A-7k3)을 시나리오별로 두고 근거에 적는다.
  (v12 의 명목 상한형 경로는 쓰는 파일이 없어 v13 에서 걷었다)

### 자본적지출 규칙

- 자본적지출은 Maintenance CAPEX와 Growth CAPEX로 나눠 보고한다.
  유지투자는 `구조.투자.유지규칙` 다섯 가운데 고르고 근거를 적는다 — 직접(가정 148) · 취득원가비율(기준 자산군 기초 취득원가 × A-850 —
  편입 ÷ 기초 취득원가를 증설이 작은 해로 실측) · 상각연동(유지투자 = 당해 감가상각비) · 판매량연동(A-854 · 855 · 858) ·
  **매출연동(유지투자 = 매출액 × A-851 — 2026-10-17 S5-12)**. 무형 재투자가 매출을 따르는 회사(개발비 자산화 · 라이선스 — 예: 소프트웨어 ·
  게임 · 바이오)는 `구조.투자.무형취득 = 매출연동`(무형 취득 = 매출액 × A-867 — S6 결정 ③)으로 160(금액) 대신 쓴다. **유지율의 실적은 편입(취득 + 대체)에서 사업결합을 뺀 것이고 밑은 기초 취득원가다** —
  증설이 큰 해의 총 편입률은 성장 투자를 품으므로 유지율로 옮기지 않는다(프로젝트와 함께 쓰면 성장 투자가 두 번 실린다 — 15번 R-111 은 유지율이 실적 총 편입률보다
  클 때만 한쪽으로 묻는다). **자산 경량 회사**(능력이 매출 상한이 아닌 소프트웨어 · 플랫폼 · 게임 · 위탁 생산)는 능력 노드를 「해당 없음」으로 두고 유지투자를
  매출연동으로 매출에 묶는다 — 시나리오가 매출을 밀면 투자도 따라간다.
  **능력 유형(설비 · 조립 · 유통 · 운송 · 에너지)은 매출연동을 쓰지 않는다**(2026-10-17 S5R1-N1) — 유지 투자를 매출과 겨루어 매출이 이겨도 그것은 조업도 대용치다
  (매출원가·판관비 규칙 「조업도 대용치로 매출을 쓰지 않는다」 — 가격이 매출을 흔드는 회사는 유지 투자가 가격을 따라간다). 프로젝트가 있으면 취득원가비율, 없으면 상각연동 + 매출자본비율이다.
  **851 은 유지분만이다** — 성장 투자를 프로젝트 · 성장규칙으로 따로 세우면 851 에 실적 총 CAPEX 율(성장 포함)을 넣지 않는다(성장 투자가 두 번 실린다). 실적 총 CAPEX 율이
  유지분이 되는 것은 자산 경량이고 성장 투자를 따로 세우지 않을 때뿐이다. 그 밖에서는 유형 감가상각비 ÷ 매출 언저리에서 고른다. 15번 R-111 이 매출연동 회차에도
  같은 짝을 본다(성장 투자 없음 — 851 이 실적 CAPEX ÷ 매출보다 3%p 넘게 클 때만, 있음 — 첫 예측 열 CAPEX ÷ 매출(851 + 성장 · 프로젝트)을 실적과 양쪽 3%p) ·
  자체검사 ㊹ ④ 가 시나리오마다 같은 것을 본다. E 구조초안은 매출연동 + 매출자본비율을 내지 않는다(그 짝을 쓰려면 851 을 유지분만으로 — 템플릿 짝은 상각연동 + 매출자본비율, 유지 = 상각이므로 순 CAPEX = Δ매출 ÷ 859).
  **판단 칸 범위는 거른 범위다**(2026-10-17 S6-14 · S6-15) — 851 은 강건 중심(중앙값) ± 강건 폭(중앙 절대편차 × 1.4826)이고 중앙값의 2배를 넘는 해는
  「일회성 · 증설 후보」로 뺀다(그 몫은 프로젝트 · 한시적 현금흐름 후보 — 15번 R-111 은 마지막 회계연도와 견주므로 그 해가 뺀 해면 그 사실로 닫는다).
  리스부채포함 = 포함이고 사용권 신규가 유형 몫 상각의 10% 를 넘으면 851 기저는 다른범위다(사용권 재투자는 851 에 들지 않는다 — (현금 유형 CAPEX + 사용권 신규) ÷ 매출을 대조로).
  850 「증설이 작은 해」는 매출 성장 문턱 **그리고**(건설중인자산 감소 또는 CAPEX ÷ 유형 상각 ≤ 1.2)다 — 순환 산업은 투자가 매출보다 늦게 반응해 매출만으로 고르면
  대규모 투자 해가 든다. 859 는 Δ매출 ÷ 기초 매출이 10% 를 넘는 3년 구간만 쓰고(사분위 · 중앙값), 순환 회사(A3 국면 사이클)는 정점 구간끼리(고점–고점) 잰다.
  **무형 재투자는 160 이 진다** — 엔진 160 은 금액이라 시나리오 매출을 따르지 않으므로 무형 취득 ÷ 매출(강건 범위)을 그 열 매출에 곱해 적는다(E 160 판단 칸).
  성장투자는 프로젝트(`구조.투자.프로젝트[]` · A-86p)로 따로 세운다 — 「감가상각을 넘는 몫이 성장」으로 역산하지 않는다.
  **프로젝트가 없는 매출 구분의 성장은 공짜가 아니다** — `구조.투자.성장규칙 = 매출자본비율` 이면 성장 CAPEX(8번 102) = max(0, 연환산 매출 증가 —
  프로젝트가 걸린 구분 뺀 — **앞 열까지의 누적 최고를 넘는 몫만**, S6-14: 하락 뒤 회복은 이미 있는 능력이 받는다 — 8번 103) ÷ A-859(Sales-to-Capital — 실적 3년 구간 Δ매출 ÷ Δ순유형자산 · 운영 동종)다. 다모다란 규율(성장 = 재투자율 × ROIC)을 예측기간에도
  건다(영구기간만 g ÷ ROIC 로 묶으면 예측기간 성장이 투자 없이 선다 — 자체검사 ㊹ 가 증분 Sales-to-Capital · 펀더멘털 성장으로 본다). 성장규칙과 함께 쓰는
  프로젝트는 라인 · 구분을 적는다(그 구분은 매출 연동 성장에서 빠진다 — 안 적으면 엔진이 멈춘다). 기본형 템플릿은 상각연동 + 매출자본비율이다
  (유지 = 상각이므로 순 CAPEX = Δ매출 ÷ 859)
- **해외 회사의 연구개발비는 자본화할 수 있다 — 국내 회사는 하지 않는다**(2026-10-25 Y3-2 · 다모다란 방법론 5절). `구조.투자.연구개발자본화 = 예` 면
  비용 처리한 연구개발비(실적 13번 536 · 예측 매출액 × A-804 또는 원가 줄 k — `연구개발원가줄`)를 연구자산으로 되돌려 상각연수 A-805(정수 2~10 · 공통)
  동안 정액 상각한다(지출한 해는 상각하지 않는다 — 8번 701~706). 2번은 조정 세후영업이익(116 = 19 + 115) · 조정 재투자(117 = 21 − 20 + 22 + 115)를 보이고
  **예측기간 FCFF 는 바뀌지 않는다**(118 = 0). 세금은 보고 기준 그대로다(비용 처리의 세효과를 남긴다 — 방법론 5-4). 첫 실적 회계연도보다 오래된 해는
  A-(810 + d)(마지막 실적 회계연도 d 해 전)에 근거 4칸과 적는다. **비면 0 으로 메우지 않는다** — 그 해를 읽는 열이 「확인 불가」 이고, 영구기간 열이 읽는 해면
  엔진이 멈춘다(공시에서 찾거나 상각연수를 줄인다). **국내 회사(메타.국가 · 없으면 표시통화 KRW)는 켜면 오류다** — K-IFRS 제1038호가 개발비를 이미 자산으로
  올린다(이중 조정 — 방법론 8절). 개발비를 자산으로 올리는 해외 IFRS 회사(IAS 38)는 `구조.원가.개발비자산화` 와 함께 켜지 못하고, 536 에는 비용 처리분만 적는다
- 감가상각비는 법인세를 계산한 뒤에 가산한다.
  영업이익 단계에서 제외하지 않는다. 상각비의 절세효과가 사라진다
- 주석에서 내용연수와 상각방법을 찾아 보고한다(A3 가 회계정책 문단의 추정 내용연수 표 · 상각방법을 `유형자산.내용연수` 로 뽑는다 —
  미국은 10-K 의 estimated useful lives). 빈티지의 80g 은 그 정책 범위에서 고르고(E 판단 칸), 정률법이면 감가상각비를 유지투자 대용치로 쓰는 것이 타당한지 다시 묻는다

- **미래 투자를 「공시에 없다」는 이유로 통째로 빼지 않는다 — 시나리오로 가른다.**
  *(2026-09-09 신설. 한화오션 3차 · 분석적 검토 지적.)*
  DCF 는 과거 공시의 집계가 아니라 **미래 현금흐름의 추정**이다. 보도·회사 발언으로만
  있는 대규모 투자를 빼면서 **공시된 유지 CapEx 는 그대로 태우면 투자만 담고 회수는 빠진다** —
  예측기간 규칙이 「그 연장은 무효」라 부르는 상태가 예측기간 안에서 벌어진다.
  **기준에는 공시로 확인되는 금액을, 낙관에는 보도 규모를 집행 스케줄로 편다**(프로젝트 CAPEX A-86p 의 시나리오 줄).
  비관은 0 이다 — 현금이 눌리는 세계에서 전략 투자를 그대로 하는 회사는 없다.
- **다만 반대쪽 오류도 있다 — 투자 금액을 자본생산성으로 되받아 본다.**
  `매출 ÷ (유형자산+사용권자산)` 이 그 회사의 자본생산성이다. 투자액에 이 배수를 곱한
  매출이 **나올 수 없는 이유**가 있으면(법령이 그 시장을 막거나, 그 투자가 관계기업
  지분이라 연결 매출이 안 되거나) **투자의 성격을 갈라야 한다.**
    · **연결 CapEx** — 유형자산이 되고 연결 매출을 만든다. 투자와 회수를 함께 세운다
    · **지분 출자** — 회수가 지분법이익으로 오므로 **영업가치 밖이다.** FCFF 에 넣으면
      투자만 담기고 회수는 빠진다. NPV 중립으로 두되 **그것이 가정임을 밝힌다**
  실측(한화오션): 보도 7조를 통째로 유형자산에 두면 자본생산성 2.76배로 19조의 연결
  매출이 따라와야 하는데, 미 해군 **신조**는 10 USC §8679 가 막고 현지 조선소는
  관계기업(지분법)이라 연결 매출이 안 된다 — 연결 2조 · 출자 5조로 갈랐다
- **가이던스는 덮는 범위까지만 [회사주장]이다 — 그 밖의 해는 [판단]이고, 무엇으로 되짚었는지가 근거다.**
  *(2026-09-10 신설. SK하이닉스 회차.)*
  실측: 회사가 말한 것은 **2026년 한 해** 「설비투자 40조원 후반」뿐인데, 2027~2031년 다섯 해
  합 244조를 깔고 레터가 「회사가 밝힌 계획 [회사주장]」으로 내보냈다. 내부 근거 칸은 [판단]으로
  옳게 적혀 있었다 — **독자 문장에서만 남의 말로 둔갑한 것**이다. 세 가지를 지킨다.
    · 가이던스가 덮는 **해와 항목**을 근거 칸에 적고, 범위 밖 연도의 태그는 [판단]이다
    · 범위 밖은 **되짚는 잣대**를 세운다 — 물량을 능력으로 세운 회차면 자본집약도
      (CAPEX ÷ 늘어난 능력)의 실측 범위로 되짚고, 실측 위인 몫은 「근거 아닌 보수적 여유」로 밝힌다.
      **잣대의 정의(유형만/유형+무형 · 기간·연환산)를 실측과 추정에서 한 벌로 맞춘다** —
      섞으면 3.6배가 7.4배의 자리에 선다(3차 감수 B-3 실측)
    · **자본생산성·자금조달을 실적과 나란히 편다** — 매출÷CAPEX · CAPEX÷영업현금 ·
      (능력 기반이면) 매출÷능력. 실측: 예측이 매출÷CAPEX 6.5~8.1배로 실적(3.4~4.0배)의
      두 배였는데, 원인은 CapEx 부족이 아니라 **판가로 부푼 분자**였다 — 이 표가 없으면
      그 사실을 아무도 못 본다
- **회수에는 리드타임과 램프업을 건다.** 집행한 해에 바로 매출이 나오지 않는다.
  v13 의 자리는 셋이다 — 투자는 `구조.투자.프로젝트[]`(번호 · 이름 · 리드타임(년) · 상각개시 · 라인) + 가정 A-86p(프로젝트 p CAPEX),
  회수는 그 투자가 늘리는 **판매량 줄**(`판매량산정 = 능력` 이면 라인 생산능력 A-668+2j × 가동률 × 수율, 아니면 판매량 A-6s0),
  램프업은 가동률(A-273 꼴) 또는 라인 능력의 기간 평균 열로 편다. 증설의 매출은 판매량이 늘어서 생기고 원가는 원가 줄이 진다.
  (v12 의 증설 블록과 L절 252 · 256 · 260 은 걷혔다 — `스크립트/엔진/스키마.py` 의 없어진 키 표)
- **증설로 늘어난 매출에 본업 마진을 자동으로 얹지 않는다.** 사업 구조가 다르면 원가 구조도 다르다 —
  같은 매출 구분에 넣으면 같은 원가 줄이 같은 동인으로 지므로, 원가 구조가 다른 사업은 **매출 구분을 따로 세우고**(상한 여섯)
  그 원가를 따로 잡을 수 있는지 본다. 규제 이윤율이 걸린 사업(방산 원가보상 등)이면 **규정상 천장**을 근거로 적는다
- **평가는 서사에서 시작한다 — `가정.서사` 와 `가정.서사연결` 을 채운다.**
  다모다란의 `Stories to Numbers` 시트를 그대로 옮긴 자리다.
    · **`서사`** — 두 문장에서 여섯 문장. 골격이 정해져 있다:
      ① 무슨 사업을 하는 회사인가(정체성) ② 우위가 어디서 오고 **어디서 깨지는가**
      ③ 그래서 매출·마진·위험은 어떻게 되는가.
      **우위만 쓰지 않는다** — 원문 37건 전부에 「그러나」가 있다. 우위만 쓰면
      성장률이 올라가고 침식만 쓰면 마진이 내려가는데, 둘을 함께 써야 서로를 견제한다.
    · **`서사연결`** — 가정 행마다 한 문장. **계산 근거가 아니라 사업에 대한 진술이다.**
      「업종 평균이 그러하므로」가 아니라 **「이 회사가 무엇을 할 수 있고 무엇에 막히는가」**
      로 숫자를 정당화한다. 계산과 출처는 근거 칸이 맡는다.
      **숫자 옆에 한 문장이 없으면 그 숫자는 근거가 없는 것이다.**
  워크북 16번 시트가 이 둘을 싣는다(`이야기시트.py`). 비면 그 줄의 이유가 독자에게 가지 않는다.

- **독자가 읽는 글(0번 요약 · 16번)에 내부 기호를 쓰지 않는다.** 딱지(`[공시]`)·갈래 이름(B·A2)·서식 이름
  (10-K·10-Q·XBRL)·검사 번호·행 번호·사칙연산이 든 대사 과정은 **근거 칸과 기록**에 둔다.
  **금액 변동과 그 이유는 붙어 있어야 한다.**
  *(실측 MO: 근거를 뒤로 몰았더니 앞쪽이 「숫자만 있고 왜가 없는 표」가 됐다.)*

- **영구성장률 g 가 음(−)이면 219행(영구 ROIC)을 반드시 채운다. 비움이 보수적인 쪽이 아니다.**
  영구 재투자율은 `g ÷ ROIC` 다. 219 를 비우면 ROIC = 영구기간 WACC 로 놓이는데,
  **g 가 음수면 재투자율도 음수가 되고 ROIC 가 낮을수록 그 음수가 커진다** —
  곧 **자본이 매년 크게 풀리는 판**이 되어 값이 부푼다.
  실측(MO): g −1.0% · WACC 7.27% → 재투자율 **−13.75%**. NOPLAT 8,699 의 13.75%,
  곧 **연 12억 달러를 자본에서 빼내 쓴다**는 뜻인데 이 회사의 영업용 자본은
  유형 1,757 + 재고 1,060 = **2,817 뿐이라 두 해면 바닥난다. 물리적으로 불가능하다.**
  실제 ROIC(투하자본 16,740 → 52.0%)를 넣자 재투자율 −1.92%,
  주당가치 **$66.09 → $61.10.** 검사 ⑤가 「비움이 곧 가정」으로 짚는 자리다.
  *(g 가 양수일 때는 반대다 — 비우면 재투자율이 커져 값이 깎이므로 비움이 보수적이다.
  **부호가 규칙을 뒤집는다.**)*

- **168 + 172(상각 배분율)를 비워 두지 않는다. 합은 반드시 1 이다.**
  `5번 12행 = 8번 42행(상각 × 168)` · `6번 13행 = 8번 43행(상각 × 172)`.
  **비면 0 을 곱한 것이라 상각이 손익 어디에도 안 실린다.** 영업이익이 그만큼 부풀고,
  FCFF 의 D&A 가산(2번 20행)은 총 상각 그대로라 **빼지도 않은 것을 도로 더해 준다 —
  이득이 두 번.** 합계 검산으로는 안 잡힌다. 사라진 것이지 틀린 곳으로 간 것이 아니어서다.
  *(실측 IREN: 두 칸을 비워 감가상각 14.1억이 사라졌고 주당가치가 **+$17.89 → −$9.48** 로
  부호가 갈렸다. ㉗ 손익 이음매는 잡지 못했다 — 첫 예측 열이 실적과 이어지는지만 보기 때문이다.
  인건비 배분 검사(④)는 **세 칸이 모두 비면 검사 자체를 건너뛰는** 구멍이 있었다.
  그 구멍을 막으려고 **㉙ 상각 배분**을 새로 세웠다. 비어 있는 것 자체를 오류로 본다.)*

- **통과항목(소비세·유류세 등)이 매출에 섞여 있으면 62행을 순액으로 세운다.**
  4번 Sales 는 스트림마다 **P 하나 · Q 하나**다. 통과항목은 단가가 법으로 정해져
  회사가 못 올리므로 **회사 몫과 정반대로 움직인다** — 한 P 로 둘을 담을 수 없다.
  실측(MO, 미국 담배): 개비당 **회사 몫 +8.88% · 소비세 −2.93%**(FY2024→FY2025).
  둘을 섞은 총액 단가 +6.95% 는 **어느 쪽도 설명하지 못하는 값**이다.
  더 큰 것은 성장률이다 — 9년간 **총액 연 −1.11% vs 순액 연 +0.45%.**
  「매출이 주는 회사」로 보이는 것이 **전부 소비세 줄**이었다.
  총액으로 세우면 소비세가 주는 것을 회사 매출이 주는 것으로 담고,
  원가는 그만큼 안 주니 **마진이 근거 없이 무너진다.**
  → 부문 주석에 부문별 통과항목이 있으면 그것으로 환산한다. 영업이익은 안 변한다.

- **합성등급을 매기기 전에 회사가 등급을 적어 놨는지 먼저 본다.**
  10-K·사업보고서가 신용등급을 직접 적는 회사가 많다. **합성등급은 이자보상배율 하나만
  보므로 부채가 많고 소송을 진 회사에서 후하게 나온다.**
  실측(MO): 이자보상 9.17배 → 합성 **Aaa/AAA**(스프레드 0.40%). 자기자본이 음수이고
  담배 소송을 지고 있는 회사다. 실제 등급은 회사가 10-K 에 적어 놨다 —
  Moody's **A3** · S&P **BBB+** · Fitch **BBB+**. 스프레드 0.89% 로 Kd 5.33%.

- **βU 사다리를 탄 회차는 시장과 벌어지는 방향이 정해져 있다 — 그것을 적는다.**
  서열(Ke ≤ 세전 Kd)이 무너져 산업평균으로 올리면 **WACC 가 올라가 값이 시장 아래로 간다.**
  실측(MO): 관측 βU **0.022**(핵심 8곳 중앙값, R² 14곳 중 13곳이 0.16 미만) →
  Ke 4.55% 로 세전 Kd 5.33% 아래 → 사다리 ①로 다모다란 0.6903 채택 → 기준 $61.10.
  그런데 **시장가 $71.95 를 역산하면 βU 0.41** 로, **관측(0.02)과 산업평균(0.69) 사이**다.
  곧 **시장은 그 회사를 채권에 가까운 방어 자산으로 값매김하고 있고, 관측이 순수한
  잡음만은 아니었다.** 사다리는 규칙대로 옳게 작동했지만 그 처방이 우리를 아래에 놓는다.
  **규칙을 바꾸지 않는다** — Ke 가 Kd 아래인 값은 쓸 수 없다.
  다만 Unlevered Beta 근거 칸에 **「회귀 베타를 버리고 산업평균으로 올렸고, 그래서 시장보다 아래에 설 것이
  예정돼 있었다」**고 적는다.

  > **「사다리」는 이 저장소 안에서만 쓰는 말이다 — 독자가 읽는 글에는 안 나간다.**
  > 조어 금지 규칙이 폐기 조어로 못박은 낱말이고(「비유가 대상을 대체하면 조어다」),
  > 그런데 이 조문이 **독자 글에 그 말을 적으라고 지시하고 있었다** — 조문이 조어 금지 규칙을
  > 어기라고 시킨 셈이다. 도구·조문 안에서 층을 가리키는 약칭으로 쓰는 것은 그대로 두되,
  > **독자가 읽는 글에서는 「회귀 → 산업평균」처럼 하는 일을 그대로 적는다.**
  > 같은 판정을 다른 폐기 조어(매출 분해 수준 · 소스 3층 지도 · ~의 길 · ~의 자리)에도
  > 적용한다. 판정 규칙은 「개념 이름은 시장 · 회계 용어로 짓는다」 조문의 판정 순서가 정본이다.

- **156행(상각률)에 `1 ÷ 내용연수` 를 넣지 않는다. 관측 상각률을 재서 넣는다.**
    관측 상각률 = 실적 감가상각비 ÷ 기초 유형자산 순장부금액
  **엔진의 밑은 취득원가가 아니라 순장부금액이다** — `−(기초 + 당해 취득/2) × 상각률 × 기간길이`.
  회사가 정액법을 쓰더라도 자산이 여러 빈티지로 섞여 순장부금액이 취득원가의 절반쯤이므로,
  **관측 상각률은 꾸준히 투자하는 정상상태에서 `1 ÷ 내용연수` 의 약 두 배다** — 성장 회사는 자산이 젊어(순장부 ÷ 취득원가 > 0.5) 두 배보다 작고,
  투자가 멈춘 회사는 크다. 관측률은 **유형 몫 상각**(사용권 · 무형 상각을 뺀 것 — 579 는 셋을 품는다)으로 잰다.
    내용연수  5년 → 33.3%  ·  10년 → 18.2%  ·  20년 → 9.5%  (꾸준히 투자하는 정상상태)
  **`1 ÷ 내용연수` 를 넣으면 상각이 절반만 잡히고 영업이익이 그만큼 부푼다.**
  주석의 내용연수는 **관측 상각률이 말이 되는지 대 보는 데** 쓴다 — 두 배 언저리가 아니면
  자산 나이가 한쪽으로 몰린 것이니 그 사실을 적는다
- **투자를 크게 줄인 판에서는 자산이 영원히 안 닳는다는 것을 적어 둔다.**
  밑이 순장부금액이라 CapEx 를 유지투자 아래로 내리면 상각이 기하급수로 줄 뿐 0 이 안 된다.
  실제로는 설비가 수명을 다해 상각이 끝나는데 모델에서는 안 끝나므로
  **비관의 마진이 실제보다 좋게 나온다.** 비관에서 CapEx 를 크게 깎았으면 이 사실을 적는다
- **성격별 비용 주석의 감가상각비와 기능별 배분 주석의 합계를 대사한다.**
  차이가 나면 금액을 적고, 원인을 못 찾으면 못 찾았다고 적는다
- **원가 줄에 배정한 감가상각비와 이 절에서 유지투자로 쓰는 감가상각비의
  범위가 같은지 확인한다.** 사용권자산 상각과 무형자산 상각의 포함 여부를 밝힌다
- 추정기간 감가상각비는 기존 자산분과 신규 CAPEX분을 함께 상각한다 — **상각률 판은 한 층이다**(신규분도 기중 취득을 가정해 같은 관측률로).
  `당해 감가상각비 = (기초 순장부금액 + 당해 취득 ÷ 2) × 관측 상각률 × 기간 길이`
  **두 층(기존 자산 층 + 신규 편입 정액)은 빈티지 판이다**(`구조.투자.상각방식 = 빈티지` — 내용연수 80g). 신규 투자가 기초 순장부의 30% 를 넘는 회사는
  상각률 판이 새 투자를 혼합 관측률로 상각해 앞당기고 영구기간 이익을 영구히 깎으므로 빈티지를 쓴다(E 가 권하고 자체검사 ㉘ 가 경보 — 2026-10-17 S5-17)
  *(옛 판은 「누적 CAPEX ÷ 내용연수」였다 — **엔진·스캐폴드·스키마 셋 다 순장부금액이 밑이라**
  조문 한 줄만 정액법으로 남아 있었다. 그대로 따르면 상각률을 절반으로 넣게 된다.)*
- **첫 예측 열이 마지막 실적 열과 이어지는지를 **먼저** 본다 — 되풀이 3회.**
  운전자본 이음매는 오래전부터 검사 ㉑ 이 봤는데 **손익 이음매는 아무도 안 봤다.**
  그런데 같은 자리를 세 번 손으로 잡았다.
    · 씨젠 — 원천 유형자산이 비어 상각이 매출의 0.5%(실측 12.4%). 낙차 **12%p**
    · 한일시멘트 ① — (v12 판) 인건비 시트를 켜고 126·130 을 안 채워 인건비가 통째로 0. 낙차 **9.3%p**
    · 한일시멘트 ② — 원가 스택을 2025 주석으로 세웠는데 마지막 실적 열이 2026 반기라
      원가율이 이미 개선돼 있었다. 낙차 **3.4%p**
  **합계 검산으로는 절대 안 잡힌다** — 스택의 합이 그 해 원가와 정확히 맞아도, 그 해가
  마지막 실적 열이 아니면 벌어진다. **첫 예측 열이 어긋나면 그 아래 열 전부가 어긋나고
  종착 마진도 거기서 나온 값이라 영구가치가 통째로 틀린다.**
  **문턱은 그 회사 자신의 실적 변동폭에서 만든다** — 순환 산업은 해마다 마진이 크게
  움직이고(한일시멘트 15.58 → 9.32 → 11.84%) 성숙 산업은 거의 안 움직인다.
  실적 열 사이의 최대 변동폭을 넘으면 오류, 절반을 넘으면 경보다. 자체검사 ㉗ 이 본다.
- **원천 66행(영업이익)을 비워 두지 않는다 — 되풀이 2회.**
  SGC에너지·한일시멘트 둘 다 66행이 비어 있었다. **검사 ⑥·⑱·㉗ 이 전부 그 행으로
  실적 마진을 되살리므로, 비면 셋이 한꺼번에 「재료 없음」으로 선다** — 종착 마진 대조도,
  시나리오 스팬도, 손익 이음매도 못 본다. 매출−원가−판관으로 되살릴 수 있으니 채운다.
- **원천의 유형·무형자산을 비워 두지 않는다 — 되풀이 2회.**
  8번 CapEx 의 기초 자산이 0 이면 **상각이 그 해 CapEx 에서만 나온다.**
  실측(씨젠): 원천 17·18행이 비어 총 상각이 매출의 **0.5%** 로 잡혔다(실측 12.40%).
  **첫 예측 열 영업이익률이 실적과 12%p 어긋났고** 종착 마진이 41.5% 로 부풀었다.
  한화오션에서도 같은 일이 있었다. **원천을 채우고 상각률은 실측 상각 ÷ 평균 장부금액으로 잰다.**
- **완공 전 투자는 건설중인자산으로 두고 상각하지 않는다.** 건설중인자산은 사용 가능한
  상태가 아니어서 감가상각을 하지 않는다(K-IFRS 1016호). 리드타임이 있는 증설은 투자한 해가
  아니라 **완공되어 본계정으로 대체된 해부터** 상각하고, 그 해부터 매출도 선다.
  상각 개시는 프로젝트의 리드타임(`구조.투자.프로젝트[].리드타임`, 년 — 8번 건설중인자산 → 본계정 대체)이 정하고,
  매출 개시는 같은 라인의 생산능력(A-668+2j)이 늘어나는 열이 정한다. **둘은 각자 입력이다 — 같은 해에 서게 적고**,
  어긋나면 검사 ㊷(능력–투자 값 짝)가 본다 — 첫 투자 열 + 리드타임보다 능력이 먼저 서거나, 마지막 투자 + 리드타임 + 2년 안에 능력이 안 서면 경보다.
  **새 시설(기준일 능력 0)의 프로젝트 리드타임을 0 으로 두려면 근거(86p)에 「리드타임」 까닭을 적는다**(건설 · 장비 반입 기간이 있으면 리드타임을 적는다 —
  0 이면 연장 트리거 T2 의 세는 기준이 짧아지고 건설중인자산 규칙이 꺼진다). 비용만 앞당기고 매출은 뒤로 미는 조합은 리드타임 구간을 실제보다 나쁘게 만든다
- **기집행은 여러 해에 걸친 사업의 이미 쓴 몫이다**(S6-15) — 공시 투자계획 표에서 향후투자가 남았고(없으면 총투자 − 기투자) 기간이 두 해 이상인 성장 행만 받는다.
  실적 기간(반기 · 한 해)의 집행 행은 실적 CAPEX(8번 실적 열)에 이미 있다. 구분이 보완 · 경상 · 유지 · 합리화 · 대체면 효과 칸이 「생산능력 증가」여도 유지다.
  서술 문장에서 뽑은 프로젝트 이름은 `이름출처 = 서술` 과 30자 안의 명사구(코드꼴 이름 — 「M15X」 꼴 — 먼저)로 자른다. 프로젝트마다 **총액(F 근거 범위) · 리드타임 ±1년**은
  거친 바퀴가 판단 칸으로 잰다(S6-16 — 설비 집약 회사의 가장 큰 손잡이)
- **기집행(표 1600 + j — 그 라인에 이미 들인 투자)은 차례대로 채운다**(2026-10-17 S5-20) — ① 공시(사업보고서 「투자계획(현황)」의 기투자액 ·
  증권신고서 · 해외 상장 서류의 집행액 — 딱지 [공시]) → ② 회사 발화 총액 − 예측기간 투자(딱지 [판단 · 어림]과 그 식을 근거 칸에) → ③ 비움(그 라인의 ROIC 는
  「증분 — 기존 자산 제외」). 기집행 합은 기준일 건설중인자산 + 최근 편입을 넘지 않는다 · 마지막 예측 열에 건설중인자산이 남으면 그 상각 · 매출이 창 밖이다 ·
  프로젝트가 있는데 건설중인자산대체 = 아니오면 기준일 잔액이 영원히 상각되지 않는다 — 셋 다 ㊷ 가 본다. 약정(568)은 프로젝트 유무와 무관하게 R-114 가 대조한다
- **증설 자산의 상각을 두 번 싣지 않는다.** (v12 판의 기록) 옛 증설 블록은 정상마진을 영업이익률로 받아
  그 매출이 지는 원가 전부(감가상각 포함)를 5번 16행에 달았는데, 완공 대체로 들어온 같은 자산이 8번에서 또 상각되어
  **EBIT 에서 두 번 빠졌다.** 실측(SGC에너지): 마지막 예측 열에서 증설이 만든 상각 409억이 이중으로 잡혀
  **영업이익률을 10.8%p 깎았고 종착 마진이 −1.57%** 로 나왔다.
  v13 에서는 증설 매출의 원가를 원가 줄이 지고 상각은 8번만 지므로 그 자리가 없어졌다 — 다만 **원가 줄의 비율을
  상각이 든 실적 비율로 잡으면 같은 이중이 다시 생긴다**(매출원가·판관비 규칙 「관측 판관비율에는 그 판관비의 감가상각이 들어 있다」).
- 성장투자는 공시·IR·컨퍼런스콜에서 찾아 출처와 함께 보고한다.
  **누적 투자금액을 기간으로 나눠 균등 배분하지 않는다**
- **투자 계획을 옮길 때 넷을 확인해 밝힌다.**
  기간이 누적인지 연간인지, 그룹인지 이 법인인지,
  회사의 회계연도인지 우리 예측 열 기간인지, 회사를 사는 돈이 섞였는지
- 유형자산 취득액과 감가상각비의 배수를 연도별로 계산해 보고한다.
  한 해만 보고 예측기간 가정을 정하지 않는다
- **자본적지출을 매출 가정과 값으로 맞물린다.** 프로젝트 CAPEX(A-86p)는 입력이므로
  매출 증가분 ÷ 투하자본회전율로 되짚는다. 투하자본회전율은 매출을 자본으로 나눈 값이고,
  어느 구간으로 쟀는지 함께 적는다. 예측 경로가 실적 범위를 벗어나거나 증분 Sales-to-Capital 이 실적 최대를 넘으면 검사 ㊹ 가 운다.
  **CAPEX 비율의 정본은 리스 스위치와 짝이다**(2026-10-25 총괄 J1 — 옛 「현금 기준 한 정의」(S5-15)를 바꾼다 · 설계/0_결정.md 2026-10-25 저자 물음 항목).
  가정 `스위치.리스부채포함` = **포함(기본)**: F `CAPEX비율.매출대비CAPEX` = (현금흐름표 유형자산의 취득 + 무형자산의 취득 + **리스로 새로 생긴 사용권자산**) ÷ 매출 ·
  `CAPEX대비상각` = (유형 취득 + 사용권 신규) ÷ (유형 몫 상각 + 사용권 상각). 사용권 신규 = 국내 현금흐름표 주석 비현금거래 「리스부채로 인한 사용권자산 증가」 ·
  리스 주석 사용권자산 증가 중 신규 계약분 / 미국 `RightOfUseAssetObtainedInExchangeForFinanceLeaseLiability` + (스위치가 운용리스 부채도 차입으로 넣는 판이면 — 키트
  미국 원천은 그렇다) `…OperatingLeaseLiability`. **제외**: 현금 기준(리스료가 영업비용으로 이미 빠진다). **까닭** — 엔진은 포함일 때 리스부채를 브리지에서 빼고
  사용권자산을 상각 밑값(원천 19)에 더한다(`엔진/투자.py`). 신규 사용권 취득을 재투자에서 빼면 리스로 들일 설비가 FCFF 어디에서도 현금으로 안 빠진다
  (상각은 비현금이라 다시 더해지고 미래 신규 리스부채는 기준일 브리지에 없다 — 과대평가). 현금만 분자에 두고 분모에 사용권 상각을 넣으면 CAPEX ÷ 상각이
  1 밑으로 찌그러진다. 곁 칸: `현금기준`(비교용 — ㊹ · 8번 31 은 이 자로 잰다) · `리스포함` · `발생기준`(현금 + 미지급 설비대금 증감) · `정본열정의`.
  사용권 신규를 못 찾은 열은 현금 기준 + 「사용권 신규 확인 불가 — 리스 짝 미완」 경보 · 정본과 현금 기준 차이가 매출의 3%p 넘으면 경보(`리스큰회사` — 데이터센터 ·
  매장 · 리스 많은 회사). **엔진 · 가정 값은 이 정의로 바뀌지 않는다**(근거 범위의 재료). 기준일 누계 열(1H26A 등)도 적는다(비율이라 연환산하지 않는다).
  J2: 합작(지분법) 생산 회사의 합작 몫 CAPEX 는 `CAPEX비율.합작몫` 곁 칸만 — 엔진에 넣지 않는다(합작 장비 상각이 원가에 있다). J3: 고객 선수금 · 투자지원금은 `고객자금[]` 에 적기만.
  매출이 크게 늘어나는데 투자가 유지 수준이면 가동률 근거를 물어본다
- 영업현금흐름 창출에 기여하지 않는 자산이 있으면 표시한다. 비영업자산으로 따로 본다
- **CAPEX 재료를 원문에서 바로 읽는다(2026-10-25 FX-A).** 현금흐름표에 「유형자산의 취득」 한 줄이 없고 자산군별 취득 줄(토지 · 기계장치 · 건설중인자산의 취득)만
  있으면 그 합이 CAPEX 다(출처에 그렇다고 적는다 · A3 `재무시계열[c].CAPEX구성`). 유형자산 변동표의 「사업결합 이외의 증가」 는 취득이다(사업결합이 아니다).
  투자부동산과 오간 대체는 편입(취득 + 대체)에도 CAPEX 에도 넣지 않는다(양방향). 투자계획 표의 「총액(기지출)」 한 칸(「1,000(400)」)은 총투자 1,000 · 기투자 400 이고,
  「진행 중인 투자」 표와 「향후 투자 계획」 표는 `종류` 로 가른다. 미지급 설비대금 증감 · 비현금 취득(사채 · 주식으로 낸 유형자산)은 연결 주석 「현금의 유입과 유출이
  없는 거래」 표에서 읽어 발생 기준 CAPEX 의 재료로 둔다(정본은 위 「CAPEX 비율의 정본은 리스 스위치와 짝」)
- **프로젝트 후보를 거른다(2026-10-25 FX-B).** 공시 투자계획 표의 「구분」 칸이 수 · 기호 · 기간(제n기 · 2025년~) · 머리(구분 · 합계 · 소계) · 자산 이름(건물 · 기계장치 외) ·
  투자효과(…증대 · 향상) 조각이면 프로젝트가 아니다 — 거르고 `주의` 에 센다. 기간 칸이 기간이 아니고 대상 칸이 기간이면 한 칸 밀린 줄이다(금액 · 기간을 쓰지 않는다 —
  A3 XML 표 읽기로 바로잡는다). 기투자 > 총투자면 검산 경보. **시공사 · 시공자 선정 · 우선협상 · 단일판매 · 공급계약 · 수주 문장은 투자가 아니다**(매출 쪽 —
  수주잔고 · 매출 노드). 총액 = 총투자 → 기투자 + 향후투자 → 향후투자(`총액출처`). 수시공시(`_raw/수시공시.json`)의 신규시설투자 · 유형자산 취득 결정 = [공시] 프로젝트
  (투자범위 · 정정이력 — 완료일 정정은 지연 신호 · 연결범위) · 유형자산 처분 = `처분[]` · 타법인주식 취득 = 약정 성격 지분 · 기준일 뒤 결정 = `기준일후[]` ·
  증자 시설자금은 프로젝트와 `자금출처겹침` 으로 짝(같은 돈을 두 번 세지 않는다)
- **능력과 투자의 값 짝은 독립이어야 검증이다(2026-10-25 FX-B · ㊷).** 단위 투자비를 뽑은 그 프로젝트에 다시 대 본 차이 0 은 검증이 아니다 — `독립: "순환"`.
  다른 프로젝트 · 다른 해에 대 본 것만 「예」 · 일부 겹침 「반독립」 · 못 대면 「모름」. 도구 판의 단위 투자비(회사 전체 CAPEX ÷ 한 능력 지표)는 언제나 「모름」 ·
  `같은프로젝트: false` · `범위차`. 명목 금액 · 실적 역산 능력과 능력 증분 ≤ 0 인 해는 단위 투자비를 내지 않는다(증분 ≤ 0 = 제품 구성 · 처분 · 산출기준 변경 후보 —
  경보 · `능력단위[].변동[].원인`). 인수로 늘어난 능력은 `원인: 사업결합`(CAPEX 아님)
- **약정 · 계약시한 · 수시공시 이름 · 가이던스 행(2026-10-25 FX2-A · FX2-B · FX2-C).** ① 약정줄에 주식기준보상 약정(부여 수량 · 공정가치 · 변동성 · 「단위 : 주」)을
  들이지 않는다 — 금액 약정이 아니다 ② 계약시한 후보 = 기준일 뒤 끝나는 계약 — 자기주식 신탁 · 해지 · 연결 제외 줄과 기준일 앞에 끝난 날짜 계약은 뺀다. 끝이 사건인
  계약(상용화 · 허가 승인 · 첫 수출 · 수취 완료 · 지급 의무 만료 · 영구 · 「…로부터 N년」)은 `끝꼴: 조건`, 끝 날짜는 「…일까지 · 만료 · 종료」가 붙은 날짜
  ③ **수시공시 프로젝트 이름은 공시 제목이 아니다** — 원천 수집이 결정마다 단 `결정[].이름`(본문 투자대상 · 시설명 → 목적 → 「<주체> <종류> <공시일>」)이 먼저,
  없으면 투자 대상 → 목적 → 「제목(머리표 뺌) 공시일 금액」(`이름출처`). 상장 종속회사 공시면 앞에 주체 이름. 금액 없는 장래사업 · 경영계획 공정공시(투자 가이드라인)는
  시설 투자 결정이 아니라 `[회사주장]`. LOI · MOU · 양해각서 · 업무협약 · 협력의향은 시설 낱말이 보여도 투자 결정이 아니다(공장 신축 · 증설 문장이 함께면 시설투자)
  ④ **미국 capex 가이던스는 `프로젝트[]` 의 가이던스 행이다** — 기간마다 한 행(기준일 전 가장 늦은 공표가 값 · 앞 공표는 `정정이력` · 금액은 기준 단위로) ·
  금액이 없으면 `방향`(증가 · 감소 · 유사) · `비교기간` 만 · 공표일이 기준일 뒤면 행이 아니라 `기준일후` · `성격` 「가이던스」라 성장 · 유지 프로젝트 합에 넣지 않는다.
  방향 낱말은 동사의 보어 자리에서만 센다(「expect … to increase」 · 「to be higher than」) — 「to support growth」 · 「to expand capacity」(목적) · may · could ·
  자금 조달 문장은 가이던스가 아니다. 금액은 보고서보다 콜에서만 말하는 회사가 많다(F CP2 · IR 몫). 실측: 미국 21곳 가이던스 4 → 10곳(기준일 전 공표 8)

- **매출 없는 투자를 만나면 둘 중 하나만 한다.**
  ① 그 투자가 만드는 매출을 **기존 매출 행 안에** 세울 수 있으면, 투자도 자산에 넣고
     상각한다 — **투자와 회수가 같은 층에 있어야 한다**
  ② 세울 수 없으면 **투자도 모델에서 뺀다.** 그 사실과 금액을 기록에 적고,
     그 사업의 가치는 역산이 시장가와의 차이로 낸다
  **투자만 넣고 회수를 안 넣는 조합은 금지한다.** 회사를 체계적으로 과소평가하고
  그 왜곡이 마진·투하자본이익률·영구가치 비중에 전부 번진다. 예측기간 규칙의 T2 회수 명시와
  같은 규칙의 두 얼굴이다
- **반대 방향도 같다 — 회수를 능력에서 자르고 투자를 안 담는 조합.** 시나리오의 물량이
  현재 생산능력 상한에 닿으면 거기서 자르지 말고 **증설을 담을지 판단한다.** 수요가 능력을
  넘으면 증설하는 것이 제조업의 정상 경로다. 담으면 매출과 자본적지출을 같은 층에 넣고,
  안 담으면 **그 사실과 상한의 크기를 적는다** — 안 적으면 낙관 시나리오가 설비에 갇힌 채
  「이 회사가 갈 수 있는 최대」로 읽히고, 시장가와의 차이가 실제보다 크게 보인다
- **생산능력은 판매량을 능력으로 세운 매출 구분에서만 입력이다.** `구조.매출구분[s].판매량산정 = 능력` 이면
  라인(`라인[]`)마다 생산능력(A-668+2j 기간 평균 · 669+2j 기말)이 가정 행이고, 판매량 = 능력 × 가동률 × 수율이다.
  능력이라는 개념이 없는 회사는 기본값 `직접` 으로 두므로 빈 행이 늘지 않는다(구조가 줄을 정한다).
  `직접` 으로 세운 회사에서 물량이 공시된 능력에 닿거나 넘으면 그때 프로젝트(투자)와 능력 경로를 담을지 묻고,
  능력과 판매량의 대조는 검사 ⑨ 가 본다. 능력을 매출로 환산한 연도별 상한을 조사나 공시에서 찾았으면 `관측.생산능력.매출환산상한`
  ({예측 열의 기간 ID: 금액})에 옮겨 적는다. ⑨ 가 예측 매출 ÷ 상한을 표로 보이고 1 을 넘는 열을 경보한다(문턱은 `자체검사문턱.json` 능력초과문턱 · 2026-12-03)
- **투자와 회수를 담는 자리는 연장 전용이 아니다.** 신제품 양산·증설·사업 전환처럼
  기존 매출 구분으로 세울 수 없는 것은 **매출 구분을 따로 세우고**(구분 상한 여섯 — 램프업은 가동률 또는 라인 능력 열로)
  그 투자는 프로젝트 CAPEX(A-86p)로 넣는다. 예측기간을 늘렸는지와 무관하다
- **램프업은 회사마다 다르다. 무엇이 램프를 만드는지로 정한다.**
  기본값을 정해 두지 않는다 — 물음 셋으로 판정하고 근거를 적는다.
    ① **만들면 바로 팔리는가.** 수요가 능력을 넘고 계통·유통이 다 받아 주면 램프가 없다
       (첫 해부터 가동률 정상). 전력·석유화학 기초유분, 수요 초과 국면의 반도체가 그렇다
    ② **계약·인증·고객을 채워야 하는가.** 그것이 몇 해 걸리는지가 곧 램프다.
       데이터센터 임차인 유치, 부품사의 고객 인증, 임대·물류 자산이 그렇다
    ③ **회사가 말했는가.** 「2028년 1분기 상업운전, 2029년 정상 가동」처럼 말해 주면
       그대로 쓴다. **안 말했으면 「회사가 안 말했다」고 적고 사람이 정한다** —
       업계 통상치를 지어내 넣지 않는다
- **그 값을 회사마다 무엇으로 정하는가 — 재료의 순서 셋.**
  위 물음이 「무엇을 볼 것인가」라면 이것은 「어디서 가져올 것인가」다. **순서대로 내려간다.**
    ① **회사의 발언.** 상업운전 시점·정상 가동 연도를 말한 IR·보도자료·공시.
       웹조사 갈래가 `제품_로드맵` 으로 물어 온다. 있으면 여기서 끝이다
    ② **회사의 과거 증설.** ①이 없으면 **그 회사 자신의 이력을 읽는다** —
       `python 스크립트/dart_fetch.py --과거증설`
       앵커 시계열에 해마다 전체 재무제표가 들어 있어 현금흐름표의 「유형자산의 취득」이
       이미 있다. **새 조회가 없다.** CapEx/매출이 크게 튄 해를 찾고 그 뒤 매출이 몇 해
       만에 올라왔는지 본다. 바로 오르면 램프가 없는 회사고, 두세 해 걸리면 그 햇수가 램프다
    ③ **①도 ②도 없으면 램프를 안 건다**(첫 해부터 가동률 정상). 그리고 **그것이 낙관 쪽 가정임을
       근거 칸에 적는다** — 램프를 안 걸면 매출이 첫 해부터 정상으로 서므로 값이 커진다
  **②가 안 읽히는 경우가 있고, 그때 억지로 읽지 않는다.** 실측(SGC에너지):
  CapEx/매출이 8%를 넘은 해가 2017(8.2%)과 2020(35.3%) 둘인데, 2017 뒤는 +8.4% 뒤
  −18.0% 로 증설 효과가 안 보이고, 2020 뒤의 +1,681.7% 는 **연결범위 변화(구 삼광글라스)**
  라 증설과 무관하다. **구조 블록이 갈린 해를 넘겨 읽으면 램프가 아니라 합병을 재게 된다.**
  이럴 때는 ②를 「못 읽었다」로 적고 ① 또는 ③으로 간다
- **자본적지출은 유지분(8번 유지 CAPEX)과 프로젝트분(8번 성장 CAPEX — 프로젝트 p)을 갈라 적는다.** 시나리오 축이
  투자 기간일 때 검증행이 총액을 보면 「물량은 큰데 설비가 안 따라간다」로 오탐한다 —
  물량과 견주는 것은 유지분과 **같은 라인의 프로젝트**다(`구조.투자.프로젝트[].라인` — 검사 ㊷)

### 운전자본 규칙

- 순운전자본은 영업 관련 유동자산에서 영업 관련 유동부채를 뺀 것으로 정의한다.
  매출채권·재고자산·매입채무는 언제나 넣고,
  현금·예금·유가증권·투자부동산·차입금은 넣지 않는다
- **선급금·미수금·미지급금·미지급비용·선수금도 영업에서 생긴 것이면 넣는다.**
  결제 조건상 매기 필연적으로 생기는 것이면 운전자본, 영업과 무관하게 생긴 것이면 제외
- **계정을 통째로 넣거나 빼지 말고 해당하는 부분만 골라낸다.**
  가를 자료가 없으면 그 사실을 적고, 회전기간이 튀는지로 혼입 여부를 확인한다
- **재무상태표에 별도 표시가 없어 못 넣은 항목은 이름을 적어 보고한다**
- **계정 이름이 아니라 영업 순환에서 생겼는지로 판단해 보고한다.**
  단기차입금이 원자재 대금 결제 용도라면 매입채무 성격이므로 포함 여부를 물어본다
- 매출·매출원가를 따라 움직이지 않는 항목은 개별 변동 원인을 보고한다.
  금액이 작고 동인을 못 찾으면 증감 없음으로 두고 그 사실을 적는다
- **항목마다 변동요인을 따로 정한다.** 매출채권·선수금은 매출,
  재고자산·매입채무·선급금은 매출원가, 미지급금은 판매비와관리비, 미지급비용은 해당 비용.
  전부를 하나의 매출 대비 비율로 묶지 않는다
- **다른 회사와 비교할 때는 양쪽의 계산 범위를 같게 맞추고 그 기준을 밝힌다**
- 회전기간과 절대 잔액을 항상 같이 계산해 보고한다.
  회전기간이 개선되는데 잔액이 늘어나는 경우가 있고, 현금을 결정하는 것은 잔액이다
- 매출채권 잔액이 늘었으면 회전기간이 같이 늘었는지 확인해 보고한다.
  회전기간이 늘면서 잔액이 늘면 회수 지연 가능성을 표시한다
- **첫 예측 열의 기초잔액은 재무기준일 잔액에서 가져온다.** (날짜 둘 — 재무상태표가 있는 날이다. 평가기준일 잔액은 공시가 없다)
  실적 열이 둘뿐이면 재무기준일까지의 남은 기간이 통째로 빠진다.
  그 열은 할인 대상이 아니므로 할인기간을 비워 둔다.
  **잔액에서 굴리는 항목은 유형자산도 마찬가지다**
- **재무기준일 시점 재무제표가 아직 안 나왔으면 그 열을 「보고 시점 미도래」로 비우고,**
  기초를 직전 연말로 물린 사실과 그렇게 하면 무엇이 어긋나는지를 함께 적는다
  (재무기준일을 「평가 설정」 규칙대로 잡았으면 이 일은 생기지 않는다 — 평가기준일까지 보고서가 접수된 분기말이 재무기준일이다)
- 기말잔액과 평잔 중 무엇을 썼는지 명시하고 전 기간에 같은 기준을 적용한다
- 분기 자료로 회전기간을 계산할 때는 며칠 기준인지 명시한다
- **운전자본 회전일수 셋은 같은 자로 함께 잰다.**
  매출채권(DSO) · 재고(DIO) · 매입채무(DPO)는 서로 반대 방향으로 순운전자본을 민다.
  **하나만 고치면 이음매가 오히려 벌어진다** — 실측(SGC): 재고·매입채무만 채웠더니
  낙차가 1,902억 → 2,755억으로 커졌고, 매출채권까지 같은 자로 맞추자 607억으로 닫혔다.
  잣대는 **실적 잔액 ÷ 연환산 매출(원가) × 365** 로 통일한다. 셋 다 근거 칸에 몇 해를
  어떤 자로 쟀는지 적는다. 자체검사 ㉑ 이 이음매 낙차로 본다
- **평균을 내기 전에 튀는 해가 있는지 먼저 보고한다.**
  튀는 해가 있으면 원인이 일회성 항목인지 확인하고, 경상 잔액만으로 다시 계산한다
  **표시는 `이례표시.py` 가 한다**(2026-10-21) — A3 회전일수 · 성격별 비용 비율의 Modified Z(문턱 3.5 · 지우지 않는다). 원인 확인은 사람이 하고,
  경상 잔액으로 다시 낼 때 표시된 해를 뺀 까닭을 근거 칸에 적는다
- **경상과 비경상을 가른 경우 조정 전후 값과 사유를 함께 남긴다.**
  떼어낸 금액은 비영업자산으로 볼지 회수 시점에 유입으로 볼지 정하고, 대손 가능성도 따로 묻는다
- **회전일수를 한 시점 값으로 고정하지 않는다 — 실적 범위에서 고른다.** (2026-10-16 결정 6)
  A3 가 낸 회전일수 실적(`_raw/동인원천.json` 의 `운전자본` — 해마다 · 반기 연환산)에서 **실적 범위**를 먼저 보고 그 안에서 고른다.
  이익이 사이클을 타는 회사는 국면 표(정점 · 저점 · 평균)로 **국면별 범위**를 보고, 사이클이 없는 회사는 **몇 개년 범위**를 본다.
  근거 칸에는 **몇 개년을 썼는지 · (사이클 업종이면) 어느 국면인지 · 그 기간을 고른 까닭**을 적는다.
  한 분기를 연환산한 값 하나를 근거로 삼지 않는다 — 그 분기가 사이클이나 계절의 어느 끝인지에 따라 재고 · 채권이 크게 출렁인다.
  **국면은 이익률 수준이 아니라 사이클 신호로 가른다**(2026-10-17 S6-01) — 회계연도 매출 증감의 부호 전환(±3% 안은 평탄) 둘 이상이거나 영업이익률이
  5%p 넘게 오르내린 방향 전환 둘 이상이고, 영업이익률 폭이 10%p 이상일 때만 사이클이다. 성장 · 흑자 전환 · 구조조정처럼 추세가 한 방향인 회사는
  「구분 없음 — 몇 개년 범위」 하나이고, 앞쪽 적자 램프업 해(뒤에 흑자 셋 이상 · 그 구간 매출 성장 중앙값 20% 넘음)는 구조 단절 후보로 범위에서 뺀다
  (끊을지는 사람이). 사이클이면 영업이익률 사분위로 정점 · 저점 · 중간을 가르고, **같은 이름의 국면이 여러 구간이면 모두 합쳐** 범위를 잰다 —
  지난 사이클의 저점 관측을 버리지 않는다. 마지막 회계연도 뒤의 반기 · 분기 누계 열(연환산)도 같은 문턱으로 국면에 든다(정점이 반기 열에 있는 회사).
  **범위는 엔진이 그 칸을 읽는 자로 잰다**(S6-03) — 재고 회전 기준이 발생원가면 재고 ÷ 성과급 차감 전 발생원가(성격별 비용 줄 합 − 재고 변동 · 대체 −
  성과급 추정), 매입채무 회전 기준이 재료비및경비면 매입채무 ÷ 재료비 및 경비(성격별 원가 줄)다. A3 가 기준별 실적(`운전자본.회전기준별`)을 내고
  E 가 가정의 `구조.운전자본` 을 읽어 그 자를 판단 칸 범위로, 다른 자는 `대조`(기저 다른정의)로 둔다. 매출원가로 잰 재고일수를 발생원가 회차에
  넣으면 자가 어긋난다. 엔진 9번 22 · 23 의 실적 열도 엔진 자의 회전일수다(5번 161 · 9번 112 가 실적 열에도 선다). **엔진이 실적 열 값을 내는 해는
  그 값이 1차다**(2026-10-17 S9 이월 · S6R1-N4) — ㊺ 가 엔진 9번 실적 열을 먼저 쓰고 E · A3 는 빈 해만 채운다(0 은 확인 불가). 두 자가 2% 넘게
  다르면 ㊺ 목록에 싣는다 — 판단 칸 범위를 엔진 실적 위에서 다시 낸다
  **시나리오 · 연도별로 까는 규칙**(결정 6 의 실행 — S6-03) — 기준 = 여러 해 중앙값, 낙관 = 정점 국면 중앙값, 비관 = 연환산 매출이 앞 열보다 10% 넘게
  줄어드는 열에 저점 국면의 불리한 끝(매출채권 · 재고 최고 · 매입채무 최저), 그 밖 열은 중앙값, 영구기간 열은 세 시나리오 모두 중앙값(사이클
  평균 — 정점을 영구화하지 않는다). 보조 「골 · 회복」 같은 경로 덧은 그 경로의 하강 열에 같은 규칙으로 182(재고)를 덮는다. 다른 규칙을 쓰면 근거에 까닭을 적는다.
  **첫 예측 열은 기준일 잔액과 잇는다**(2026-10-22) — 첫 열의 연환산 매출이 실적 열의 연환산(반기면 반기 × 2)과 크게 다르면(매출 급증 · 급감 국면)
  실적 자의 회전일수(중앙값 포함)를 첫 열에 곱해도 잔액이 매출 변화만큼 뛰어 그 낙차가 한 열의 현금으로 선다. 그때 첫 열은 이음을 지키는 일수 —
  기준일 잔액 ÷ 첫 열 연환산 매출(원가) × 365, 대개 최근 분기 연환산으로 잰 회전 — 로 두고 위 규칙은 다음 열부터 건다. 자체검사 ㉑ 이 낙차 경보에
  그 일수를 함께 낸다(실측: 메모리 회사의 첫 열 연환산 매출이 반기 × 2 의 1.4배 — 중앙값을 첫 열에 걸자 낙차가 연환산 매출의 2.3% → 6%)
  E 의 판단 칸은 이 규칙을 `불리방향`(178 · 182 · 190 높음 · 186 낮음)과 `시나리오권고끝`(비관 = 저점 국면의 불리한 끝 · 낙관 = 정점 국면의 유리한 끝)으로
  낸다(S6R1-N8) — 범위 안의 유리한 값을 비관으로 쓰지 않는다
- **회전일수는 시나리오와 연동한다.** 비관 경로(골 · 회복 같은 보조 시나리오 포함)에서는 **수요가 꺾인 기간의 실적 범위**를 쓴다 —
  수요가 꺾이면 재고가 쌓이고 회수가 늦어져 회전일수가 늘고, 그 동학이 비관의 현금흐름을 깎는다.
  **검사 ㊺(운전자본 시나리오 연동 — 코드가 정본)** 는 세 시나리오 · 전 열이 한 값일 때만 본다. A3 국면이 **사이클**인 회사면 같은 값만으로 경보,
  근거가 한 분기 연환산 · 엔진 자의 실적 범위 밖 · 정점 국면(반기 열 포함) 값과 같음도 경보다. 사이클이 아닌 회사(성장 · 안정 — 몇 개년 정상 수준
  하나로 두는 것은 정상화의 기본이다)는 「몇 개년 범위에서 골랐다」를 근거에 적으라는 목록이다. 190(기타 순운전자본 — 선수금 · 계약부채 ·
  미지급 비용이 여기 든다)도 같은 규칙으로 본다(S6-04).
- **업종에 따라 볼 노드가 다르다 — 없는 노드는 「해당 없음」이다.**
  · 재고가 없는 서비스 · 소프트웨어 · 플랫폼은 재고일수 노드가 「해당 없음」이고 매출채권 · 매입채무(미지급 비용) 쪽만 본다.
    재고 ÷ 매출이 모든 해 0.5% 미만이면 「해당 없음 — 비중 미미」다(S6-06). 미지급 비용(미국 AccruedLiabilities + EmployeeRelated ·
    국내 미지급비용)은 판관비 대비 일수로 대조 노드를 둔다 — 엔진에서는 190 안이다
  · 선수금 · 계약부채가 큰 업종(구독 · 수주)은 회전일수 대신 **매출 대비 비율**로 세우고 아래 「수주산업은 정률로 묶지 않는다」와
    검사 ㊳ 을 따른다. **엔진의 자리는 190(기타 순운전자본 — 13번 14 + 15 − 35 − 36 − 40 − 43 ÷ 매출, 자산 부호)이다** — 계약부채(13번 43)는
    190 안에서 음수로 든다. 선수금 · 계약부채 ÷ 매출(양수 총액)을 190 범위로 쓰면 매출의 수십 %를 자산으로 얹는다(S6-02). E 는 190 판단 칸을
    190 의 자로 내고 선수금 비율은 대조로만 싣는다
  · **계약부채 · 선수금 표준 태그가 없다고 「해당 없음」으로 적지 않는다**(S6-02) — 선수 업종(구독 · 게임 · 플랫폼 · 수주)이거나 기타유동부채가
    매출의 1% 이상이면 「확인 불가 — 주석에서 기타유동부채 · 기타지급채무의 구성(계약부채 · 선수수익 · 이연수익 · 예수금 · 정산채무)을 연다」이다.
    플랫폼의 정산 채무(예수금)는 동인이 매출이 아니라 거래액이다 — `사업지표.거래액` 이 있으면 정산 채무 ÷ 거래액을 근거로 190 을 고른다.
    **유형이 플랫폼 · 핀테크(A3 유형 판정 「플랫폼 · 중개」 · 「금융」)이거나 계정이 예수금 꼴이면 ㊳ 은 수주 문장 대신 「예수금은 운전자본인가 금융 부채인가」를
    묻는다**(S10R1-N6) — 고객 자금과 짝인 예수금은 순차입금 쪽(현금성과 상계)이 맞을 수 있고, 운전자본으로 두면 거래액 성장분의 예수금 증가가 해마다 FCFF 를 늘린다
    **금융 부문 예수금 · 금융 차입은 판단으로 정한다(1.1.2 — 가정 `관측.예수금처리`).** 판정 기준: 이자를 지급하고 만기가 있으면 이자부부채,
    고객 자금과 짝인 현금성자산이 따로 묶여 있으면 현금 상계(둘 다 브리지에서 빼거나 둘 다 넣는다), 영업 거래의 결제 대기금이면 영업부채(운전자본).
    기본값을 조용히 넣지 않는다 — `{처리: 영업부채 | 이자부부채 | 현금 상계, 근거, 값영향(다른 처리의 주당가치)}` 를 적고, 예수금을 차입금 줄에 넣었으면
    계정 이름도 그대로 둔다(「단기차입금」 에 섞지 않는다)
  · 미국 서식(Accounts receivable · Inventories · Accounts payable · Deferred revenue)도 같은 노드로 읽는다. 매입채무만 따로 낸 태그가 끊긴 해
    (회사가 AccountsPayableAndOtherAccruedLiabilitiesCurrent 로 갈아탄 해)와 국내 「매입채무 및 기타채무 · 매출채권 및 기타채권」 묶음 태그는
    「묶음 — 주석 미분리」를 달고 기저 다른범위로 둔다(S6-06)
  해당 노드가 없으면 ㊺ 는 경보 없이 건너뛰고 「해당 없음」 목록에 한 줄만 남긴다.
  예: 설비 집약 제조(메모리 반도체 — 2Q26 한 분기 × 4 로 잰 DSO 55.0 · DIO 115.8 · DPO 35.1일을 세 시나리오 전 열에 고정했는데
  그 분기가 영업이익률 76% 의 정점이었고, 하강기의 재고일수 증가가 비관 · 「골·회복」 경로에서 빠졌다 — 교수 리뷰 나-5) /
  구독 소프트웨어(이연수익이 매출보다 먼저 들어오므로 갱신율이 꺾이는 비관에서 선수금 비율이 준다) /
  유통(재고일수가 판촉 · 재고 정리 국면에서 갈린다)
- 예측기간 회전기간은 시나리오마다 **연도별로 깔고** 근거를 적는다(가정 178 · 182 · 186 의 시나리오 줄).
  과거 범위 / 바뀐 정책 반영 / 동종기업·업계 관행(C2 의 `운영지표` → `관측.운영동종` — 검사 ㊼) 중 무엇인지 밝힌다
- 정책 변경을 반영해 잔액이 한 해에 크게 움직이면 그 사실을 표시한다
- 재고자산 평가손실과 환입을 주석에서 찾아 별도로 보고한다.
  환입은 매출원가를 줄이므로 Normalization 대상이다
- 운전자본 증감은 매출 가정에 수식으로 연결한다. 값으로 적지 않는다.
  부호를 확인한다. 운전자본이 늘면 현금은 나간다

- **「기타 유동부채」류 묶음 계정은 통째로 넣지 않는다.** 그 안에 세금(한 자리에서만
  센다)과 리스부채(이자부부채)가 섞여 있는 회사가 많다 — 주석으로 갈라 각자의 행에 넣는다
- **13번 행은 넷 가운데 한 자리에만 선다 — 경계 표**(2026-10-17 S6-05). 순운전자본(9번 — 10 · 11 · 34 · 기타 = 사용이면 13) · 이자부부채(11번 D30) ·
  부채성 브리지(11번 36 · 37 · 시점가정 218) · 영업 밖 제외(+ 까닭).

  | 13번 행(예) | 자리 | 까닭 |
  |---|---|---|
  | 미지급금 가운데 설비 대금 | 브리지 218(다음 해 지급) 또는 CAPEX 시차 | 영업 순환이 아니라 투자 지급이다 |
  | 미지급금 · 미지급비용(영업분) · 예수금 · 계약부채 · 선수금 | 운전자본(190 — 기타 = 사용) | 매기 필연적으로 생긴다 |
  | 판매보증 충당부채(유동) | 운전자본(190) | 매출을 따라 생긴다 |
  | 복구 · 소송 충당부채 · 순확정급여부채 | 부채성 브리지(세후 — 비용이 세금을 줄이므로 × (1 − 한계세율)) | 영업 순환이 아니고 언젠가 나간다 |
  | 장기미지급금(이자부) · 리스부채 | 이자부부채(D — 장기미지급금은 원천 111, S7-10) | 이자부부채(D) 판정 규칙 |
  | 당기법인세 자산 · 부채 | 미지급 항목(법인세 — 9번 2m*) 또는 세 한 자리 | 법인세 규칙 |

  **기타 = 미사용이면 기준일 잔액(14 + 15 − 35 − 36 − 40 − 43)이 9번에 서지 않는다** — 그 행들을 218 근거에서 처리(브리지 · 이자부부채 · 제외 + 까닭)하지
  않으면 자체검사 ㉑ 이 경보한다. 기타 = 사용이면 190 실적 자에 든 행(충당부채 · 미지급금 …)을 218 이 또 더하고 빼는지(두 번) ㉑ 이 본다
- **매출을 따라 움직이는 비유동 항목**(보증충당·이연매출 비유동 등)은 넣은 경우와 뺀
  경우의 비율 차이를 함께 보고하고 어느 쪽을 쓸지는 사람이 정한다. 순운전자본의 유동
  기준 정의가 답을 주지 않는 자리다

- **수주산업은 정률로 묶지 않는다 — 계약자산·계약부채를 각자의 동인에 건다.**
  *(2026-09-09 신설. 한화오션 3차 · 분석적 검토 지적.)*
  진행률(투입법)로 수익을 인식하는 회사는 운전자본이 매출채권·재고가 아니라
  **계약자산(미청구공사)과 계약부채(선수금)**에 있다. 이 둘은 매출을 따라가지 않는다.
    · **계약자산은 수주잔고에 비례한다** — 진행 중인 공사가 많을수록 청구 못 한 몫이 쌓인다
    · **계약부채는 신규 수주에 비례한다** — 계약 시점에 선수금이 들어온다
    · 나머지(매출채권·재고−매입채무)만 매출에 비례한다
  **이 셋을 매출 대비 한 비율로 묶으면 헤비테일(Heavy-tail)이 통째로 소거된다.**
  수주가 꺾이는 세계에서는 선수금 유입이 마르는데 진행 중 공사의 미청구공사는 남아
  **운전자본 부담이 오히려 늘어난다.** 정률이면 세 시나리오가 같은 비율을 갖게 되어
  그 절벽을 못 잡는다 — 실측(한화오션): 정률 22.86% 를 셋으로 가르자 비관의 매출 대비
  운전자본이 25.6% 로 기준(21.5%)보다 높아졌다.
  **엔진의 190행은 열별 배열이다** — 열마다 다른 비율을 넣으면 이 동태가 그대로 실린다.
  수준(레벨)을 먼저 세우고 그 열의 연환산 매출로 나눠 비율을 만든다.
  **회전일수(178·182·186)를 0 으로 두는 회사라면 190 이 넷을 다 받아야 이음매가 닫힌다** —
  가정 190 에 그 값을 시나리오 줄마다 그대로 적는다(v13 은 190 에 제안값 수식을 두지 않는다 — 덮을 일이 없다)

### 법인세 규칙

- 세후영업이익은 영업이익에 세율을 적용해 구한다.
  **손익계산서의 법인세비용이나 그 실효세율을 그대로 쓰지 않는다.**
  영업 밖에서 생긴 손익에 붙은 세금이 섞인다
- **추정 영업이익을 과세소득으로 두는 것은 가정이다.** 그 사실을 보고에 적는다
- 법인세는 발생한 기간에 현금이 나가는 것으로 둔다.
  미지급법인세의 시차는 조정하지 않고, 운전자본에도 넣지 않는다.
  예외는 기준일 잔액이 커서 지급 시차가 값을 움직이는 회사다 — `구조.운전자본.미지급항목[]` 에 발생 = 법인세 항목을
  선언하면 9번이 기준일 잔액의 지급과 당기 발생분의 지급 시점을 굴린다. 그때는 선언한 까닭과 잔액의 원천을 적는다
- **세 가지 세율을 각각 계산해 보고한다.**
  실효세율(법인세비용 ÷ 세전이익), 현금유효세율(납부액 ÷ 세전이익), 한계세율(법령)
- **한계세율은 법령 원문에서 확인한다.** 국내는 법인세법 제55조와 지방세법 제103조의20.
  미국은 26 U.S.C. §11(b)의 21%에 10-K 유효세율 조정표의 주세·해외 순효과를 얹는다.
  그 밖의 나라는 그 나라 세법 원문으로 가고, 못 찾으면 확인 불가로 적는다.
  시행일과 부칙 적용례를 함께 확인하고, 법인지방소득세를 법인세액의 10%로 계산하지 않는다
- 본점 소재지 조례의 가감 여부를 확인해 보고한다
- **세율 경로는 공제 자료가 있느냐로 먼저 가른다.** (2026-10-16 결정 9)
  공제 자료(법인세 주석의 세액공제 · 이월 세액공제 잔액 · 연구개발 · 투자 공제 제도)가 있으면
  **「법정세율 + 공제 따로」가 기본이다** — A-196 = 법정세율(지방세 포함), 세액공제는 A-200(투자세액공제율) ·
  A-940(그 밖의 세액공제 — `구조.법인세.그밖의공제 = 예`) · `구조.법인세.공제구분 = 가름` 이면 A-942 · 943(연구개발비의 매출액 대비 비율 ·
  연구개발 세액공제율)에 따로 적고, 이월이 있으면 `구조.법인세.세액공제이월 = 예` + A-941(재무기준일 이월 세액공제 — 예측 시작 시점 잔액 · 원천 580).
  한도율은 시점가정 208 이다. 실효세율 하나에 공제를 접어 넣으면 공제가 끝나는 해를 모형이 모른다.
  실측(하이닉스): A-196 = 법정 27.5% 전 열 · A-200 = 16.56%(2029년까지) — 검토의견 R-25 가 아래 「실효 → 한계 수렴」과의
  정의 차이를 밝혔다.
  **공제 자료가 없으면 아래 수렴 경로로 간다.**
- **공제 자료가 없으면 예측기간은 실효세율에서 출발해 한계세율로 수렴시키고, 영구기간은 한계세율을 쓴다**
  (`구조.법인세.결손금처리 = 세율수렴` 류). 수렴 연수의 근거로 이연법인세자산 잔액의 소진 속도를 함께 보고한다.
  수렴 없이 전 기간 고정으로 가려면 그 이유를 적고 **사람의 확인을 받는다**.
  **관측 실효세율의 절반 이상이 음수·무의미(세전손실인데 납부)인 회사는 수렴 검증이
  해당 없음이다** — 한계세율 고정 + 사유 기재로 간다. 손실 주체와 납부 주체가
  다른 다국적 회사가 그 자리다
- **이월결손금이 크면 둘 중 하나만 쓴다.** ① 결손금 금액 행(세금 0 구간을 명시적으로
  태움) ② 세율 수렴 근사(결손금 효과를 낮은 출발 세율에 접음). 둘을 같이 쓰면
  이중 반영이고, 정직한 ①은 「마지막 열 = 한계세율」 검증과 부딪히므로
  **어느 쪽을 골랐는지 적고 `구조.법인세.결손금처리`(세율수렴 · 결손금금액 · 세율수렴_예측결손이월)로 고른다**
- **지주 소재국과 이익 발생국의 한계세율이 갈리면**(예: 미국 지주 + 한·일 사업)
  그 선택을 멈춤 문항에 올린다
- **한계세율 후보가 갈리면(세액공제 포함/제외 등) 그 선택은 멈춤 문항에 올린다.**
  스스로 「이 자리는 사람이 고른다」고 적은 값을 모델이 골라 놓고 지나가지 않는다
- **유사기업을 벗길 때와 대상회사에 입힐 때 소재국이 같으면 같은 세율을 쓴다.**
  다르게 쓰면 무차입·재차입이 세율 차이만큼 뒤틀린다. 다르게 써야 할 이유가 있으면 적는다
- 이월결손금과 세액공제의 잔액·이월 기간·연간 공제한도를 확인해 보고한다.
  **한도와 기간은 법령을 직접 확인한다**. 엔진의 예측 결손 이월(`결손금처리 = 세율수렴_예측결손이월`)은 공제한도율이 비면 **법령 기본 —
  대기업 80% · 중소기업 100%**(법인세법 제13조① — `관측.이월결손금.중소기업 = 예` 면 100%, S6-09)다 — **관할로 가른다**(S6R2-N10: 미국 연방 80% ·
  중소 구분 없음 · 주 규칙은 사람이, 관할을 모르면 80% 에 「관할 확인 불가」 — `관측.이월결손금.관할` · 메타.표시통화). 예측 열에 영업손실이 있는데
  `세율수렴` 이면 그 손실이 다음 흑자 해로 넘어가지 않는다 — 자체검사 ⑪ 이 예측결손이월을 권한다. **엔진 기본은 `세율수렴_예측결손이월` 이다**
  (2026-10-17 S6 결정 ① — 조건 S6R1-N2 · N3 이 닫혀 적용. 예측 열에 손실이 없으면 값은 세율수렴과 같다 · 템플릿 셋과 E 의 구조 초안도 이 값).
  과거 결손금 잔액은 여전히 196 세율 경로나 204 결손금금액으로 사람이 담는다(둘을 같이 쓰면 이중 반영)
- **도구가 법인세 재료를 낸다**(2026-10-17 S6-07). A3 `법인세` 블록 — 해마다 실효세율(법인세비용 ÷ 세전이익) · 현금유효세율(법인세 납부 ÷ 세전이익) ·
  이연법인세자산 · 부채 · (미국) 이월결손금 · 평가충당금 · 미인식 세무효익 · 이월 세액공제(원천 580) · 세율 조정표 공제 줄(연구개발 · 외국 세율차 · 주세 · FDII),
  (국내) 연결 주석 「법인세」의 세액공제 · 결손금 · 최저한세 · 글로벌 최저한세 후보 줄. E `법인세` 노드가 결정 9 의 갈래(공제 자료가 있으면 법정 + 공제 따로,
  없으면 실효 → 한계 수렴, 실효의 절반 이상이 무의미면 한계 고정)를 판정하고 판단 칸(196 첫 열 · 수렴 연수 = 이연법인세자산 ÷ 법인세 납부 · 204)을 기저와 낸다
- **연구개발 공제가 따로 공시되면 `공제구분 = 가름` 이 기본이다**(S6-08 · K9). 세액공제 발생액 ÷ (유형 + 무형 취득)의 합산 실측율은 연구개발 공제를
  CAPEX 에 싣는다 — CAPEX 가 커지면 연구개발 몫도 따라 분다. 합산은 「구분 공시 없음」일 때의 대체이고, 그때 근거 200 에 연구개발 몫의 판단을 적는다.
  **투자세액공제의 추가공제**(직전 3년 평균 초과분 × 추가율 · 기본공제 2배 한도 — 조특법 제24조①)는 엔진에 줄이 없다 — 200 을 열마다 「기본율 + 추가 환산율」로
  적거나 넣지 않은 까닭을 근거 200 에 적는다(자체검사 ⑭ 가 3년 평균을 넘는 열을 목록으로 낸다)
  **검산은 구조 키로 한다**(2026-10-17 S9 이월 · S6-08) — `관측.투자세액공제` = {"기본율", "추가율", "근거"} 를 적으면 자체검사 ⑭ 가 열마다
  기대 200 = 기본율 + min(추가율 × max(0, CAPEX − 직전 3년 평균) ÷ CAPEX, 기본율 × 2)를 셈해 0.5%p 넘게 다르면 경보(기대 값과 함께)를 낸다
- **조문은 `스크립트/조문조회.py` 로 1차 원문을 먼저 연다**(S6-08) — 법제처 DRF(환경변수 `LAW_OC`)로 기준일에 시행 중인 판의 조문 본문을 받아
  `_raw/조문_{법령}_{조}.json` 에 남긴다. 1차 원문이 있으면 2차 매체(기사 · 해설)로 확인상태를 올리지 않는다
- **한계세율을 법령 세율표와 대조한다**(S6-10) — 국내는 자체검사 ⑭ 가 `한계세율.py` 표(평가기준일까지 공포된 판 · 사업연도 개시일)를 영구기간 열
  영업이익으로 조회해 196 영구 열과 견준다(다르면 경보 — 조례 가감 · 감면 · 국가별 까닭을 근거 196 에 적으면 목록). WACC 한계세율과 196 영구 열이
  다르면 경보다. 세액공제 한도율(시점가정 208)은 **구간별**이다 — 평균 법인세율(국세) − 최저한세율(조특법 제132조① 구간 · 중소기업 7%) —
  `한계세율.py 한도율` 이 낸다. 중소기업의 연구개발 세액공제(제10조)는 최저한세 대상이 아니다 — `구조.법인세.연구개발공제한도 = 한도밖`
  (공제구분 = 가름일 때)이면 엔진이 118 을 한도(114) 밖에서 산출세액(12)까지 쓴다(S6 결정 ④ · S8 개선 1)
- **다국적 · 공제가 큰 회사는 글로벌 최저한세를 본다**(S6-12). 법인세 주석의 글로벌 최저한세(필라2) 공시를 확인하고, 공제로 실효세율이 15% 아래로 가는
  열이 있으면 추가세액 노출을 근거 196 · 멈춤 문항 후보로 올린다(값은 사람이 정한다 — E 법인세 노드가 주의에 싣는다).
  **미국은 연방 21% 에 주세 · 해외 소득 · FDII(수출 무형 소득 감면) · CAMT(15% 최저세)를 소재국 · 소득별 이익 몫으로 가중한 한계세율**을 쓰고 그 구성을
  근거 196 에 적는다. 일반 사업 공제의 한도(§38(c))는 세액의 일부만 쓸 수 있다 — 208 을 1(한도 없음)로 두면 공제가 과대하다.
  **미국 208 기본값 = §38(c) 근사 0.75 × 연방세율 = 15.75%**(`한계세율.py 한도율 --관할 US` — S6 결정 ②). 잠정 최저세(CAMT · AMT)가 걸리면 고친다
- **WACC의 타인자본비용 세후 환산에 쓰는 세율과 같은 값을 쓴다**
- 세율은 가정 시트 한 줄에만 두고 계산 시트는 그 줄을 참조한다

## 장별 입력 규칙 — 예측기간

### 예측기간 규칙

**길이와 연장**

- **기본값은 5년, 상한은 10년이다.** 5년은 한국 외부평가 실무의 관행값이고 10년은
  다모다란의 이론 상한이다. 연장은 기본값에서 출발해 **근거만큼만** 늘린다 —
  10년에서 출발해 줄여 오지 않는다
- 재무기준일이 기중이면 첫 열은 잔여 기간(반기 등)으로 두고 연도별로 이어 붙인다(열은 재무기준일로 선다 — 날짜 둘. 평가기준일이 그 뒤여도
  첫 예측 열은 재무기준일 다음 날부터 결산일까지다. 그 사이에 나온 잠정실적 · 가이던스는 이 열 추정의 근거다).
  **첫 열이 반기이면 그 열의 금액도 반기치로 넣는다.**
  회전기간의 분모, 회사가 발표한 연간 계획, 연간 기준 비율을 그대로 넣지 않는다
- **잔여 기간 열 매출이 0 이하면 그 판은 값이 아니다**(2026-10-18 S10R1-N1). 잔여 열 매출 = 연간 기준 금액 − 누계 실적이고 잔여 열 증가율은
  **그 회계연도 전체의 전년 대비**다. 누계 실적이 이미 「전년 × (1 + 증가율)」을 넘은 회사(신작 출시 · 수주 몰림 · 계절성 · 고성장 — 예: 상반기에
  전년 연간의 1.4배를 판 회사)는 기본 증가율로 잔여 열이 음수가 된다. 자체검사 ⑮ 가 **오류**(15번 C-15 와 같은 판정 — 0 이하 기간 수)로 막고,
  연환산비(잔여 연환산 ÷ 누계 연환산)가 자 밖이면 경보(검토 R-166)다 — A2 전년 동기가 있으면 **작년 같은 비율 ± 50%**(계절성은 회사마다 다르다 — N6-f · 2026-10-18 결정),
  없으면 유형 무관 0.5~2.0. 고치는 길은 셋이고 사람이 고른다 — ① 전년 동기 대비(잔여 = 전년 같은
  기간 × (1 + g)) ② 누계 추세 연장(잔여 = 누계 × 기간 비례 × (1 + g)) ③ 금액 직접(가이던스 · 출시 · 수주 일정). `python 스크립트/잔여기간.py 가정.json`
  이 세 길의 환산을 보이고 `--경로 … --율 … --적기` 가 12번 잔여 열에 **회계연도 전년 대비 율로 환산해** 적는다(엔진 · 워크북 식은 그대로 —
  스위치 `관측.잔여기간` 이 없으면 옛 값 그대로다. `--적기` 는 고치기 전의 율을 `원래율` 에 담고 `--경로 연간 --적기` 가 그것으로 12번 잔여 열을 되돌린다 — 끄면 옛 값이다(S10R2-N3). 켜져 있는 동안 보기 · 문항의 전년 동기 g 기본은 고른 율이다 — 지금 율은 환산 율이라 g 로 다시 쓰지 않는다).
  **구분별 누계 회차(13번 86~91 의 누계 열이 있는 회차)는 구분마다 환산한다**(S10R2-N2 — 2026-10-18 손개입 개선 1). 엔진이 구분마다 「연간 기준 − 그 구분 누계」를
  빼므로 한 G 로는 출시 · 수주가 몰린 구분만 음수로 남는다. `--구분 "s=경로:율"` 로 구분마다 길 · 율을 달리 주고(`--구분` 이 없으면 증가율 구분 전부), 구분별 전년 동기
  (A2 `전년동기.원천.86~91`)가 없으면 합계 × 전년 매출 비중으로 가르고 `관측.잔여기간.구분[s].출처` 에 적는다. 수준 · 합계 구분은 건드리지 않고 `건너뜀` 에 까닭을 적는다.
  A2 `원천_조립*.json` 의 `기준일` 이 가정 재무기준일(없으면 평가기준일 — 날짜 둘)과 다르면 그 파일의 전년 동기를 쓰지 않고 멈춘다(N6-b). 1분기 보고서(11013)는 `frmtrm_add_amount` 가 비면
  `frmtrm_amount`(전년 1분기 3개월 = 누계)로 떨어진다 — 반기 · 3분기는 그 칸이 누계가 아니라 떨어지지 않는다. 거친 바퀴가 같은 물음을 순위 밖 문항(`잔여기간문항`)으로 싣고, `--적기` 가 멈춤기록에
  그 답을 남겨 넘긴 몫 장부가 문항을 닫는다.
  전년 동기 누계는 A2 가 반기 응답의 `frmtrm_add_amount` 로 `원천_조립.json` 의 `전년동기` 에 낸다(새로 조회하지 않는다)
- **할인기간은 각 열 기간의 한가운데로 두되 영구가치만 기간의 끝으로 둔다.**
  마지막 예측 열의 할인기간을 영구가치에 그대로 쓰지 않는다. `스위치.영구가치할인시점 = 기말` 이 이 규칙이고 템플릿 · 예시의 값이다(2026-10-17 S8-03).
  「기중」이면 영구가치를 반년 앞당겨(마지막 흐름의 기중 할인 연수로) 할인해 값이 부푼다 — 자체검사 ④ 가 경보하고(기말 흐름 + 기중 영구가치는 오류),
  엔진 요약 `다른할인시점차` 가 「다른 시점이면 ±x%」 를 싣는다(실측: 기본형 예시 −2.9% · 설비 제조 참조 −1.4%)
- **연장은 트리거 넷 중 하나가 사실로 확인될 때만 검토한다.**
  각 트리거는 「왜 5년차가 영구화될 수 없는가」의 답이다.
    T1 명시적 수명 — 특허·면허·계약의 잔여기간이 5년을 넘고, 만료가 실적을 계단식으로 바꾼다
    T2 투자–회수 시차 — 확정된 대규모 자본적지출의 매출 전환이 5년 밖에 있다
    T3 수렴 미완 — 마진·투하자본이익률이 성숙 동종 수준에 닿는 데 5년으로 모자란다
    T4 전환 미완 — 5년차에도 FCFF가 음수이거나 갓 흑자다
  트리거가 걸려도 **연장 구간(6~10년차)을 채울 근거 자료**(가이던스·수주잔고·만료 일정·
  성숙 동종 관측치)가 있어야 늘린다. 없으면 늘리지 않고 그 사실을 평가의 한계로 적는다.
  둘 이상 걸리면 전부 적되 **가장 늦게 풀리는 트리거가 길이를 정한다**
- **연장 트리거 감사(1.1.5 — `안정성장.연장감사` · 자체검사 56 · R-171).** 마지막 예측 해의 성장 낙차(매출 증가율 − g)가 2%p 를 넘고 그 해
  평균 ROIC ÷ WACC 가 1.5배를 넘는데(설정 — 안정성장 ① · 옛 ④ 문턱) 상세 추정이 기본 5년 · 수렴 0 이면 경보한다. 「5년차가 영구화될 수 있는가」 를 숫자로
  다시 묻는 자리다(T3 수렴 미완의 수치 표지). `연장.py` 후보표를 보고 늘리거나, 늘리지 않는 근거(마지막 해 성장이 영구로 가는 길 · 초과수익의 해자)를
  검토의견에 적는다. **기본 예측기간은 바꾸지 않는다** — 트리거가 서도 연장 구간을 채울 근거 자료가 있어야 늘린다는 위 조문은 그대로다
- **연장 사유로 인정하지 않는 것 넷.**
  ① 영구가치 비중이 높다 — 비중은 기간만 늘려도 가치가 그대로인 채 기계적으로 낮아진다.
     신호일 뿐 사유가 아니다. 원인을 지목한 결과가 트리거에 해당할 때만 그 트리거로 늘린다
  ② 밸류가 안 나온다 — 결과를 보고 기간을 만지는 것은 편향 조작이다. 성장기간 늘리기는
     가치를 부풀리는 손잡이의 1번이다
  ③ 투자자의 보유 예정 기간 — 보유기간과 회사의 안정성장 도달 시점은 무관하다
  ④ 외부 전망 자료 없이 성장률만 곱해 늘리기
- **길이 결정.** T1이면 준기계적이다 — 수명 만료 연도 + 침식이 안정되는 기간(상한 10년).
  만료가 5년 안이면 연장 없이 침식을 5년 안에 태우고, 10년 밖이면 5년을 유지하며
  수명 위험을 영구 가정에 반영한다. T2~T4면 6~10년차 각각에 안정성장 네 기준을 대는
  **대조표**를 만들고 트리거별 보조 판정을 겹친다 —
  T2는 그 투자의 램프업이 완료되는 해 이후, T3는 마진·투하자본이익률이 종착값에 닿는 해,
  T4는 FCFF 흑자 전환 + 최소 2년.
  **후보 연수·대조표·근거를 사람에게 제시하고 확정받는다. 모델이 연수를 스스로 확정하지 않는다.**
  확정 연수와 근거는 평가 설정에 적는다.
  **대조표는 `python 스크립트/연장.py <가정.json> --사유 T2 --낼 _raw/연장` 이 낸다**(S8-01) — 6~10년 사본을 둔화 층(아래)으로 채우고 연수마다
  세 시나리오의 주당가치 · 연장 전후 차 · 영구가치 비중 · 네 기준 · 마지막 해 FCFF 를 한 표로 낸다. 사본에는 249(연장 전) · 250(연장 후)을 채운다.
  T1 은 `구조.매출구분[].수명`(만료연도 · 잔존비율 · 침식연수 · 종류 · 출처)으로 선언한다 — 만료 + 침식이 창 밖이면 ㉝ 가 T1 경보,
  창 안이면 영구기간 열 매출이 잔존 × 성장으로 섰는지 대조한다(외부 제약 F 의 `계약시한[]` 이 재료다). `연장.py` 는 만료 뒤 해에 침식을 싣는다.
  **예측 열을 늘리고 칸을 비워 두면 엔진이 오류로 멈춘다** — 율 · 비율 · 수준 줄의 예측 열 빈칸은 0 이 아니다. 빈칸이 뜻을 가진 줄(금액 —
  빈칸 = 0 · 규칙 — 엔진이 채운다 · 대조 — 값에 안 쓴다)은 **번호 범위가 아니라 줄의 종류로** 가른다 — 시트 함수 파일 머리의 `빈칸뜻`
  등록(`엔진/등록.py` · `엔진/스키마.py 빈칸뜻`). 실측(리뷰): 수렴 열 다섯을 비운 채 붙이자 원가가 0 이 되어 주당 19,291 → 70,445원이 오류 없이 나왔다.
  재리뷰 실측: 범위로 가르던 판은 대조 줄 범위에 든 구분 2 가동률(298)과 무형 취득 ÷ 매출(867)을 금액으로 빼서, 298 한 열을 비우자
  주당 62,729 → 2,041원이 오류 없이 나왔다. **TV 칸을 곱으로 읽는 줄의 TV 빈칸도 오류다**(2026-10-17 S8R2-N1) — 비율 · 계수 원가 줄(매출액비율 ·
  설비 계수 · 지표 계수)뿐 아니라 상각률(156) · 무형상각률(164) · 무형상각 금액(856) · 상각 배분(168 · 172) · 유지율(850) · 유지 CAPEX ÷ 매출(851) ·
  무형 취득(160 · 867) · 유지 CAPEX 직접(148) · 퇴직급여율(511) · 복리후생비율(512) · 성과급 지급률(510) · 인건비율(520) · 인건비 배분(134 · 138 · 142) ·
  연동 배율(54s) 가운데 **그 구조에서 엔진이 TV 칸을 곱하는 줄**(시트 함수 파일의 `TV필수(구)` — `등록.TV필수전부`)은 예측 열에 값을 적은 시나리오의
  TV 가 비면 스키마 오류다. 엔진이 영구기간 열에서 TV 칸을 곱해 빈칸이면 영구기간 값이 0 이 된다(실측: 기본형 예시 80 의 TV 를 지우자 주당
  18,726 → 67,598원 · 156 +29.9% · 설비형 850 +97.0% — 엔진 오류 없이). 나머지 율 줄은 TV 빈칸에 규약이 있다 — 판매량 증가율 ·
  원가 수준 변동률(수준지수 = 자체)은 g, 판매단가 변동률은 0, 수렴 구분은 정상 수준. 0 이 뜻이면 0 을 적는다.
  **물가상승률(106) · 임금상승률(504)은 규약이 없다** — 물가연동 줄(수준지수 소비자물가 · 임금 · 인력)과 인원 방식 인건비가 TV 칸을 그대로 곱하므로
  TV 필수 줄이다(빈칸이면 영구 첫해에 실질 고정비 · 임금이 g 만큼 깎인 채 영구화된다 — 실측: 기본형 예시 106 +0.6% · 504 +1.9%)
- **10년까지 늘려도 네 기준이 안 차면 기간 문제가 아니라 서사 문제다.**
  연장을 멈추고 시나리오를 가른다. T2인데 회수 경로를 숫자로 세울 근거가 없는 경우,
  T1·T2 연장인데 전후 가치 변화가 ±5% 안인 경우도 같다 — 값을 풀려던 연장이 값을 못 푼 것이다.
  시나리오는 문제의 축을 두고 갈라 세 값을 나란히 보고한다(확률 가중 없음)

**연장 구간 세우기**

- **늘린 구간은 상세 층의 해상도로 세우지 않는다. 둔화 층으로 간다.**
  v13 에서 그 세 줄은 **매출 증가율 · 원가 줄 비율(또는 계수) · 성장 CAPEX 규칙**이다 — 영업이익률은 원가 줄의 결과라 「마진 한 줄」이
  없다(S8-01). 셋을 종착값까지 일정한 걸음으로 내린다(`기간.상세추정연수` · `기간.수렴연수` — 상세 + 수렴이 5년을 넘으면
  `기간.연장사유` 가 필수다). 종착은 그 줄의 영구기간(TV) 칸 — 판매량 증가율은 비우면 영구성장률, 원가 줄 비율은 정상 수준(성숙 동종 ·
  사이클 평균에 닿는 값), 성장 CAPEX 는 영구성장률을 투하자본이익률로 나눈 값에 맞는 Sales-to-Capital(859)이다. 걸음은 직선이 기본이고
  꺾으려면 근거를 적는다. `연장.py` 가 이 규칙으로 늘린 열의 초안을 채운다(생산능력 유지 · 새 프로젝트 · 건설중 대체 같은 일회성 금액 줄은 비움 ·
  **해마다 되풀이되는 금액 줄**(시트 함수 파일의 `반복금액` — 유지 CAPEX 직접 148 · 처분 152 · 무형 취득 160 · 자산군 폐기액 82g)은 × (1 + g)^j —
  폐기액을 비우면 늘린 열에서 기준 자산군 취득원가가 유지 CAPEX 만큼 복리로 쌓여 유지 CAPEX · 상각이 뛴다(S8-01 재리뷰 2 실측: 설비형 10년
  −25.7% → −8.6%)) — 초안이다, 사람이 고친다. **표는 TV 열의 영업이익률도 다시 잰다** — 「TV OPM 밑 → 사본」 칸을 싣고, 마지막 연장 열과 TV 열의
  영업이익률 차가 0.5%p 를 넘으면 「영구 절벽 — 늘린 사본」 으로 적는다(종착 맞춤은 마지막 연장 열만 맞춘다 — 비율 밖 동인이 TV 를 움직인다).
  그래야 전후 차가 기간의 효과인지 영구 마진의 변화인지 사람이 가른다.
  초안은 종착까지 걷는다(재리뷰 S8-01 · S8R1-N1). 임금상승률 · 원가 줄 수준 변동률은 TV 칸(비면 g)으로, 859 는 g ÷ RONIC 에 맞는 값
  = 1 ÷ (세후 영업이익률 ÷ RONIC − 운전자본 ÷ 매출)으로, **비율 줄은 마지막 연장 열의 영업이익률이 종착에 닿게** 늘린 열에서 j ÷ k
  걸음으로(TV 칸은 끝 배율로 — 마지막 연장 열과 영구기간 열이 절벽 없이 잇게) 비례 조정한다. 종착의 기본은 **밑 판(늘리기 전)의 영구기간
  영업이익률**이다 — 연장은 기간을 바꾸는 일이지 영구 마진을 바꾸는 일이 아니라서, 그래야 연장 전후 차가 기간의 효과가 된다. 종착 마진
  (213 → 운영 동종 → 사이클 평균)과의 거리는 표에 같이 적고 ⑥ · 안정성장 ② 가 판정한다(`--종착 기준마진` 이면 그 마진으로 걷는다).
  비율 줄 배율이 0.5~2.0 밖이면 「닿지 못함」 으로 적는다 — 비율 밖의 동인(설비 취득원가 · 물가연동 금액이 매출보다 빨리 는다든가 생산능력을
  유지해 매출이 멈춘다)이 마진을 움직이는 판이라 늘린 열의 그 줄을 사람이 본다.
  판정 글은 셋으로 가른다 — 밑 판이 이미 네 기준을 채우면 「연장 불필요」, 늘린 판이 처음 채우는 연수가 있으면 그 연수, 10년까지 안 차면
  「서사 문제」. ④ 는 예측 끝 증분 ROIC 가 음수(이익 감소 — 마진 정상화)인 판에서 해당 없음으로 읽는다.
  지분경로가 있으면 표 머리에 「늘린 사본은 워크북 11번 111 과 갈린다」 를 싣는다(지분 배율을 늘린 축으로 다시 세워야 한다)
  **T2 연장 구간도 같다**(2026-10-17 S5-12) — 신규 프로젝트는 비우되 성장은 공짜가 아니므로 유지투자 = 상각연동에 성장규칙 = 매출자본비율(859 —
  종착 투자율 g ÷ ROIC 에 맞게)을 둔다. 「CapEx = D&A 에 성장률만 g 로」는 연장 구간의 성장을 공짜로 만든다
- **연장하면 자본비용도 같이 걷는다.** 베타는 안정기 값(1.0 또는 산업평균)으로,
  부채비율은 목표 수준으로, 타인자본비용은 안정 등급 수준으로 6년차 이후 선형 이동한다.
  마진은 성숙하는데 위험은 젊은 채로 두면 모순이다. 할인계수는 단일율 거듭제곱이 아니라
  **연도별 WACC 의 누적곱**으로 하고(`구조.할인.연도별WACC = 사용`), 영구가치의 할인과 성장률 상한 비교에는
  **마지막 해(안정기) WACC**를 쓴다. `연장.py` 는 영구 WACC 를 따로 둔 판(`구조.할인.영구WACC = 따로`)의 늘린 사본에
  연도별WACC = 사용 을 켠다(`--WACC고정` 으로 끈다)
- **T2 연장이면 회수를 명시적으로 세운다.** 연장 구간에 그 투자가 만드는 매출·마진 기여를
  판매량 줄(라인 생산능력 · 가동률 열)로 넣고, 투자 자체는 완료 후 유지 수준으로 되돌린다.
  **투자만 연장하고 회수를 안 넣으면 늘릴수록 가치가 깎이기만 한다 — 그 연장은 무효다**
- **젊은 회사 경로(도착점형)는 예측기간을 도착연도에 `도착점짓기.py` 가 맞춘다(늘리기 · 줄이기 · 경계 — 2026-10-25 Y3 · Y3-2 — 연장사유 T3 · T4).** 블록의 도착점 · 목표 마진 · 회전율이
  늘린 구간을 채울 근거 자료다. 둔화 층은 매출 · 원가 비율 · 859 를 도착점짓기가 다시 짓고 나머지 줄(회전일수 · 상각률 …)만 `연장.py` 의 `늘리기` 의 둔화 층이 채운다.
  도착연도는 사람이 블록에 적는다 — 모델이 연수를 스스로 정하지 않는다는 위 규칙과 같다(매출 분해 규칙 「젊은 회사 경로」)
  경계는 연차에 맞춘다 — 기중 재무기준일이면 잔여 기간 열이 1년차라 상세 = 앞 구간 끝 − 1(10년이면 4) · 수렴 5. 수렴 열(연도별 WACC 가 걷는 열)이
  언제나 6 ~ 10년차다 — 위 「연장하면 자본비용도 같이 걷는다」 의 6년차 이후 선형 이동과 같은 해(2026-10-25 Y3-2 · 종전에는 기중 판에서 수렴이
  넷이라 FY+7 부터 걸었다). 도착연도보다 긴 판은 `연장.py` 의 `되돌리기` 와 같은 규칙으로 줄인다

**영구 인계와 안정성장 판정**

- **연장 판정과 정상화는 다른 층이다.** 연장 확정 → 마지막 해 확정 → 그 해의
  사이클·일회성 손질(정상화) 한 번. 순서를 섞지 않는다
- **사이클은 두 군데에서 담는다.**
  ① 매출을 세울 때 단가·물량 경로가 예측기간 안에서 꺾이게 한다
  ② 마지막 해를 영구화하기 전에 정상화한다
- **안정성장 도달 여부는 넷으로 보고, 정량 문턱을 쓴다.**
    ① 매출성장률이 영구성장률 ± 2%p 안인가
    ② 영업이익률이 종착 마진과 ± 0.5%p 안인가 — **직전 해와의 차이가 아니라 종착값과의
       거리다.** 둔화 층은 걸음을 잘게 잡으면 전년 대비로는 언제나 통과한다.
       **종착은 영구기간 열이 아니다**(S8-02) — 영구기간 열은 마지막 해 × (1 + g) 라 늘 통과한다. 종착 = 12번 213(대조 기준값) →
       운영 동종 정상 영업이익률 중앙값(`관측.운영동종`) → 사이클 평균(`관측.정상화` — `정상화.py`) 차례, 셋 다 없으면 「재료 없음」
    ③ 재투자율이 영구 재투자율(g ÷ 투하자본이익률) ± 15%p 안인가
    ④ **예측 끝의 증분 ROIC ÷ 영구 RONIC(219)이 0.5~2.0 인가**(S8-05) — 증분 ROIC = 예측 끝 세 해의 ΔNOPLAT ÷ 그 앞 해들의
       순재투자. 영구 재투자율(g ÷ RONIC)이 예측 끝의 성장–재투자 다리와 이어지는지 본다. 예측 끝 성장이 재투자 없이 났으면
       (순재투자 ≤ 0) 영구에서 재투자가 되살아나는 **재투자 절벽**이다(자산 경량 · 음의 운전자본 유형 — 예: 유통 · SaaS · 플랫폼).
       평균 ROIC ÷ 자본비용은 **참고**로만 싣는다 — 높은 평균 ROIC 는 기존 자산의 해자이지 영구화 불가 사유가 아니다(다모다란 —
       새 투자의 초과수익만 0 으로 간다). 해자 근거가 있으면 219 를 WACC 위로 두는 근거로 쓴다. 자체검사 ㉝ 가 영구 FCFF ÷
       (마지막 해 FCFF × (1 + g))를 ±20% 로 재고, 민감도(Ⅵ RONIC × g)에 RONIC 두 값(= WACC · = 증분 또는 운영 동종 ROIC)의
       주당가치를 병기한다
    연구개발비 자본화를 켠 판(`구조.투자.연구개발자본화 = 예`)은 ② · ③ · ④ 를 조정 값으로 잰다 — ② 조정 영업이익률(2번 119) · ③ 조정 재투자 ÷ 조정
       세후영업이익(2번 117 ÷ 116) · ④ 투하자본에 연구자산(8번 703)을 더한 ROIC. 켠 판의 213(대조 기준값 · 종착 마진)은 자본화 기준이다
       (도착점짓기가 조정 기준으로 맞춘다 · 자체검사 ⑥ 도 영구 조정 영업이익률 2번 119 TV 로 213 과 견준다 · 2026-10-25 Y3-2)
  **이 넷은 신호다. 금지가 아니다.** 못 채운 채로 영구화해도 되고, 그때는 어느 기준을 왜
  못 채웠는지 근거 칸에 적는다. 엔진도 막지 않고 `안정성장4기준` 표에 「OK / 확인 필요」로
  낼 뿐이다. **영구가치 비중이 멀쩡해도 이 판정은 따로 돈다** — 성장이 높으면 예측기간
  현금흐름도 같이 커져 비중이 안 튀는 조합이 있다.
- **예측기간을 억지로 둔화시키지 않는다.** 예측기간은 그 회사를 세운 방식대로 끝까지 가고,
  **영구현금흐름을 구할 때만 g 를 적용해도 된다.** 실무가 그렇게 하고, 우리도 막지 않는다.
  「마지막 해 성장률이 g 와 멀면 반드시 늘려서 걸어 내려와야 한다」로 읽지 않는다 —
  둔화 층은 **연장 트리거가 성립해 실제로 늘릴 때만** 쓰는 층이다(29·30행 표 참조).
  그 불연속이 값을 얼마나 해치느냐는 우리 모델에서 이미 대부분 막혀 있다:
  **영구 재투자율이 `g ÷ ROIC` 로 다시 계산되므로**, 고성장 해의 큰 재투자를 그대로
  영구화하는 일도, 반대로 고성장 NOPAT 를 저성장 재투자로 부풀리는 일도 안 생긴다.
  **남는 것은 「마지막 해의 수준이 평상시인가」 하나이고, 그것은 아래 정상화가 맡는다.**
  값을 굳히기 전에 네 기준 대조표를 만들어 사람에게 묻는 자리에 얹는다.
  **자본경량 회사는 ③④가 구조적으로 판정 불능이다**(분모가 0 근처라 어느 해를 골라도 밖) —
  ③④를 「해당 없음」으로 적고, 길이는 ②(종착 마진 도달)와 T4 보조 판정(흑자 전환 + 2년)으로 정한다.
  **눈금이 둘이고 서로 다르다는 것을 알고 쓴다.**
    · **엔진이 자동으로 빼 주는 것은 「마지막 예측 열의 총 CapEx 가 정확히 0」일 때뿐이다.**
      CapEx 를 1원이라도 세우면 자본이 아무리 가벼워도 ③④를 그대로 재고 「확인 필요」를 낸다
    · **「투하자본이 매출의 10% 미만」은 사람이 보는 눈금이다.** 엔진에는 이 비율이 없다.
      이 눈금으로 자본경량이라 판단했으면 **③④의 「확인 필요」를 근거 칸에 그렇게 적고 넘어간다** —
      검사가 저절로 꺼지기를 기다리지 않는다
- **영구가치 비중은 상한이 아니라 신호다.** 신호 문턱은 한 곳이다 — 예측 5~6년 85% · 7년 이상 80%(`엔진/부수.영구비중문턱` —
  엔진 · 자체검사 ㉒ 가 읽는다, S8-12). 넘었다고 조정을 강제하지 않는다 —
  성장기업·투자국면 기업은 가치의 대부분이 뒤쪽 연도와 영구가치에서 나오는 것이 정상이고,
  비중은 기간만 늘려도 낮아지므로 상한은 지킬 수 없는 규칙이다. 예측기간 FCFF 합이
  음수면 100% 초과가 산술적 필연이라는 것도 함께 적는다. 초과하면 네 줄로 보고한다:
    ① 예측기간 FCFF 합의 부호 ② 음수라면 그 원인 항목(금액·출처)
    ③ T1~T4 해당 여부와 자료 요건 ④ 처방 — 연장 성립 / 연장 무효 → 시나리오 분기 /
       초과인 채 유지 + 사유 기재
  **종료가치가 클수록 지켜야 하는 것은 비중이 아니라 마지막 해의 초과수익 정합이다** —
  영구 투하자본이익률이 영구 자본비용과 같으면 영구성장률을 바꿔도 종료가치가 안 변한다.
  세 시나리오 각각에 대해 보고한다
- 예측기간 안에 일시적 거액 자본적지출이 몰려 그해 현금흐름을 크게 왜곡하면 보고한다.
  기간을 늘릴지, 투자를 고르게 펴서 볼지 판단이 필요하다
- **연장했으면 연장 전(5년) 주당가치와 나란히 보고한다.** 연장 전 값은 **`python 스크립트/연장.py <가정.json> --되돌리기 5` 가
  5년으로 되돌린 가정 사본을 같은 엔진으로 돌려** 얻고 249 에 적는다(S8-11 — 옛 「종료일 칸을 비운 워크북 사본」 은 v12 꼴) —
  엔진 값을 그대로 옮겨 적지 않는다. 값 변화 ±5% 이내는 **T1·T2 연장에서는 무효
  신호다**(값을 풀려던 연장이 값을 못 풀었다). **T3·T4 연장의 목적은 값이 아니라
  마지막 해의 정합성이다** — 유지·무효는 네 기준(문턱 포함) 충족으로 판정하고,
  값 변화는 참고로 적는다


## 장별 입력 규칙 — 정규화·가치 조립·점검

### Normalization 규칙

- **영구기간 영업이익률은 결과다 — 213 에 적어 곱하지 않는다.** (v13 · 2026-10-16 동기화)
  `구조.영구가치.영구이익기준 = 영구열`(기본)이면 영구기간 열의 매출 · 원가 · 급여 · 상각에서 영업이익률이 **결과로** 나온다
  (영구기간 열 = 최종 예측 연도 × (1 + g) — `스크립트/엔진/가치.py` 머리). 그래서 **Normalization 은 결과가 아니라 구조에서 한다** —
  원가 줄 가정의 영구기간 열(매출액비율이면 비율, 설비계수면 A-7k1, 유지율 A-850 …)이 Normalization 가정이다.
  12번 213(Normalization 영업이익률)은 **대조 기준값**이다 — 2번 140 에 보이고 6번 영구기간 열의 영업이익률과의 차이를 낸다(비우면 「–」).
  213 을 영구가치에 곱하는 길(`영구이익기준 = 입력`)은 옛 파일을 옮길 때만 쓴다.
  (v12 판의 기록, 2026-09-13 펄어비스 실측) 옛 판은 영구 열 마진을 213(본업)과 증설 정상마진의 가중으로 섞었는데, 213 에 신작이 든
  마지막 해 전체 마진을 넣어 신작 이익이 영구가치에 **두 번** 들어갔다 — 주당 32,483원 → 본업 마진으로 고치자 26,479원.
  v13 에서는 신작을 따로 세운 매출 구분이 제 원가 줄과 함께 영구기간 열로 넘어가므로 섞는 자리가 없다.
  **대조 기준값을 잴 때는 같은 교훈이 남는다** — 213 에 적을 Normalization 영업이익률은 신작을 뺀 본업 기준인지 밝힌다.

- **Normalization 대상은 영업이익이다.** 순이익으로 하지 않는다.
  평가이익·처분이익처럼 영업 밖에서 생긴 손익은 넣지 않고 비영업자산으로 따로 본다
- **일회성 판정 기준은 「반복되면 일회성이 아니다」.**
  최근 4개 기간에 두 번 이상 나온 항목은 걷어내지 말고 사이클의 일부로 본다
  `이례표시.py` 가 이 판정을 숫자로 단다(2026-10-21) — 표시된 해가 4개 기간 창 안에 같은 쪽으로 두 번 이상이면 「반복 — 사이클」(참고),
  한 번이면 「일회성 후보」(경보). 일회성 후보를 걷어낼지는 사람이 정한다
- **충당금 환입으로 비용 계정이 음수가 된 항목은 미래로 밀지 않는다**
- **사이클 블록은 매출 고점에서 다음 매출 고점까지로 끊는다.**
  끊은 자리와 그 이유를 같이 적는다
- **관측 최악치를 시나리오 목표로 쓰기 전에 앵커 표의 사건 열을 본다.**
  되풀이되지 않는 사건의 해이면 그 값을 목표로 쓰지 않고 **그 해를 뺀 나머지의 최악치**를 쓰고
  뺀 이유를 적는다. 굳이 쓰려면 **「그 사건이 예측기간에 다시 일어난다」를 세계 서술에 적는다.**
  사건 해의 값을 예측 마지막 해에 두면 그 상태가 그대로 영구가치 앞에 놓인다
- **끝나지 않은 사이클은 평균에 넣지 않는다.** 표에는 보이되 평균에서 뺀다.
  **다만 그 구간이 이미 저점과 고점을 다 겪었으면 통째로 빼지 말고 별도로 판정한다**
- **과거 평균을 쓰기 전에 그 사이 사업의 구조가 달라졌는지 확인한다.**
  제품 구성, 값이 정해지는 방식, 경쟁 구도 셋을 본다. 회사가 한 말은 인용으로 처리하고
  **밖에서 확인되는 것만 근거로 쓴다**
- **구조가 달라진 것은 확인되는데 크기를 확인할 수 없으면 값 하나를 고르지 말고
  「달라진 구조가 얼마나 남는가」를 변수로 세운다.** 답할 수 없는 질문을 답할 수 있는 질문으로 바꾼다
- **사이클을 타는 항목은 실측에서 출발해 평상시 수준으로 수렴시킨다.**
  인건비·마진·재투자, 그리고 **매출에 곱하는 원가 비율**이 그렇다. **수렴 연수와 그 근거를 적는다**
- **실측 마지막 값과 예측 첫 값을 연 환산으로 나눠 본다.**
  30%를 넘게 움직이면 그 자리에 이야기가 있어야 한다. 없으면 값을 다시 잡는다
- **한 사이클 안의 이익률은 매출 가중으로 낸다. 사이클끼리 섞을 때는 같은 무게로 둔다.**
  두 층위를 「가중평균」 한 말로 부르지 않는다. 산술평균 값도 같이 계산해 차이를 보고한다
- **진행 중인 반기·분기를 가중평균에 넣을 때 그 기간이 전체 매출에서 차지하는
  비중을 함께 보고한다.** 기간이 짧아도 금액이 크면 평균을 지배한다
- **Normalization은 이익률로 한다.** 이익 금액을 평균하지 않는다
- 과거 평균을 쓸 수 없는 회사는 **목표 마진을 정하고 수렴 경로를 그린다.**
  목표는 매출총이익률과 영업비용 정책으로 나눠 근거를 적는다
- **Normalization 값은 영구가치용이다.** 예측기간 이익률은 매출과 원가 구조에서 나오게 둔다.
  둘을 같이 누르면 사이클을 두 번 반영한다
- **되돌리는 것은 구조이고, 누르지 않는 것은 결과다.**
  원가 비율은 사이클 평균으로 되돌린다. 그 위에서 매출 경로가 이익률을 만들게 두고,
  이익률 자체를 직접 누르지는 않는다. 비율을 되돌리는 것은 정점 왜곡을 푸는 일이고
  이익률을 누르는 것은 결과를 손대는 일이라, 앞은 해야 하고 뒤는 하면 두 번 반영이다
- 나온 값을 **경쟁사 이익률(상한)과 이자보상배율(하한)로 검산한다**
  경쟁사 이익률이 좁거나 없으면 `기저율.py` 의 같은 산업(KSIC 3 · 2자리) 5년 평균 영업이익률 분위를 넓은 띠로 함께 놓는다(2026-10-21).
  같은 집단에 그 값 이상인 5년 창이 0건이면 신호 경보다 — 해자 근거를 적는다

- **관측 창이 한 국면에만 걸쳐 있는지 먼저 본다.** 원가·마진의 관측이 전부 하강 국면이거나
  전부 적자 구간이면, 그 평균으로 회귀시키는 것은 **「그 국면이 평상시」라는 가정**이다.
  회복 국면 회사에서 이 가정은 값을 체계적으로 낮춘다. 그럴 때는 성숙 동종의 관측 마진을
  종착값으로 쓰는 길을 함께 검토하고, **어느 쪽을 골랐는지와 왜인지를 적는다**
- **관측 점이 셋 이하면 대표성 한계를 적는다.** 성격별 비용 주석처럼 몇 해치만 공시되는
  자료로 평균을 내면 그 평균이 회사의 평상시를 대표하지 못할 수 있다
- **정상화 재료는 `python 스크립트/정상화.py <가정.json>` 이 계산한다**(2026-10-17 S8-07) — 관측 시계열(관측 키 → 앵커 → A3 → 원천 13번),
  **사이클 판정 하나**(A3 국면 · 덧표지 경기순환 · 원자재 · 관측 시계열의 S6 신호 · 옛 부호 전환 자 — 자체검사 ㊲ · ㉝ · ⓪ · ⑥ · ⑧ · ㊺ 가
  같은 함수를 읽는다), 사이클 블록(매출 고점 → 다음 고점) · 블록 안 매출가중 OPM · GPM · 산술 · 미완 표시, 사이클 평균(블록끼리 같은 무게) ·
  운영 동종 정상 마진을 `_raw/정상화.json` 에 내고 213 · 950 · 951 후보를 **고르지 않고** 나란히 낸다. `--관측넣기` 는 `관측.대상영업이익률`
  (비었을 때) · `관측.정상화` 를 적는다(값 칸은 안 건드린다). 구조가 바뀐 해가 있으면 `관측.구조블록시작연도` 앞을 평균에서 뺀다
- **영구 OPM 을 종착 마진과 견준다**(S8-02 — 자체검사 ⑥) — 종착 = 213 → 운영 동종 정상 영업이익률 중앙값 → 사이클 평균 →
  Normalization 띠(950 · 951) 가운데 → 관측 매출가중(참고). 차 > 2%p 경보 · > 5%p 오류 — 참고 자이거나 `구조.영구가치.정상화계단 = 예` 와
  213 근거가 있으면 경보로 내린다. 950 · 951 밖도 경보(워크북 R-106 과 같은 자)
- **정규화 계단을 의도했으면 선언한다** — `구조.영구가치.정상화계단 = 예` 와 213 근거. 자체검사 ㉝ 가 그 계단을 절벽으로 세지 않고
  ⑥ 의 대조로 넘긴다(종착이 관측 범위 안일 때)
- **증가율 경로도 판매단가를 정상 수준으로 되돌릴 수 있다**(S8-06 · 이월 S2-22) — `구조.매출구분[].단가경로 = 수렴` 이면 판매단가 변동률
  (34 꼴)을 비운 열을 엔진이 판매단가 지수(직전 회계연도 = 1)로 유지 종료 연도(6s8)까지 앞 값 → 도달 연도(6s9)까지 정상 수준(6s6)으로
  기하 보간한다(수준 경로와 같은 식 — 4번 1s5). 적은 열은 그 변동률이다. 영구기간 칸을 비우면 정상 수준이다.
  **도달 연도(6s9)의 독자근거에는 기간과 깊이를 함께 적는다**(2026-10-26) — 과거 하락이 몇 해였나만 대면, 고점 구간이 과거 정점보다 높을 때 과거보다
  가파른 하락을 「과거와 같은 길」로 쓴다. 고점 구간 수준 → 정상 수준의 폭(`{괴리 R:기준:4.Sales:1s5:FY도달 R:기준:4.Sales:1s5:FY유지|증1}`)과, 과거 하락과 같은
  속도로 그 폭을 내려오는 햇수를 함께 적는다. 판가의 과거 하강을 조사했으면 `Narrative.하강[]` 에 적는다 — 거친 바퀴가 그 근거로 범위를 세운다
- **목표 마진 수렴은 원가 줄에 선언한다** — `구조.원가줄[].수렴 = {목표, 도달연도, 걸음, 근거}`(매출액비율 · 설비계수 · 지표계수 줄).
  엔진은 값을 바꾸지 않는다 — `연장.py --수렴채움` 이 비운 예측 열 · 영구기간 칸을 그 걸음으로 채우고, ㉝ 가 도달 연도가 창 밖이면
  「수렴 미완」(T3), 창 안인데 그 해 값이 목표와 다르면 경보한다. 도달 연도를 근거와 함께 적는다(젊은 회사 · 흑자 전환의 핵심 손잡이)

### FCFF 규칙

- **FCFF = 세후 영업이익 + 비현금 비용 − 자본적지출 − 순운전자본 증감**
- **이자비용·차입금 증감·배당·자기주식은 넣지 않는다.** 할인율에 이미 반영돼 있다
- 세율은 **법인세 규칙의 경로 판정**을 따른다 — 공제 자료가 있으면 법정세율 + 공제 따로, 없으면 실효세율에서
  한계세율로 수렴시키고 수렴 연수의 근거를 적는다(이연법인세자산 잔액의 소진 속도)
- **여기서 빼는 세금은 실제 납부세액이 아니다.** 영업이익에 세율을 곱한 값이다
- 감가상각비·무형자산상각비·**사용권자산 상각비**를 가산한다
- **주식보상비용은 가산하지 않는다.** 현금은 안 나가지만 주식수가 늘어 주주 몫이 얇아진다
- **주식보상비용의 매출 대비 비율을 영구까지 고정하지 않는다(1.1.5 — `안정성장.주식보상` · 자체검사 57 · R-172).** 매출이 커지면 보상 비율은
  준다(다모다란 렉쳐노트 1권 p.251). 주식보상 ÷ 매출(원천 546 · 미국은 companyfacts `ShareBasedCompensation`)이 2%(설정) 이상인데 원고
  `관측.주식보상{영구비율 또는 경로, 근거}` 가 없으면 마지막 실적 비율이 원가 줄 비율에 묻혀 영구까지 간다고 읽고 경보한다. 대안 판 — 보상액 ∝ 매출^0.5
  (설정 「규모탄력」 — 매출이 두 배면 비율이 약 71%로) — 의 주당가치를 `_raw/안정성장.json` 에 싣는다(예측 열은 엔진 할인계수로 선형 셈 · 영구기간은 엔진 손잡이).
  **기존 부여분 희석(분모 — 956)과 미래 보상 비용(영업비용)은 그대로 둔다** — 둘이 함께여야 이중도 누락도 없다(1권 p.297 · ㉛). 기준 경로에 줄어드는 비율을
  넣을지는 판단이다(원가 줄 비율을 그만큼 내리고 근거에 적는다)
- 순운전자본이 **늘면 차감**, 줄면 가산. 증감액 옆에 유입·유출을 글자로 적는다
- **순운전자본 증감의 기초는 재무기준일 잔액이다.**
  직전 회계연도 말을 기초로 쓰면 증감이 잔여 기간만큼 어긋난다.
  재무기준일 재무제표가 아직 안 나왔으면 그 사실과 함께,
  **직전 연말로 물려 계산한 값이 얼마나 어긋나는지를 함께 적는다**
- **리스는 한 방식만 쓴다.** 상각비를 가산했으면 리스부채를 순차입금에 넣고,
  리스료는 현금흐름에 넣지 않는다
- **할인은 기중으로 한다.** 재무기준일이 기중이면 첫 열의 중간 시점까지의 연수를 쓴다
  (6월 30일 기준일 → 첫 반기 열 0.25년, 다음 해 1.0년)
  할인 시점의 0 은 재무기준일이다 — 평가기준일 값은 엔진이 (1 + 자기자본비용)^τ 로 이월한다(2번 161~167)
- **할인계수는 2번 할인표 하나다**(S8-04) — 26~35(연도별 WACC · 기말 현가계수 · 현가계수)는 W · 구조 · 축만으로 정해져 `엔진/할인.py` 가
  운전자본보다 먼저 세우고, 9번 지급 시점 보정(2m9 — 지급 시점 t 의 현가 = 34 × (1 + 33)^(기말 할인기간 − t))도 그 표를 읽는다.
  그래서 지급 시점 보정과 연도별 WACC 를 함께 쓴다(옛 금지 조합 X6 은 걷었다)
- 과거 연도로 같은 계산을 해 **현금흐름표와 대사**한다. 어긋나는 항목을 설명할 수 있어야 한다

### 워크북 요약 — 읽는 사람에게 주는 산출물

**결과물은 워크북이다.** ADDER 는 레터를 내지 않는다. 독자가 받는 것은 `짓기/<표기>_DCF.xlsx`(한국어판)와 `짓기/<표기>_DCF.en.xlsx`(영어판) 둘뿐이다.
워크북 맨 앞 「0. 요약」 시트가 숫자만으로는 알 수 없는 것을 줄글로 싣는다. 판단의 까닭, 가격이 전제하는 세계, 틀리는 길과 볼 신호, 한계다.
독자는 재무제표를 읽을 줄 아는 개인 투자자다. 유료 자료를 가진 독자를 전제하지 않는다.

**기본 사슬은 워크북 길이고 납품관문에서 끝난다.** `python 스크립트/회차실행.py` 가 아래 차례로 돈다(차례의 정본은 `회차실행.단계표`).

    엔진 · 짓기 · 신호앞 · 거친바퀴 · 결합 · 신호 · 기법재료 · 기법검토 · 모순앞 · 자체검사 · 요약글 · 붓기 · 마감 · 대조 · 모순장부 · 넘긴몫 ·
    (둘째 돌기) 요약글 · 붓기 · 마감 · 대조 · 요약검사 · 납품관문

- 신호 도구는 둘로 나눠 돈다. 「신호앞」 의 산출(변화점, 국면, 수축, 진실발견, 이례표시 등)은 거친 바퀴, 자체검사, 모순 장부가 읽는다. 뒤와 끝 단계는 거친 바퀴와 결합 뒤 「신호」 에서 돈다
- 「기법재료」 뒤에 본선이 S 갈래(`.claude/갈래/S_기법검토.md`)를 던지고 사슬을 다시 돌린다. 「기법검토」 가 갈래의 판정을 재료와 맞댄다. 자체검사 72 와 0번 「한계」 가 그 판정을 읽는다
- 재료가 먼저 선다. 14번 결합 구획과 17번이 읽는 결합민감도 · 변수카드 · 동인지도, 0번 「한계」 가 읽는 자체검사는 붓기 앞에 짓는다
- 둘째 돌기가 있다. 0번 「한계」 는 넘긴 몫 장부를 읽고 넘긴 몫 장부는 마감 기록을 읽는다. 요약 글이 첫 번과 같으면 「같은 입력」 으로 건너뛴다
- 날짜 둘 회차는 `--단계 주가,지수` 를 신호 앞에 돈다(갭해석의 재료. 주가는 `--종목` 이 있어야 받는다)
- 납품관문이 통과해야 워크북을 내보낸다. 납품관문 뒤에 서는 단계는 없다

**0번 요약의 구획과 짓는 쪽.** 구획은 일곱이고 줄 수는 상한이다. 비는 줄은 워크북마감이 접는다.

| 구획 | 줄 상한 | 도구가 짓는 것(`요약글.py`) | 저자가 쓰는 것(W 갈래) |
|---|---|---|---|
| 결론 | 6 | 값(세 시나리오 주당가치), 가격(종가의 자리, 역산값과 그 값의 근거 범위 판정), 가격의 전제(종가에 맞춘 경우의 매출 금액, 반대 논거를 받아들인 주당가치), 갈림(값을 움직이는 가정과 폭), 근거의 기간 문장 | `Narrative.한줄` · `가격`(「가격의 전제」 줄) · `반대논거` · `틀림.길` · `다음점검` · `3P.시나리오.기준.근거` |
| 회사와 쟁점 | 4 | 없음 | `Narrative.정체성` · `구성` · `우위` · `그러나` · `질문` |
| 시나리오 | 3 | 주당가치와 종가 대비(시트 수식) | `서술.이름.<시>` · `시나리오이야기.<시>.한줄` · `Narrative.값으로` |
| 추정 블록 | 10 | 블록 머리와 시트 번호 | `Narrative.절결론.<블록>` |
| 볼 신호 | 5 | 덧문장 | `신호[].신호` · `기준일값` · `문턱` |
| 한계와 열린 질문 | 8 | 자체검사 · 넘긴 몫 · 모순 장부 · 기법 검토 · 정합 경로의 건수와 목록, 조사 공백 | `관측.조사공백[]` |
| 고지 | 2 | 고지 문장 | `메타.이해관계` |

- 도구가 짓는 문장의 틀은 `templates/<언어>/요약글.json` 에 있다. 저자는 도구가 짓는 문장을 다시 쓰지 않는다
- 저자 글은 갈래 `.claude/갈래/W_요약원고.md` 가 가정 파일의 글 블록에만 쓴다. 값 칸(`가정` · `시점가정` · `WACC` · `원천` · `구조` · `스위치`)은 건드리지 않는다
- 키의 뜻과 꼴은 `가정_스키마.md` 「요약 글이 읽는 키」 절이 정본이다
- 재료가 없는 줄은 지어내지 않고 비운다. 도구가 「빠짐」 으로 무엇이 없어 뺐는지 알린다

**글 속 숫자는 자리표시로만 적는다.** 엔진에 있는 숫자(주당가치, 매출, 이익률, 증가율, 할인율)는 `{키|꼴}` 로 적고 도구가 엔진 값으로 편다.

- 쓸 수 있는 키는 `python 스크립트/요약글.py 가정.json --자리표시` 가 지금 값과 함께 보여 준다
- 연도, 날짜, 분기, 기간 ID(FY2027E)는 그대로 적는다. 그 밖의 맨 숫자는 관문이 경보로 잡는다
- 신호의 `기준일값` 과 `문턱` 은 저자가 관측하고 정한 값이라 숫자를 직접 적는다. 출처에서 확인한 값만 적는다
- 워크북에 없는 숫자와 출처를 확인하지 못한 사실은 쓰지 않는다

**유불리를 단정하지 않는다.** 요약은 매수와 매도를 말하지 않는다. 수치와 조건을 적고 판단은 독자에게 남긴다.

- 쓰지 않는 말: 싸다, 비싸다, 저평가, 고평가, 매력적, 사야 한다, 팔아야 한다
- 과장 부사와 평가 형용도 쓰지 않는다: 매우, 극히, 훨씬, 확실히, 반드시, 압도적
- em-dash, 화살표, 이모지를 쓰지 않는다
- 금지 낱말과 금지 문자의 목록은 `스크립트/요약글설정.json` 이 정본이다. 도구의 문장 틀과 저자 글을 같은 목록으로 찾는다

**한국어를 틀리지 않는다.** 문장이 틀리면 숫자도 믿기지 않는다.

- 어투는 합쇼체(「~입니다」)다. 한 구획 안에서 같은 어미를 잇달아 쓰지 않는다
- 조사는 앞말의 받침에 맞춘다. 금액과 주당 표현 뒤가 자주 틀린다(「21,900원였습니다」 가 실제로 나갔다)
- ㄹ 받침은 「으로」 에서만 예외다(「영구성장률로」). 「퍼센트」 는 받침이 없다(「5.0%로」)
- 흔든 폭은 `%p`, 흔들린 값은 `%` 로 적는다. 비율 가정에 절대치를 더해 흔든 것을 「1.0% 움직여도」 로 적으면 상대 변화로 읽힌다
- 개수를 문장에 박아 두지 않는다. 세어서 말한다
- 말의 세기를 값에 맞춘다. 영구가치 비중이 88% 인 자리에 「절반을 넘으니」 를 쓰지 않는다
- 업종을 짐작해서 말하지 않는다. 공시에서 확인한 사업만 말한다
- 같은 검사가 여러 번 울면 이름을 되풀이하지 않고 건수로 묶는다
- 개념 이름은 시장과 회계의 용어로 적는다. 지형이나 사물의 비유로 짓지 않는다(`스크립트/용어표.json`)
- 내부 기호(딱지, 갈래 이름, 가정 번호, 기법 이름)를 글에 쓰지 않는다. 그 기법이 본 사실을 쓴다

**가정을 고치면 요약글부터 다시 돈다.** 납품관문은 요약 글의 가정 해시와 마감 기록의 가정 해시를 지금 가정과 맞댄다. 글 블록만 고쳐도 옛 판으로 본다.

    python 스크립트/회차실행.py 돌기 --가정 가정.json

실행기는 입력이 같은 단계를 건너뛴다. 값을 고쳤으면 엔진부터, 글 블록만 고쳤으면 가정 전체를 읽는 단계(거친바퀴, 결합, 자체검사, 요약글, 붓기, 마감, 대조 등)가 다시 돈다.
값이 바뀌면 자리표시는 도구가 다시 편다. 이야기가 새 값과 맞는지는 저자가 다시 읽는다.

**영어판.** W 갈래가 가정 곁 `_raw/요약원고.en.json` 에 한국어 글과 같은 키로 영어 글을 쓴다. 가정 파일에 영어를 넣지 않는다.

- 자리표시는 한국어 글과 글자 그대로 같게 둔다. 키를 번역하지 않고 숫자를 풀어 적지 않는다
- 원고가 서면 `python 스크립트/회차실행.py 돌기 --가정 가정.json --언어 둘다` 로 두 판을 함께 짓는다. 원고가 없으면 영어 단계는 해당없음이다
- 영어 원고가 없는 줄은 비운다. 한국어 글을 영어판에 섞어 싣지 않는다

**관문은 막기만 한다.** 값과 글을 고치는 관문은 없다. 고칠 자리를 알리고 멈춘다.

- 요약 글 관문(`요약글.py --검사`). 불통은 못 푼 자리표시, 칸 길이 넘김, 구획 줄 수 넘김, 영어판의 다른 줄과 다른 자리표시와 남은 한글과 없는 이름이다.
  경보는 맨 숫자, 금지 낱말, 금지 문자, 긴 칸이다. Narrative 꼴이 틀리면 입력 오류(종료 코드 2)로 사슬이 붓기 앞에서 멈춘다
- 납품관문(`납품관문.py`). 회차에 하나인 조건은 자체검사 오류 0 과 검토 의견 없는 경보 0, 승격 없는 critical 모순 0, 넘긴 몫 미결 0 이다.
  지은 언어마다 보는 조건은 워크북 마감 판정, 지금 가정으로 지은 워크북, 엔진 대조 어긋남 0, 요약 글 관문, 붓기 보고다
- 입력을 못 찾으면 통과가 아니라 「확인 못 함」 으로 미통과다. 산출은 `_raw/납품관문.json` 과 `_raw/납품관문.txt` 다
- 경보를 없애려고 관문의 판단값을 고치지 않는다. 글을 고치거나 가정의 「검토의견」 에 답을 적는다

**줄 상한과 글자 기준.** 값의 정본은 `스크립트/요약글설정.json` 과 `생성기/납품시트/S00.jsonl` 이다. 이 문서의 숫자는 옮겨 적은 것이다.

- 요약 전체는 한국어 2,000~3,000자다. 그 가운데 저자 글은 1,500자 안팎이다
- 구획별 줄 상한은 위 표와 같다(결론 6 · 회사와 쟁점 4 · 시나리오 3 · 추정 블록 10 · 볼 신호 5 · 한계와 열린 질문 8 · 고지 2)
- 한 칸은 한국어 300자, 영어 600자가 기준이다. 기준을 넘으면 경보, 기준의 1.5배를 넘으면 불통이다
- 한 문장은 한국어 120자, 영어 240자가 기준이다. 넘으면 알림이다
- 줄을 더하거나 빼려면 `S00.jsonl` 의 자리 수와 `요약글설정.json` 의 「줄상한」 을 함께 고친다

**옛 회차.** 앞 판이 낸 레터 산출(`레터_*.md` · `레터_*.html` · `레터_초안.장부.json` · `_raw/레터원고/` · `_raw/편집목록.json` · `모션/`)은 워크북 길이 읽지 않는다.
이름에 「레터」 가 남은 입력 파일 넷(`레터부록.json` · `레터_가격성립.json` · `레터_주가.csv` · `레터_지수.csv`)은 남는 도구가 읽는다. 옛 회차와 맞추려고 이름을 바꾸지 않았다.
`python 스크립트/회차실행.py 재실행` 이 옛 회차를 새 판으로 다시 돌 때의 차례를 알린다.

### 값을 가르는 가정과 할인율 대안 사양 — 결합 민감도와 요약 「갈림」 줄의 잣대

**잣대는 하나다.** 「그 가정 하나만 근거 범위의 양 끝으로 옮기고 다른 가정은 기준 그대로 둘 때 주당가치가 움직이는 폭 ÷ 기준 주당가치」 로 잰다.
결합 민감도의 손잡이와 같은 잣대다(`시나리오귀속.지렛대셈` · 앞 단계 도구는 `시나리오귀속.지렛대독립`).

- 근거 범위는 시나리오가 가른 가정이면 그 가정의 비관 값과 낙관 값이다. 저자가 근거로 정한 이야기의 양 끝이다
- 민감도 표 Ⅲ 의 손잡이는 선언한 「범위」 가 있을 때만 근거 범위 후보다. 관행 폭(±1%p · ±0.5%p)만 있는 손잡이는 근거 범위 후보가 하나도 없을 때만 쓴다
- 묶음을 차례로 얹는 폭포 걸음은 쓰지 않는다. 묶음 차례에 따라 값이 달라진다
- 고르는 차례는 ① 저자 선언 `Narrative.틀림.가정` ② 근거 범위 후보 가운데 폭이 가장 큰 것 ③ 관행 폭 손잡이 가운데 폭이 가장 큰 것이다
- 할인율 대안 사양과 영구기간 자본비용 판(`_raw/안정성장.json`)도 같은 잣대의 후보다. 선언보다 넓은 후보가 있을 때의 처리는 `정합설정.json` 「지렛대」 가 정한다
- 「가장 크게 움직인다」 는 잰 사실일 때만 쓴다
- 결합 민감도는 시나리오가 가른 묶음마다 손잡이를 세우고(비관 −1 ~ 낙관 +1 · `시나리오귀속.시나리오보간`), 지렛대가 손잡이에 없으면 더한다

**할인율 대안 사양은 가정 파일에 둔다(2026-10-24 W12).** 대안 사양(유사기업 묶음, 베타 회귀 창, 상장시장 지수, 영구 βu 1 쪽 수렴, 사업 지역 가중 CRP,
결손금 소진 전 한계세율처럼 이 문서가 「대안 사양으로 병기」 하라는 자리의 WACC)은 할인율의 근거 범위다. 가정 파일 최상위 `자본비용` 블록에 둔다
(방법 · 채택 · 대안[{사양 · 예측기간WACC · 영구기간WACC · 근거}] · 교차확인).

- 읽는 쪽(`결합민감도.할인율손잡이`)은 `자본비용옮기기.읽기` 한 함수로 가정, `레터부록.json`(옛 회차 호환) 차례로 읽는다. 둘 다 있는데 대안이 다르면 가정을 쓰고 알린다
- **엔진은 이 블록을 읽지 않는다.** 채택 WACC 는 `WACC` 와 `스위치` 에서 낸다(값 불변). 값 해시의 글 블록이라 대안을 옮기거나 지어도 워크북 마감을 다시 돌리지 않는다
- 옮김: `python 스크립트/자본비용옮기기.py 가정.json [--레터부록 레터부록.json]`. 덮지 않는다(가정에 다른 블록이 있으면 종료 코드 1). 줄끝과 들여쓰기를 지킨다
- 짓기: `python 스크립트/자본비용옮기기.py 가정.json --짓기 대안.json`. 대안.json 은 `[{"사양", "근거", "덮어쓰기": {"예측기간.베타u": …, "영구기간.베타u": …}}]` 꼴이다.
  덮어쓰기 열쇠는 가정 `WACC` 블록의 자리(「구간.칸」)이고 엔진이 그 입력으로 WACC 를 다시 셈해 적는다. 손으로 적지 않는다
- 재료는 베타 회귀 3년 창(`베타회귀.py` 「대안」 줄), 상장시장 지수(`peer_조립` `대안_상장지수` · `베타회귀.py --지수 넓은`), 영구 βu 「1 쪽 수렴」,
  사업 지역 가중 CRP, 결손금 소진 전 한계세율, 한 사이클 창 βL(C2 사슬 `--창년 10`), 업종 βU(`산업베타.py`)다. 값을 덮어쓰기에 옮기는 일은 C2 와 본선 몫이다
- 블록이 끝내 없으면 결합민감도가 「WACC 근거 범위 없음」 을 알리고 결합 분포에 할인율을 넣지 않는다
- `--검사` 는 블록 꼴(대안 목록 · 예측기간WACC 숫자 · 채택 객체)만 본다

### 영구가치 규칙

- **영구가치 = FCFF(n+1) ÷ (WACC − g)**. g는 반드시 WACC보다 작다
- **마지막 해 현금흐름에 (1+g)만 곱하지 않는다 — 재투자는 영구성장률에 맞게 다시 세운다.**
  `구조.영구가치.영구이익기준 = 영구열`(기본)이면 **영구기간 열 = 최종 예측 연도 × (1 + g)** 로 매출 · 원가 · 급여 · 상각이
  한 해 더 서고, 영업이익률은 그 열에서 **결과**로 나온다(`스크립트/엔진/가치.py` 머리 — 2번 41 · 42 · 43). 실무가 마지막 해 손익을
  통째로 (1+g)배 하는 것과 같은 자리이고, 그러면 마진이 저절로 유지된다.
  **급여는 인원 × 1인당으로 한 해 더 선다(2026-10-17 S4-04)** — 엔진은 영구 열 인원을 최종 예측 연도 말 그대로 두므로 **영구 열의 1인당 상승률(504[TV])
  기본값 = g − 영구 열 인원 증가율 = g** 다. 그보다 빠르게 두면 인건비율이 그 한 해에 한 계단 오른 채 영구화된다(인건비가 매출의 45% 인 회사에서 3.4%p 차면
  영구 마진 약 1.5%p). 504 의 영구 열이 비면 0 으로 읽힌다. 자체검사 ㉔ ②-4(워크북 R-46 과 같은 문턱 — 인건비율이 1%p 넘게 움직이거나 504[TV] > g + 2%p)가
  경보하고, g 와 다르게 두면 근거(504)에 까닭을 적는다. `market_data.py --가정제안` 은 504 의 영구 열을 비워 낸다(회차가 g 를 넣는다).
  **정규화(Normalization)는 마지막 열에 사이클·일회성이 남았을 때만** 원가 줄 가정의 영구기간 열에 적고
  **왜 정규화했는지** 근거 칸에 적는다. 12번 213 은 그 결과와 견주는 **대조 기준값**이다(2번 140 · 6번 185 · 186, 비우면 「–」) —
  213 을 영구가치에 곱하는 길(`영구이익기준 = 입력`)은 옛 파일을 옮길 때만 쓴다.
  *(옛 판은 「영업이익은 Normalization 값을 넣는다」였고, v12 는 213 을 비우면 마지막 예측 열 마진을 채워 곱했다 — v13 에서 그 함수가 걷혔다)*
- **신작 · 증설 매출을 영구가치에서 따로 섞지 않는다.** (v12 판의 기록, 2026-09-13 펄어비스) 옛 판은 본업 마진(213)과 신작 · 증설 마진을
  가중해 섞었고, 영구 손익을 워크북 영구 열이 아니라 2번의 한 값 줄로 냈다 — 213 에 신작 이익을 넣으면 섞을 때 한 번 더 들어갔다.
  v13 에서는 신작을 따로 세운 매출 구분이 제 원가 줄과 함께 영구기간 열로 넘어가고, **영구기간 열이 곧 가치에 쓴 값**이다.
  자체검사는 영구 EBIT 을 그 열로 잰다.
- **히트 주기형·개발사(게임·콘텐츠·신약 파이프라인)는 매출을 두 층으로 세운다.** (2026-09-13, 펄어비스)
  ① **본업** — 이미 출시된 작품·제품의 잔존 매출. 매출 구분 하나(증가율 경로 30 · 34 꼴 또는 수준 경로)로 감소 곡선을 세운다
  ② **신작** — 출시 전 작품의 매출. **매출 구분을 따로 세우고**(상한 여섯) 출시 연도 · 램프 · 수명을 판매량 경로로 편다.
  두 구분의 원가는 각자의 원가 줄 동인이 진다 — 같은 원가율을 덮어씌우지 않는다.
  **신작의 출시 시점과 흥행 폭은 시나리오 축으로 다룬다** — 출시 지연·흥행 실패가 비관, 기준은 회사가 공시·발표한 일정이다.
  개발비는 출시 전까지 비용(판관 원가 줄 5 — 연구개발)으로 두고, 자산화한 개발비는 공시가 한 대로 따른다(`구조.원가.개발비자산화` · A-703).

- **영구기간 재투자율 = g ÷ ROIC.** 성장을 가정했으면 그 성장을 만드는 재투자를 넣는다.
  「자본적지출 = 감가상각비, 운전자본 증감 0」을 근거 없이 쓰지 않는다
  연구개발비 자본화(`구조.투자.연구개발자본화 = 예`)면 재투자율을 조정 영구기간 세후영업이익(2번 141 = 45 + 영구기간 연구개발비 자본화 조정 115[TV])에 건다
  (113 = 49 × 141 · 114 = 141 − 19). 예측기간 FCFF 는 그대로이고 **값이 바뀌는 곳은 이 한 자리다** — 차 = (141 − 45)(1 − g ÷ ROIC) ÷ (영구 WACC − g) × 53
  **연구개발비 자본화는 ROIC 를 다시 재는 일이지 값을 만드는 손잡이가 아니다(1.1.5).** 자본화하면 NOPLAT 이 는 만큼 순투자도 늘어 FCFF 는 세금 효과
  말고는 그대로다(다모다란 렉쳐노트 1권 p.131 꼴). 이 스위치를 켜면 영구 RONIC(219)도 조정 투하자본(연구자산 포함)에 대해 정하고 근거에 그렇게 적는다 —
  NOPLAT 만 자본화 기준으로 올리고 RONIC 을 보고 기준에 두면 그 차가 위 한 자리의 값이 된다. 미국 회계로 연구개발비를 전액 비용 처리하는 회사(연구개발비 ÷
  매출 ≥ 5% — 설정)는 스위치를 켜지 않아도 `안정성장.연구개발` 이 마지막 실적 회계연도의 조정 영업이익 · 조정 투하자본 · 조정 ROIC 를 보고 기준과 나란히
  재는 **측정 보조 표**를 `_raw/안정성장.json` 에 싣는다(자체검사 59 — 목록 · 값 불변 · 상각연수 = 시점가정 805, 없으면 설정 5년 · 연구개발비는 원천 536,
  옛 해는 companyfacts). 영구 RONIC 을 무엇에 대해 쟀는지를 보이는 표다. 국내 K-IFRS 회사는 개발비를 이미 자산화하므로 대상이 아니다(다시 하면 이중)
- **마지막 예측 해의 재투자와 영구 재투자가 갈리면 어느 쪽을 고칠지 판단대장에 적는다(1.1.5 — `안정성장.재투자방향` · 자체검사 55 · R-170).**
  마지막 예측 해의 재투자율((CAPEX − D&A + 순운전자본 증가) ÷ NOPLAT) · 매출 · NOPLAT 증가율과 그 둘이 함축하는 증분 ROIC(NOPLAT 증가율 ÷ 재투자율)를
  영구 RONIC · g ÷ RONIC 과 나란히 싣는다(`_raw/안정성장.json`). 재투자율 차가 ±15%p 밖이거나 함축 증분 ROIC ÷ RONIC 이 0.5 ~ 2.0 밖이면(설정 —
  안정성장 ③ · ④ 와 같은 문턱) 셋 가운데 어느 쪽인지 판정 근거를 판단대장(`_기록/판단대장.md`)에 「재투자 방향」 이 든 줄로 적는다:
  마지막 해 재투자가 가벼우면 「예측기간 끝의 투자가 낮다」 · 「영구 RONIC 이 낮다」 · 「g 가 마지막 해 성장보다 높다」, 무거우면 그 반대 셋.
  도구는 지표가 가리키는 후보를 ● 로 적을 뿐 고르지 않고 **한쪽을 자동으로 고치지 않는다.** 마지막 해 NOPLAT 이 줄어드는 판(마진 정상화)은 해당 없음.
  RONIC 을 예측 끝의 증분 ROIC 로 영구히 두는 것은 초과수익이 오래 이어진다는 범위의 바깥 끝이다(다모다란 1권 p.209 · p.211) — 그렇게 두려면 해자의 근거를 적는다
- **영구 RONIC 은 예측기간과 같은 투하자본 정의로 정한다(1.1.6 — `안정성장.RONIC정합` · 자체검사 60 · R-174).** 매출자본비율(Sales-to-Capital — 성장규칙
  매출자본비율이면 마지막 예측 열 859, 아니면 마지막 해 매출 증가 ÷ 재투자) × 영구기간 세후 영업이익률(NOPLAT ÷ 매출)이 함축하는 새 투자의 수익률과 RONIC 의
  차가 ±25%p(설정 `스크립트/안정성장설정.json` 「RONIC정합」)를 넘거나, 기존 자본의 수익률(영구기간 NOPLAT ÷ 최종 예측 연도 말 투하자본 — 위 측정 보조 표와 같은
  정의)이 RONIC 의 3배를 넘으면 예측기간과 영구기간이 서로 다른 자본 정의를 쓰는 셈이다 — `_raw/안정성장.json` 에 정의 대조 표(매출자본비율 · 세후 영업이익률 ·
  새 투자 수익률 · 기존 자본 수익률 · 채택 RONIC · 투하자본의 정의)가 서고, 판단대장(`_기록/판단대장.md`)에 「RONIC 기준」 이 든 줄(어느 투하자본 기준으로
  정했나)이 요건이다. 매출자본비율이 5 이상인 자산 경량 회사(성장 투자가 연구개발비 · 판매비로 이미 비용에서 빠져 회계상 투하자본이 작다)는 연구개발 자본화
  측정 표의 조정 ROIC 를 RONIC 의 기준으로 함께 싣는다. **RONIC 기본값(WACC 와 같음)을 바꾸지 않는다** — 어느 숫자를 기본으로 박는 규칙이 아니라
  정의를 맞추는 요건이다
- **영구 ROIC는 가정 시트의 입력 칸이다. 자본비용으로 못 박지 않는다.**
  기본값은 WACC로 두되 다르게 두려면 **왜 이 회사가 영구히 초과수익을 낼 수 있는지**를 적는다.
  **219 와 예측기간 규칙 ④ 의 ROIC 는 순투하자본 기준이다**(세후영업이익 ÷ (순운전자본 + 순유형 + 무형)). 8번 공장표의 증분 ROIC 는 **총투자 기준**(누적 투자 — 상각 전, 보수적)이라
  다른 값이다 — 공장표 값을 219 근거로 옮기면 근거 칸에 「총투자 기준 — 순자본 기준과 다름」을 적는다(2026-10-17 S5-22)
  수식에 WACC를 직접 물리면 위에서 말한 선택이 시트에서 사라진다
- **영구열의 자본적지출과 감가상각비를 서로 다른 칸에서 따로 정하지 않는다.**
  한쪽은 금액으로, 다른 쪽은 자산 대비 비율로 적어 두면 둘이 어긋나도 아무 경고가 없다.
  **한쪽을 정하고 나머지는 그 칸을 참조하는 수식으로 둔다** — 정상유지투자 판(601 = 영구 상각)이 그 꼴이다. 추세 판(영구상각 = 추세)은 둘이 따로 서므로
  자체검사 ㉘ 가 영구기간 유지 CAPEX ÷ 상각이 0.9 아래면 경보한다(2026-10-17 S5-17 — 상각이 유지 투자보다 크면 이익이 영구히 깎인다).
  8번 영구기간 열의 CAPEX 는 유지 투자뿐이다 — **영구 재투자는 2번 113(g ÷ ROIC)** 이고 워크북과 요약 글이 영구 CAPEX 를 말할 때는 113 을 쓴다(S5-23)
- **영구성장률의 상한은 셋이다.** 명목 경제성장률, 평가에 쓴 무위험이자율, 예측기간 평균 성장률.
  **앞의 둘은 실제로 계산해 두 값이 맞아떨어지는지 확인한다**
- **상한 안에서 고르고 근거를 적는다. 기준값을 물가상승률에 맞추지 않는다.**
  「명목 g = 물가상승률(실질 0%)에 기준을 두고 위아래 대칭으로 벌린다」는 규약을 두었었는데
  **뺐다.** 그것은 보수적인 관습이지 이론이 요구하는 것이 아니다 —
  **다모다란은 무위험이자율을 상한이자 값으로 그대로 쓴다.**
  세 시나리오를 벌리되 어디를 기준으로 벌릴지는 이 회사의 사정으로 정하고 근거 칸에 적는다
- **영구성장률은 음수여도 된다 — 다만 상한은 무위험이자율이다.**
  다모다란은 쇠퇴 기업에 음(−)의 영구성장률을 명시적으로 허용한다
  (「stable growth rate can be negative, for companies in declining businesses」).
  금지되는 것은 아래가 아니라 **위**다 — 실질 무위험이자율이 장기적으로 실질 경제성장률에
  수렴하므로 **영구성장률 ≤ 무위험이자율**이어야 한다. 검사 ⑲-③ 이 `g < 영구 WACC` 를
  보고, **⑲-⑧ 이 `g > 영구기간 Rf`(부도 스프레드 차감 후)를 경보한다**(S7-20 · S8-11).
- **영구성장률은 ERP 출처와 짝을 맞춘다(1.1.3).** 키트의 성숙시장 ERP 는 다모다란 내재 ERP(국가 ERP 표 상단의 S&P 500 내재값)이고, 그 셈은 시장 전체의
  끝 성장을 무위험이자율로 둔다(공개 방법론 서술 — 월별 스프레드시트 원문은 미확인, `갭해석설정.json` 「영구짝.확인」). 그 ERP 를 쓰는 한
  **g 의 기본 상한은 영구기간 무위험이자율이고, 기본값은 그 아래 근처폭(0.5%p)이다**(`갭해석.영구기본값`). 국내 회사는 설정의 국가 기본값(1.0% — 국내 공시된
  외부평가 다수의 값)을 쓴다: 원화 국고채에는 기간 프리미엄이 크고 성숙시장 ERP 의 끝 성장(달러 무위험이자율)과 원화 g 가 일대일 짝이 아니며, 영구 ROIC = 영구
  WACC 면 g 는 값 중립이다. **영구 ROIC > 영구 WACC 인 회사(g 가 값을 움직인다)는 「g = 무위험 근처」 판을 민감도 절의 표준 줄로 싣는다**(`엔진/민감도.g짝판`).
  할인율 근거 칸에 ERP 출처의 끝 성장과 이 평가의 g · 무위험이자율의 차를 한 문장으로 적는다
- **여기에 판단을 많이 쓰지 않는다. g 는 값을 거의 안 움직인다.**
  영구 재투자율이 `g ÷ ROIC` 로 묶여 있어 g 를 올리면 그 성장을 사는 재투자도 같이 는다.
  실측(가정_예시): 영구 ROIC 를 비워 영구 WACC(9.31%)로 채운 기본 설정에서
  **g 를 0.5% → 4.0% 로 여덟 배 올려도 주당가치는 2.75% 움직인다**(재투자율 5.37% → 42.96%).
  **진짜 다툴 값은 g 가 아니라 영구 ROIC 다** — 같은 판에서 ROIC 를 WACC 의 두 배로 두면
  같은 g 변화가 **30.61%** 를 움직인다. 아래 「성장은 그 자체로 가치를 만들지 않는다」가 그 뜻이다
- **할인율에서 이미 반영한 위험을 영구성장률에서 또 깎지 않는다**
- **영구가치는 기말 시점 값이므로 예측기간 전체 연수로 할인한다.**
  예측기간 현금흐름의 기중 할인 연수를 그대로 쓰지 않는다(`스위치.영구가치할인시점 = 기말` — 기중이면 ④ 경보 · 엔진 요약에 다른 시점 ±x%)
- **영구 NOPLAT 의 세율은 영구기간 칸이다**(S8-10) — 2번 44 = 3번 13 의 영구기간 칸(영구 WACC 와 같은 칸). 예측기간과 다르면 근거(3번 13)에
  까닭을 적는다(⑲-⑪ — 주세 · 해외 순효과 · 감면 끝)
- **예측 끝에 남은 이월결손금은 영구에서 쓴다**(S8-08) — `구조.법인세.결손금처리 = 세율수렴_예측결손이월` 이면 최종 예측 연도 말 잔액(10번 36)을
  영구기간 1~10년의 공제 한도(영구 영업이익 × (1 + g)^(y − 1) × 결손공제한도율) 안에서 쓰고, 절세액(× 2번 44 한계세율)의 현가를 2번 133 으로
  영업가치에 더한다(10번 표 T10 · 150 — 132 와 같은 꼴, 영구가치와 같은 시점 규칙). 국내 15년 · 미국 무기한 이월보다 짧은 10년으로 잡은
  보수적 근사다. 세율수렴(과거 결손을 출발 세율에 접는다) · 결손금금액이면 세우지 않는다 — 접힌 몫과 이중이다
- **영구가치 비중을 계산해 보고한다.** 비중이 크면 g와 WACC 민감도를 함께 낸다
- **영구기간 자본비용은 안정 성장 단계의 값으로 수렴시킨다(1.1.5 — `스크립트/안정성장.py` · 자체검사 54 · R-169).** 안정 성장 회사는 베타가 1 에
  가깝고 부채비율이 업종 · 성숙 기업 평균에 가깝다(다모다란 렉쳐노트 1권 p.211). **기본 규칙은 「업종 성숙 평균」** — 영구기간 Unlevered Beta = 사전값과
  같은 업종 줄(βU 재료의 축소 블록 「업종」 · 산업대조 줄)의 현금보정 βU, 영구기간 D/E = 그 줄의 D/E, 영구 βL = βU × (1 + (1 − t) × D/E)(부채베타를
  적었으면 일반형). 대안 둘을 나란히 엔진으로 셈한다 — 「Levered Beta 1.0」(영구 D/E = 업종 D/E 에서 βL 이 1.0 이 되게 βU 를 푼다) · 「수렴 없음」
  (영구 = 예측). `_raw/안정성장.json` 에 세 판의 βU · D/E · βL · 영구 WACC · 주당가치가 선다.
  **대칭이다** — 베타가 업종보다 낮은 회사는 영구 베타가 올라가 값이 내려간다. 값을 올리는 회사에만 수렴을 걸거나 「종가와 가까워지는가」 로 판을 고르지
  않는다(옳은 규칙은 양쪽으로 다 움직인다). **부채비율을 함께 수렴시킨다** — 베타만 1 에 맞추고 높은 D/E 를 그대로 두면 βU 가 그만큼 내려가 값이
  왜곡된다. 적는 길은 `python 스크립트/안정성장.py <가정> --쓰기 업종성숙`(구조.할인.영구WACC = 따로 · WACC.영구기간 의 베타u · DE · 현금비중 0 ·
  근거 10 · 14 머리 「[영구 수렴] …」 — 예측기간 근거는 「 / 예측기간 — 」 뒤에 남는다. `--쓰기 βL1` · `--쓰기 수렴없음` 도 같다). 연도별 WACC 는
  건드리지 않는다 — 예측기간은 예측기간 WACC 로 할인하고 영구가치만 영구기간 WACC 로 셈한다. Rf · MRP · 신용스프레드 · 한계세율은 영구기간 칸 그대로다
  (D/E 를 바꾼 레버리지의 등급 Kd 를 보려면 근거 21 에 적는다). 업종 줄이 없으면 가정 `관측.업종성숙{βU, DE, 출처}`, 그것도 없으면 기본판은 「Levered
  Beta 1.0」(D/E 는 예측기간 값)이다. 채택이 기본 규칙과 다르고 기본 규칙 판의 주당가치가 2%(설정 `스크립트/안정성장설정.json`) 넘게 갈리면 자체검사 54 가
  경보한다 — 목표 자본구조 공시 · 업종 줄이 그 회사의 성숙 모습이 아닌 까닭을 검토의견.R-169 에 적는다
- **안정 성장 단계의 자본구조 · 베타를 따로 둘 수 있다**(2026-10-17 S7-09 — 다모다란 안정 성장 점검).
  `WACC.영구기간.DE`(목표 D/E — 업종 중앙값 · 회사가 밝힌 목표 자본구조 · 그 레버리지에 맞는 등급의 Kd 와 짝)를 적으면 엔진이
  영구기간 칸의 D/E 를 그 값으로 쓰고(3번 14 영구 칸 — 붓기가 기준일 D/E 수식을 값으로 덮는다), 비우면 지금처럼 기준일 D/E 다.
  `WACC.예측기간.DE` 도 같은 키다. **근거(3번 14)가 없으면 ⑲-⑩ 경보.** 연도별 WACC(`구조.할인.연도별WACC = 사용`)는 두 구간의 D/E 를
  진행률로 보간하므로 이 키가 곧 레버리지 경로다(`영구WACC = 따로` 로 선언한다).
  **영구 βU · D/E 의 기본 규칙은 위 「업종 성숙 평균」 이다(1.1.5 — 종전 「예측과 같음」 기본은 「수렴 없음」 대안 판으로 남았다).** 지급 시점 보정을 켠
  회사도 연도별 WACC 를 쓴다(S8-04 — 보정이 2번 할인표의 열별 계수를 읽는다)

- **순환주기 산업은 정점 마진을 영구화하지 않는다 — 종착에서 한 번에 정규화한다.**
  *(2026-09-09 신설. 한화오션 3차 · 분석적 검토 지적.)*
  영구기간 열은 최종 예측 연도를 (1 + g) 로 한 해 더 민 것이라, 원가 줄 가정의 영구기간 열을 손대지 않으면
  **마지막 예측 열 마진**이 그대로 영구화된다. 성장 뒤 안정화하는 회사에는
  맞지만 **10~15년 주기로 도는 산업(조선·해운·화학·반도체 장비)에서는 금기**다 —
  예측기간의 끝이 사이클의 어디였느냐가 값 전체를 지배하게 된다.
    · **경로와 종착을 가른다.** 예측기간 마진은 **가격·원가가 설명하는 만큼만** 움직이고,
      사이클 평탄화는 **영구기간 열에서 한 계단**으로 한다 — 원가 줄 가정(비율 · 설비 계수 · 단위원가)의 영구기간 열을
      사이클 평균으로 되돌리고, 그 계단의 크기와 이유를 근거 칸에 적는다. 결과 영업이익률은 213(대조 기준값)과 견준다
    · 예측기간 규칙의 **절벽 금지**와 부딪히는 것처럼 보이지만 방향이 반대다 — 절벽 금지는
      「경로가 회복했는데 영구만 옛 값에 묶이는 것」을 막는 조문이고, 여기는
      **정점을 영구화하지 않으려고 의도적으로 내리는 계단**이다. 어느 쪽인지 적으면 된다 — 계단이면
      `구조.영구가치.정상화계단 = 예` 로 선언한다(S8-06). 자체검사 ㊲ 는 사이클 판정 하나(A3 국면 · 덧표지 · 관측 신호)로 재고,
      종착이 정상 마진(213 · 운영 동종 · 사이클 평균)보다 2%p 넘게 높거나 정점 부근 마지막 해와 같으면 경보한다(S8-02)
    · **경로를 무근거하게 떨어뜨려 계단을 없애려 하지 않는다.** 실측(한화오션 3차 초안):
      단가가 유지되는 가정 위에서 마진만 13.6% → 5.6% 로 내렸는데, **선가가 유지되는데
      마진이 붕괴하려면 원가가 그만큼 올라야 하고 그 재료가 없었다.** 가격 가정과
      마진 가정이 서로를 규율한다
- **정규화 마진의 준거는 여럿을 나란히 놓고 고른다.** 자기 관측 매출가중 · 성숙 동종의
  사이클 매출가중 · 자기 직전 정상기 · 동종 최근 실적 · 자기 사이클 정점. **고른 이유를 적는다**
- **자기 관측이 「다른 회사」의 것이면 쓰지 않는다.** 지배주주가 바뀌었거나 분식·법정관리·
  대규모 구조조정을 지난 회사는 같은 법인이어도 관측의 주인이 다르다. 실측(한화오션):
  11개 사업연도 매출가중 영업이익률이 **−3.45%** 인데 그 절반이 분식회계 정정기와
  산업은행 관리 구간이다. **그 값을 영구화하면 계속기업 가정과 같이 설 수 없다** —
  창을 자르고 왜 잘랐는지 적는다

### 주당가치 규칙

- **영업가치 + 비영업가치 = 기업가치. 기업가치 − 순차입금 = 주주가치**
- **판단 기준은 하나다. 그 자산에서 나오는 돈이 현금흐름에 들어 있었나.**
  들어 있으면 더하지 않고, 없으면 더한다. 한 번만 반영한다
- 비영업자산은 **평가기준일 시가**로 본다
  (날짜 둘 — 비영업자산의 장부는 재무기준일 열이고, 시가(상장 지분 `방식 = 시가`)를 평가기준일 종가로 두면 그 몫도 이월 계수를 한 번 받는다 —
  2차 근사다. 그 몫이 주주가치의 큰 몫이면 근거에 적는다)
- **현금은 전액 비영업자산으로 본다.** 필요현금을 가를 때는 기준(1개월 소요자금 등)을
  밝히고 일관되게 쓴다
- **이자부부채에 리스부채를 포함한다.** FCFF 에서 사용권자산 상각비를 가산했으면 짝이 맞아야 한다
- **빼는 기준은 「부채로 적혀 있는가」가 아니라 「이자를 물고 빌려 쓴 돈인가,
  그와 실질이 같은가」다.** 미지급배당금·미적립 확정급여채무가 뒤쪽에 해당한다
- **세금은 한 자리에서만 센다.** 법인세 규칙에서 그해 현금으로 나가는 세금만 잡았으므로
  **재무상태표의 법인세 자산·부채는 순차입금에서도 빼지 않고 순운전자본에도 넣지 않는다**
- **비영업 자산의 세효과는 세무 기준으로 잰다**(2026-10-17 S6-11) — 세효과 = −(평가 − 세무 기준액) × 실현 세율. 엔진 세효과는 장부 대칭(−(평가 − 장부) × 217)이라
  장부(공정가치 — 평가이익이 든)와 세무 기준(취득원가 근처)이 다르면 차액 × 세율을 218 에 넣고, **그 자산에 붙은 이연법인세부채 몫을 955(이연법인세부채
  반영률)에서 뺀다** — 그러지 않으면 같은 세금이 지분 세효과와 브리지 101 에서 두 번 선다. 영업 쪽 이연법인세(가속상각 등)는 세율 경로가 현금세를 담으면
  브리지에서 빼지 않고(955 = 0), 담지 않으면 현가로 뺀다 — 어느 쪽인지 근거 955 에 적는다. 자체검사 ⑳ 가 지분 세후 평가(평가 + 세효과)가 세전 평가를 넘는데
  근거에 세무 기준이 없으면 오류(적었는데 「미해결」이면 경보)로 잡는다. **세무 기준은 구조 키로 적는다**(2026-10-17 S9 이월) —
  `관측.지분세무기준.<지분 번호>` = {"세무기준액", "출처", "상태": 확인 · 미해결}. 키가 있으면 ⑳ 이 세효과를 그 자로 다시 재어 218 이 차를 받쳤는지 본다(글을 찾지 않는다).
  **이연법인세부채의 지분 몫이 101 에 남아 있으면 장부 대칭이 그대로 맞다**(2026-10-22) — 장부 = 세무 기준 + 평가이익이고 그 평가이익의 이연법인세부채가
  101(이연법인세부채 순액) 안에 들어 있으면, 대칭 세효과 −(평가 − 장부) × 율 = 실현세 −(평가 − 세무 기준) × 율 + 101 이 빼는 그 몫이다. 그 몫을 `955뺀몫` 으로 적으면
  ⑳ 이 「엔진 세효과 − 101 이 아직 빼는 몫(955뺀몫 − 955 로 덜어 낸 몫) + 218 의 지분 몫 = 바른 세효과」를 잰다. 218 에 다른 항목이 있으면 그 지분 몫을
  `218반영액` 으로 적는다(955뺀몫 을 적으면 218 지분 몫의 기본은 0, 안 적으면 218 합계). 그 몫이 101 순액보다 크면 다른 이연법인세자산이 상계한 것이다 —
  어떻게 잡았는지 근거에 적는다(실측: 메모리 회사의 지분 평가이익 몫 추정 12.9~17.7조 · 101 순액 6.62조)
- **교차 보유가 값의 큰 몫이면 장부가로 더하지 않는다**(2026-10-18 S10-14 · 몫의 자 S10R1-N5) — **지분 성격 장부**(원천 20 관계기업 · 23 장기투자자산 ·
  `구조.가치조정.지분[]` 지분 줄 — 평가조정 앞) ÷ (영업가치 + 비영업 장부 11번 D16)가 20% 이상인데(엔진 `noa.지분성격몫` — 영업가치가 0 이하이면 몫을 내지
  않는다. 금융상품 성격 비영업(FVOCI · FVPL · 기타금융자산 · 장기금융상품)은 현금성에 가까워 시가 ≈ 장부로 보고 분자에서 빼 목록에만 적는다. 옛 자
  「비영업 장부 전체 ÷ 주주가치」는 분자에 금융상품을, 분모에 결과를 써서 영업가치가 작은 회사에서 124% 같은 몫을 냈다)
  평가조정(214~216) · 지분 줄(`구조.가치조정.지분[]`) · 지분경로가 없으면 자체검사 ⑳ 이 경보(검토 R-165)를 낸다. 상장 지분은 시가(`방식 = 시가`),
  비상장 · 큰 지분은 그 회사의 DCF(`지분경로`), 지주 구조는 평가조정 215(지주 할인 — 근거와 함께) 가운데 고르고 고른 까닭을 근거에 적는다(다모다란
  교차 보유). 역산 표 Ⅳ 에는 같은 문턱에서 「비영업할인」 줄이 서서 시장가가 비영업 몫을 얼마나 깎았다고 읽히는지 보인다
- **리스 짝을 끊지 않는다**(S10-14) — 리스부채포함 = 포함인데 사용권자산(원천 19)이 있고 리스부채(39 · 47)가 0 이면 ⑳ 이 오류로 막는다(D 에서 리스가
  빠지는데 사용권 상각은 영업비용에서 빠진다). 주석으로 리스부채를 가르거나 리스부채포함 = 제외로 두고 사용권 상각을 영업비용에 넣는다. ㉘ 의 사용권
  상각 판정은 원천 579(사용권 포함 감가상각) ↔ 77 대사로 한다
- **부채성 브리지 항목은 세후로 뺀다** — 순확정급여부채 · 복구 · 소송 충당부채처럼 나갈 때 비용이 되는 것은 × (1 − 한계세율)(S6-17). 세전 전액을 빼면 그 절세만큼
  과소다. 금액이 작으면 세전으로 두고 근거에 적는다
- **재무기준일 현재의 부채만 넣는다**(재무상태표가 있는 날 — 날짜 둘). 예측기간에 새로 빌릴 차입금은 넣지 않고, 재무기준일과 평가기준일 사이의 차입 · 상환도
  넣지 않는다(그 사이 현금흐름은 첫 예측 열 추정의 몫이다). 사이에 넣는 것은 주주와의 자본거래(아래 「재무기준일과 평가기준일 사이의 자본거래」)뿐이다

- **신종자본증권·영구채는 회계 분류가 아니라 경제적 실질로 가른다.**
  *(2026-09-09 신설. 한화오션 3차 · 분석적 검토 지적.)*
  공시가 「현금결제의무가 없으므로 자본」이라 적어도 그대로 받지 않는다. **조건을 읽는다.**
    · **이자가 계단으로 오르나**(step-up) — 자본이면 그럴 이유가 없다
    · **발행회사에 조기상환권이 있나**, 있으면 언제부터 얼마씩인가
    · **이자 정지에 실질적 제약이 있나** — 지연이자·복리 가산, 배당·자사주 매입 시 정지 불가
    · **발행 경위가 무엇인가** — 대출금 상계로 발행됐으면 출발이 대출이다
  넷 중 여럿이 걸리면 **부채로 옮기고 자본에서 같은 금액을 빼 재무상태표 항등식을 지킨다.**
  주식수는 전환을 가정하지 않으므로 기본 유통주식수를 쓴다.
- **전환권이 붙어 있으면 세 처리의 값을 나란히 낸다** — 부채 상환 · 조건부 희석 · 전면 희석.
  **어느 것이 보수적인지는 값에 따라 뒤집힌다.** 조건부 희석의 시험은 「주가가 전환가액을
  넘는가」가 **아니다** — 전환에 현금을 내지 않는 증권이면 전환가액은 행사가격이 아니라
  **전환비율을 정하는 수**다. 옳은 시험은 **「전환해서 받는 지분 몫 vs 전환을 미루고
  영구 쿠폰만 받는 값」**이고, 그 무차별점을 함께 적는다. 실측(한화오션): 2차 평가액
  (주당 5만 원대)에서는 세 시나리오 모두 전환이 유리했는데, 3차에서 값이 내려오자
  **비관에서 임계점에 붙었다** — 값이 바뀌면 판정도 바뀐다
- 계정 이름만 보지 않는다. **충당부채·우선주·비지배지분에 타인자본 성격이 있는지 확인**한다
- **우선주는 갈래를 고른다 — 원천 98 은 금액 칸이다**(2026-10-17 S7-04). 98 「우선주」 는 워크북 금액 단위의 **금액**이고 엔진이 브리지에서
  뺀다(2번 62). 주식수 칸(95 발행 · 96 자기 · 99 종가)과 다르다 — **주식수를 98 에 적으면 그 수만큼 금액이 빠진다**(실측 1,000만 주 →
  하이닉스 주당 −1.06%, 경보 없음 — 이제 ⑳-⑥ 오류). 우선주 수 · 종가는 `관측.우선주`(`주식수` · `종가` · 출처)에 적고 갈래를 고른다:
    없음       우선주가 없다 — 98 = 0
    시가차감   98 = 우선주 수 × 우선주 종가 ÷ 환산배율. 브리지에서 시가를 뺀다(상환 · 참가 조건이 다른 우선주)
    부채성     상환우선주 · 부채로 분류된 RCPS — 이자부부채 줄(D 판정)에 넣고 98 = 0
    지분동등   **국내 의결권 없는 우선주의 기본** — 경제적 권리가 보통주와 같다. 98 = 0, 보통주 환산 우선주 수(우선주 수 × 우선주 종가 ÷
               보통주 종가)를 956(희석 주식수)에 담고 근거에 「우선주」 라고 적는다 — 주당가치가 보통주 · 우선주 시가 비율로 나뉜다
  `구조.가치조정.우선주` 에 적는다(기본 없음). 시가차감이면 우선주 시가가 D/E(자본 구성)에 안 든다 — 시가총액의 5% 를 넘으면 ⑳ 이 목록으로
  알리고 WACC 근거(14)에 적는다(엔진 · 워크북의 E 는 보통주 시가총액이다)
- **시나리오를 따라 안 움직여도 되는 것은 계약으로 금액이 정해진 것뿐이다.**
  차입금·리스부채는 사업이 나빠져도 그대로라 고정이 맞다. **자본 성격 항목은 고정이면 안 된다.**
  분자인 영업가치는 시나리오를 따라 움직이는데 빼는 쪽만 실적 장부가로 굳어 있으면,
  나쁜 시나리오에서 주주가치가 과소계상되고 **주당가치가 음수로 내려가기도 한다**
- **비지배지분은 자본이라 시나리오를 따라 움직인다.** 장부가로 고정하면 나쁜 시나리오에서 남의 몫만 그대로 남는다.
  가정 시트의 「비지배지분 조정률」에 시나리오별 배율을 넣는다 — 상장 종속기업이면 그 회사의 시나리오별 가치÷기준가치,
  아니면 연결 영업가치의 시나리오별 배율. **비워 두면 종전대로 장부가로 간다**
- **주당가치가 음수로 나오면 「0 이 하한」이라고 적되, DCF 값을 지우지 않는다.**
  주식은 유한책임이라 아래로 0 에서 잘린다. 산출물에는 **DCF 값과 유한책임 적용값을
  나란히** 적는다 — 음수를 지워 버리면 「얼마나 못 미치는가」가 함께 사라진다.
  자체검사 ⑳ 이 둘을 함께 낸다.
  **다모다란도 같은 자리에서 같은 말을 한다** — 부실 기업의 주식은 기업가치를 기초자산,
  부채 액면을 행사가로 하는 **콜옵션**이다. 아래로는 0 에서 잘리고 위로는 안 잘린다.
  그래서 ㉮ 0 아래로 못 가고 ㉯ **기업가치가 부채에 못 미쳐도 시간가치 때문에 0 보다 크다.**
  그의 다른 판은 확률 가중이다 — `주식가치 = DCF값 × (1 − 부도확률) + 청산가치 × 부도확률`.
  **이 모델은 둘 다 계산하지 않는다**(계속기업 가정의 현금흐름할인만 한다).
  그러니 **지어낸 옵션값이나 부도확률을 채워 넣지 말고 그 사실을 적는다.**
- **관측된 실패확률이 있을 때만 확률 가중 대조 판을 곁에 세운다 — `확률가중.py`(2026-10-25 Y3 · 엔진 주당가치는 바꾸지 않는다).**
  위 불릿(지어낸 부도확률을 채우지 않는다)은 그대로다 — 엔진은 계속기업 가정의 현금흐름할인만 한다. 도착점 블록의 `실패확률` = {p, 출처, 기준일, 처분가치기준, 처분가치비율}
  에서 **p 가 0 ~ 1 의 수 · 출처가 관측 표(등급 누적부도율 표 · 상장사 생존 기저율 — 낱말로 가린다) · 기준일이 다 있을 때만** 계산한다. 출처에 회사 제시 · 자체 추정 ·
  리포트 · 경영진 낱말이 있으면 관측 표로 보지 않는다. 그 밖은 「관측 표 없음 — 계산 안 함」 한 줄이다. **정황으로 확률을 올리거나 내리지 않는다**(그 판단은 시나리오로).
  `python 스크립트/확률가중.py <가정.json>` → `_raw/확률가중.json`(「확률가중/1」).
    성공 판   엔진 2번 68(음수면 유한책임 0 을 가중에 쓰고 DCF 값을 나란히)
    실패 판   처분가치 = 기준 × 처분가치비율
                장부 = 장부 영업자본 = 자본총계(원천 58 · 비면 56 + 57 — 기준일 열) + 장부 이자부부채(11번 D30) − 장부 현금성(D21) − 장부 비영업(D16)
                공정 = `공정값`(출처와 함께)이 있으면 그것 · 없으면 엔진 영업가치(2번 58)
              실패 주주가치 = 처분가치 + 59 + 60 − 61 − 62 − 63 × s − 64 + 65(**엔진 브리지 그대로** — 영업가치 자리에 처분가치만 바꿔 넣는다) ·
              s = min(1, 처분가치 ÷ 영업가치)(비지배지분은 자본이라 영업가치를 따라 움직인다 — 이 절 비지배지분 불릿) · 0 하한 · 하한 전 값도 적는다 · ÷ 적용 주식수(152)
              (날짜 둘 — 브리지는 재무기준일 장부이고 152 는 평가기준일 주식수라, 이월 판에서는 2번 165(사이 자본거래 현금)를 더해 같은 날로 맞춘다 · 브리지 `사이자본거래` 칸)
    가중      성공 × (1 − p) + 실패 × p
  **장부 기준에서 현금 · 비영업을 장부 자본에서 빼는 까닭** — 다모다란 틀은 장부 자본(자기자본 + 부채)에 비율을 곱한 뒤 현금을 다시 더한다. 현금이 장부 자본 안에도 있으므로
  두 번 선다. 이 키트는 영업 몫만 처분가치로 바꾸고 현금 · 비영업은 브리지에서 한 번만 더한다(「한 번만 반영한다」).
  고지글은 사실만이다 — 엔진 주당가치는 계속기업(성공) 가정의 값 · p 와 출처 · 기준일 · 처분가치 · 실패 판 주당 · 가중 주당 · 「가중 값은 대조이고 엔진 주당가치는 바꾸지 않았다」.
  가중 값을 목표가로 읽히게 쓰지 않는다. 종료 0(계산함 · 계산 안 함 · 건너뜀) · 2(p · 처분가치비율이 0 ~ 1 밖 · 엔진 실패).
  **단계와 시점에 곱하는 확률(임상 단계 · 허가 — 방법론 P5 의 셋째 조건)은 아직 이 도구 밖이다** — 지금은 회사 전체의 실패확률 한 값이다. 단계별은 구분마다 `단계` ·
  `성공확률표` 칸이 정해진 뒤의 일이다.
  **연결(2026-10-25 본선)** — 신호 실행기 「끝」 단계 397(도착점가드 뒤 · 변수카드 앞)이 재료 「가정:도착점.켜기」 로 돌린다. `신호파일.엔진값파일` 에 든다.
  성공 판 · 실패 판 · 가중 값은 `_raw/확률가중.json` 에 남는다. 워크북에 싣는 일(Y3 가드 조문 6절 제안)은 **다음 묶음**이다
- **음수가 나왔다고 다이얼을 더 돌려 양수를 만들지 않는다.**
  먼저 검사 ⑱(마진이 관측 밖인가) · ⑲(자본비용 서열) · ㉑(운전자본 이음매)을 본다.
  셋이 다 통과하는데도 음수면 **그것이 이 회사에 대한 답이다** — 순부채가 영업가치의
  상당 부분을 차지하는 회사는 비관에서 주주 몫이 사라지는 것이 정상이다.
  실측(SGC에너지): 순부채 ÷ EV 79%, 비관 마진이 관측 최저와 **정확히 같은데도**
  주당 −5,894원. **더 돌릴 자리가 없다는 것 자체가 결론이었다.**
- 주식수는 **자기주식을 빼고** 센다
- **전환사채·신주인수권·주식선택권이 있으면 주식수 증가와 유입되는 현금을 같이 반영**한다
- **재무기준일과 평가기준일 사이(F, T]의 자본거래는 주주가치 다리에 넣는다**(2026-10-25 결정 · 날짜 둘). 엔진은 재무기준일에서 셈한 주주가치(2번 161)를
  평가기준일로 이월한다 — 66 = 161 × (1 + 자기자본비용)^τ + 사이 자본거래 현금(13번 131 증자 · 전환 · 행사 · 자기주식 처분 유입 − 132 자기주식 취득 −
  133 배당 지급), 152 = 67 + 151 + 사이 주식수 변동(13번 134 증가 − 135 감소), 68 = 66 ÷ 152. τ = (T − F) 일수 ÷ 365 · 자기자본비용은 3번 16 예측기간.
  **재무기준일 주주가치가 음수면 계수를 걸지 않고 자본거래 현금은 더한다**(66 = IF(161 < 0, 161, 161 × 164) + 165 — 증자로 들어온 현금은 주주 몫이 음수여도
  들어온 돈이다. 「음수는 0 으로 읽는다」가 평가기준일 값에 선다). 자본거래는 거래일에서 평가기준일까지 이월하지 않는다(2차 근사).
  **이미 자기주식인 주식의 소각은 135 에 넣지 않는다**(유통주식수가 그대로다). **배당**은 지급일이 T 이하면 넣고, 지급일이 비면 배당기준일 ≤ T 로 가른다
  (배당락 — T 의 주가에 이미 반영됐다). 결정일 ≤ F 인 배당은 재무기준일 재무상태표의 미지급배당금으로 브리지에서 이미 뺐으니 133 에 다시 넣지 않는다.
  결정만 있고 T 까지 실행 결과가 없는 사건은 다리에 넣지 않고 「확인 불가」로 이름과 결정 금액을 적는다(0 으로 메우지 않는다).
  사건은 `관측.사이자본거래[]`(날짜 · 종류 · 현금 · 주식수 · 출처 접수번호)에 적고 13번에는 종류별 합을 기준일 열 한 칸에 적는다(자체검사 ⑳-⑥ 이 견준다).
  **평가기준일 뒤의 주식수 변동은 계산에 넣지 않되 별도로 기록한다**(지금 규칙 그대로 — 경계가 T 다 · 「평가기준일 후 사건」)
- **주식보상이 큰 회사는 분모를 둘로 적는다 (2026-09-08 신설, TSLA 실측).** 기준일 발행주식수
  하나로 끝내지 않는다 — ① **기준일 밖 잠재 주식**(미행사 옵션·미발행 RSU)은 `관측.희석.잠재희석주식수`
  에 적어 두고(완전희석 주당가치를 병기할 재료다), ② **이미 발행돼 분모에 든 미확정 주식**(몰수 가능한
  성과보상 제한주식)은 나눠 담지 말고 그 사실을 적는다 — 몰수되면 주당가치가 올라가는 방향이다.
  실측: 테슬라 2026-06-30 발행 3,949백만 주에는 2025년 CEO 성과보상 제한주식 423.7백만 주(미확정)와
  2018년 성과보상 행사분이 **이미 들어 있었다** — 「미래 희석을 분모에 안 태웠다」는 지적이
  이 회사에서는 방향이 반대였다. 보상비용은 이미 영업비용에 실려 있으므로 **미래 부여분을
  주식수 성장으로 또 태우면 이중계상**이다(다모다란) — 성장 대신 기준일의 완전희석 스냅샷으로 잰다
  신주 발행은 주식수와 현금 두 칸을 같이 움직인다

- **분기 사이에 주식수가 3% 넘게 움직였으면 원인을 주석에서 찾아 적는다.**
  스톡옵션 행사·전환사채·신주 발행은 주식수와 현금 두 칸을 같이 움직인다 —
  한쪽만 반영하면 주당가치가 어긋난다
- **비지배지분 조정률(연결 영업가치 배율)이 극단값(2배 초과 등)으로 나오면**
  기준 영업가치가 작은 탓일 수 있다 — 종속기업 실적 연동 대안을 함께 보고한다
- **비관 주당가치가 음수면 기록 칸에는 원값을 적고 「0으로 읽는다(주주 유한책임)」
  주석을 단다.** 기록=계산 검증 때문에 원값이 있어야 하고, 읽기는 0이다

### 워크북 수식 연결 규칙

- **값을 직접 적지 않는다.** 다른 시트에서 온 숫자는 전부 참조로 건다.
  값을 적어야 하면 그 칸을 입력칸으로 표시하고 이유를 적는다
- **시트 이름을 먼저 확정하고 수식 연결을 시작한다.** 다 만든 뒤에 이름을 바꾸지 않는다
- **이름에 `&`·띄어쓰기·마침표·숫자 시작이 있으면 참조에 작은따옴표를 붙인다.**
  규칙을 하나로 정하고 전부 같게 쓴다
- **오류가 안 나는 사고를 조심한다.** `&`는 오류 없이 다른 값을 낸다
- **순환참조는 반복계산으로 풀지 않는다.** 한쪽을 관측값으로 고정한다.
  할인율 가중치는 평가기준일 시가총액, 운전자본은 기말잔액 기준
  (날짜 둘 — 시가총액 = 평가기준일 유통주식수(재무기준일 95 − 96 + 사이 변동 134 − 135) × 평가기준일 종가. 3번 14 · 1번 68 · 엔진 `wacc._시가총액` 이 같은 식이다)
- **검증행을 시트를 만들 때 같이 깐다.** 합계 검증, 시트 간 대사, 확인상태 카운터 셋
- **검증행도 검증 대상이다.** 무엇을 세고 있는지 한 번은 손으로 확인한다
- 수식 연결을 마치면 **가정 하나를 크게 바꿔 결과가 따라 움직이는지 확인**하고 되돌린다
- 시나리오를 비관·낙관으로 돌려 **방향이 맞는지** 본다
- **계산기는 종목마다 새로 만들지 않는다.** 값을 굳히는 일은 키트의 표준 엔진
  (`스크립트/dcf엔진.py`)이 하고, 종목이 채우는 것은 `가정.json` 하나다.
  스캐폴드 수식을 파이썬으로 복제하던 종전 방식은 **복제 실수를 스스로 만들어
  스스로 잡는 구조**였다 — 대조에서 걸린 불일치의 대부분이 그것이었다
- **엔진이 이 회사를 못 다루면 종목 폴더에서 계산기를 짓지 말고 엔진을 고친다.**
  못 다루는 구조를 기록하고, 그 경로를 **범용으로** 엔진에 더한 뒤 회귀를 다시 돌린다.
  종목 폴더 안의 계산기는 이중 구현의 부활이다
- **값을 붓는 목록을 손으로 만들지 않는다.** 스캐폴드에서 「비관·기준·낙관 세 줄을 가진
  머리행」을 역으로 훑어 만들고, 값이 없는 행은 빠졌다고 보고한다

### 역산 규칙

- **한 번에 하나만 푼다.** 나머지는 내 값으로 고정하고, 무엇을 고정했는지 적는다 — 엔진 역산은 결과에 `고정`(축 밖 시나리오 값 · 영구성장률 ·
  영구 RONIC(219 를 비우면 「영구기간 WACC 와 같이 움직임」) · WACC · 영구기간 영업이익률 · 성장 CAPEX 규칙이 없으면 「더한 성장에 투자가 붙지 않는다」)을
  싣는다(2026-10-17 S9-05)
- **축은 회사 유형으로 고른다(S9-03).** 엔진 `역산축목록` 이 표 Ⅳ 의 줄을 정한다 — 선언한 `역산.축` → **유형 기본 축**(수렴 판가 구분이 있으면
  정상 수준 · 고점 구간, 생애주기 단계가 창업기 · 초기 성장기 · 고성장기면 **매출성장**(매출 줄마다 같은 폭 — 증가율 경로 · 판매량 · 라인 능력)과
  **목표마진**(원가 비율 줄을 걸음으로 — 예측 끝 영업이익률), 그 밖은 영구기간 영업이익률 · WACC) → 세 방향의 나머지. 다모다란식 질문
  「이 가격이면 매출이 얼마나 자라고 마진이 어디까지 가야 하나」를 사이클 회사 밖에서도 같은 엔진 · 같은 영구 계산으로 푼다(엔진 밖
  「전사 단순 역산」 은 걷었다). 날짜 궤적 · 목표주가 역산은 정상 수준 줄이 없으면 유형 기본 축의 첫 풀이를 읽는다.
  **비영업 몫(지분 성격 장부 ÷ (영업가치 + 비영업) — ⑳ 과 같은 자 · S10R1-N5)이 20% 이상이면 「비영업할인」 축을 더한다**(2026-10-18 S10-14) — 평가조정 214 · 215 · 216 줄을 장부 대비 같은 할인율로
  밀어(뜻 범위 0~100%) 시장가가 비영업 몫을 얼마나 깎았다고 읽히는지 푼다. 이 축이 없으면 시장의 교차 보유 할인을 영업 쪽 축(영구 이익률 · WACC)이
  대신 풀어 터무니없는 내재값을 낸다. 100% 할인으로도 시장가에 못 닿으면 「범위 밖」 — 비영업 몫만으로는 설명되지 않는다
- **영구성장률은 영구 RONIC ≠ 영구기간 WACC 일 때만 축이다.** 같으면 값을 움직이지 않으므로 풀지 않고 「값 중립」 으로 적는다
- **못 푸는 까닭을 가른다(S9-04)** — 값 중립 · 막힘(g ≥ WACC 따위 — 막힘 직전까지 밀어 닿는 최댓값을 적는다) · 범위 밖(뜻 범위 끝의 양 끝 주당가치) ·
  계산 실패. 막힘을 만나면 그 너머로 넓히지 않는다(엔진의 수치 예외도 막힘이다). 「그 칸 하나만 움직여서는 닿지 못한다 — 닿는 최댓값 x원」 으로 적는다
- **세 방향으로 다 돌려 본다.** 성장률·마진·할인율. 나오는 이야기가 각각 다르다
- **매트릭스 눈금은 그 회사가 실제로 지나온 구간에서 가져온다.**
  감으로 정하면 매트릭스가 현실에서 뜬다
- **매트릭스가 현재 주가에 닿지 않으면 「시장이 틀렸다」로 끝내지 않는다.**
  내 가정 중 무엇이 시장과 다른지를 찾는다. 대개 할인율이다
- **공시 밖 사업이 메워야 할 값(2026-10-27 결정 — `모델밖가치.py` · 설계/0_결정.md).** 공시가 크기를 주지 않는 사업(출시 전 제품 · 신사업 ·
  보고부문 밖 사업)은 **기준 · 비관 · 낙관 어디에도 넣지 않는다**(근거 4칸 · 회수 미공시 증설을 기준에서 뺀 잣대와 같다). 대신 종가가 낙관 시나리오 주당가치보다
  높거나(평가한 사업의 가장 높은 경우로도 닿지 않는다) 회차 입력 `레터_가격성립.json` 「공시밖.사업」 이 있거나 도착점짓기가 근거 없는 확장 옵션을
  「모델밖가치」 에 남겼으면 신호 실행기 「끝」 398 이 `_raw/모델밖가치.json` 을 낸다(가정_스키마 「모델밖가치/1」).
  ① **역산** — (종가 − 기준 주당가치)를 공시 밖 사업 하나의 값으로 보고, 목표 영업이익률(실적 기간 최고 · 같은 국가 패널 대형 회사 5년 매출가중 평균
  50 · 75 · 90 분위 · 회차 입력) × 시작 연차(1 · N ÷ 2 + 1) 격자마다 최종 예측 연도에 내야 할 매출을 푼다. 단위 경제(단위당 연매출) · 시장 규모가
  출처와 함께 있으면 단위 수 · 출처별 점유율로 옮기고(평균 내지 않는다), 없으면 매출에서 멈춘다.
  ② **사례** — 근거 문장(공시 · 계약 · 투자 결정의 원문) · 출처 · 도착 매출(출처) · 목표 영업이익률(출처)이 다 있는 사업만 그 값으로 셈해 기준 밖에 싣는다
  (주당 몫 · 기준 + 사례 · 차이를 메우려면 도착 매출의 몇 배). 하나라도 비면 짓지 않고 빠진 것을 적는다. **회사가 제시한 목표 매출 · 시장 규모는 걸러 낸다** —
  사례의 도착 매출은 출처별로 나란히 둔 시장 규모와 그 점유율의 근거로 선다.
  셈은 엔진의 할인 · 세율 · 영구 셈을 그대로 쓰는 옵션 층이다. 공시 없는 사업의 원가 구조를 지어내지 않고 비용을 목표 영업이익률 한 줄로 둔다(엔진의 원가 줄은
  구분마다 마진을 따로 두지 않아 같은 엔진 안에 넣으면 회사 원가율이 그 사업에 덮인다). 산출은 `_raw/모델밖가치.json` 에 남고 숫자는 장부 키 「가:밖:…」 로 다시 셈할 수 있다.
  워크북에 싣는 시트는 없다. **그 표는 그 사업이 그만큼 벌 것인지 판정하지 않는다 — 가격이 평가 밖 사업에 전제하는 크기를 매출로 옮길 뿐이다**
- **모델 밖 가치는 양방향이다(1.1.3).** 종가가 비관 시나리오 주당가치보다 **낮으면** 같은 도구가 「방향 아래」 로 발동해 **모델 밖 할인**을 셈한다 —
  ① 지주 · 지배구조 할인(지분성 비영업 순평가 · 그만으로 종가까지 내리려면 몇 %를 깎아야 하나 — 100% 를 넘으면 「다 깎아도 종가보다 높다」)
  ② 역산 축 「비영업할인」(평가조정 대상 비영업을 모두 깎은 주당가치 포함) ③ 시장 급락(날짜 둘이면 재무 자료 기준일 → 평가기준일 대표 지수 · 주가 변동)
  ④ 유동성(대상 자체의 거래대금 · 가정 `관측.유동성`). 산출은 `_raw/모델밖가치.json` 에 남는다. 값을 바꾸지 않는다
- **공시된 적자 부문의 손실을 영구 적자로 굳히지 않는다(1.1.5 — `안정성장.적자부문` · 자체검사 58 · R-173).** 원가 줄은 연결 한 벌이라 보고부문의
  영업손실(초기 사업 · 기타 부문)이 연결 마진 경로에 섞여 영구기간까지 간다. 부문 재료(`_raw/부문매출.json` 「부문매출/1」 · 국내는 원고
  `관측.적자부문[]{이름, 영업손익{FY: 값}, 매출, 출처}`)의 최근 회계연도 손실 ÷ 연결 매출이 1%(설정) 이상이면 **묶인 몫** = min(손실 비율, (그 해 연결
  마진 + 손실 비율) − 영구기간 영업이익률)을 잰다(다른 부문 마진을 그 해 그대로 둔 근사 — 영구 마진이 손실을 걷은 마진보다 높으면 0). 묶인 몫이 문턱
  이상이고 가정에 처리를 적지 않았으면 경보하고, `_raw/안정성장.json` 의 적자 부문 몫에 (가) **포기 판**(영구기간에 그 손실이 멈춘 판 — 엔진 손잡이 영구이익률가감 =
  묶인 몫)과 (나) 가정 `관측.적자부문[].가격표지{금액, 회사몫, 날짜, 종류, 출처}`(외부 거래 · 투자 유치 가격)가 있으면 **외부 가격 판**(포기 판 + 금액 ×
  회사 몫 × 주당계수)을 별도 줄로 싣는다. **기준값에는 넣지 않는다. 성공 확률을 곱한 기댓값을 매출 줄에 넣지 않는다** — 근거 4칸이 확률 뒤로 숨는다.
  닫는 길은 가정 `관측.적자부문[].처리`(포기 · 축소 경로 · 가격 표지) + 근거, 또는 검토의견
- **갭 해석(1.1.3 — `스크립트/갭해석.py` · 신호 「끝」 399 · 설정 `스크립트/갭해석설정.json`).** 값을 바꾸지 않고 종가와 평가값의 거리를 가른다.
  · **범위 밖 신호** — 종가가 비관 ~ 낙관 밖이면 「세 시나리오 범위 밖」 을 알린다(엔진 값으로 — 재료가 없어도 선다. 0번 요약 결론의 「가격」 줄도 종가의 자리를 적는다).
    `_raw/갭해석.json` 에 모델 값 · 종가가 뜻하는 EV/EBIT(내년 · 실적) · PER(내년 근사)와 동종(유사기업 βU 재료의 회사) 실적 배수 분포를 싣고,
    모델 값의 실적 EV/EBIT 가 동종 사분위 밖이면 「압축」 으로 적는다(동종 셋 미만이면 적지 않는다 · 동종 내년 배수는 컨센서스 없이 비운다)
  · **재무 자료 기준일 → 평가기준일 시장 변동(날짜 둘)** — F 종가 기준 갭 · T 종가 기준 갭 · 같은 기간 대표 지수(표시통화 시장 — 국내 KOSPI · 미국 S&P 500 ·
    `레터_지수.csv` — 회차실행 「지수」 단계 · `갭해석.py 지수받기`)를 나란히 싣는다. 지수가 로그 ±15%(설정) 넘게 움직였으면
    **할인율의 시장 자료(내재 ERP · CRP · 국채)를 평가기준일 판으로 다시 받았는지** 경보한다(신호 경보 → 자체검사 51 · 검토의견.R-167)
  · **지주 관문(Q13 · Q28)** — 지분성 비영업 ÷ 주주가치가 20%(설정) 이상이거나 상장 종속 · 관계기업이 있으면 「지주 할인 보조 시나리오」(30% · 50% 할인 판 ·
    상장 지분 시가 대조 한 줄 · 비지배를 그 부문을 더한 배수와 같은 배수로 뺀 대칭 판)이 선다. 비지배 ÷ 주주가치가 5% 이상이거나 지분성 몫이 문턱을 넘으면
    가정 `관측.종속기업`(이름 · 종류 · 지분율 · 상장 · 시가총액 · 장부 · 비지배장부 · 배수 · 출처) 표가 요건이다. **「차이는 지주 · 비영업 몫이 아니다」 같은
    배제 결론은 그 셈 뒤에만 쓴다**. 기준 값은 그대로다
- **내재성장률이 영구성장률 상한을 넘으면 그대로 읽지 않는다.**
  「지금 현금흐름이 평상시가 아니다」로 읽는다 — 엔진 `역산비고` 가 풀이가 무위험이자율보다 높으면 그 비고를 단다(S9-05)
- 역산에 쓰는 시가총액은 **평가기준일(T · 분석일) 종가 × 평가기준일 주식 수**로 하고 날짜를 적는다 — 견주는 주당가치도 T 값(2번 68 · 이월 판은
  재무 자료 기준일 값을 이월한 값)이라 같은 날끼리 견준다. 재무 자료 기준일 종가와 견주지 않는다
- **날짜 굴림** — 기준일 밖 가격은 주당가치를 그날로 굴려(자기자본비용만큼 키우고 그사이 배당을 뺀다) 견주고, 역산은 그 가격을 기준일로
  되굴린 목표로 한다. **다른 가정은 평가기준일의 것 그대로다 — 그날의 정보로 다시 세운 평가가 아니다**(고정 목록에 적는다)
- **독자가 고른 가격(결정 9 · S9-06)** — 7단계 끝에 「역산해 볼 가격이 있으십니까」를 묻고(매수 단가 · 오늘 종가 · 증권사 목표주가),
  `python 스크립트/역산.py 가정.json --주가 … [--날짜 …] --근거 "매수 단가" --답 "원문"` 이 같은 엔진으로 풀어 `_raw/역산_독자.json` 에 쌓고 답을
  `_raw/멈춤기록.json` 에 남긴다. **그 역산은 그 가격이 무엇을 전제하는지 보이는 것이지 싸다 · 비싸다는 판정이 아니다**(판정 규칙 「평단은 판정의 근거가 아니다」)
- **범위 밖 단일 역산값을 가격의 전제로 단정하지 않는다(1.1.2).** 가정 하나로 푼 값이 실적 · Normalization 범위 · 세 시나리오 범위 어디에도 들지 않으면 그 값은
  「그 가정 하나로는 이 가격이 설명되지 않는다」 는 뜻이다. 0번 요약 결론의 「가격」 줄은 도구가 엔진 민감도 표 4 의 풀이마다 근거 범위를 판정해 싣는다(`요약글._역산판정`. 줄 수는 `요약글설정.json` 「역산줄」).
  판정의 재료는 이미 있는 것뿐이다. 엔진의 역산 비고(무위험이자율보다 낮은 WACC 등), 그 손잡이의 세 시나리오 값, 영업이익률은 연간 실적과 Normalization 범위,
  WACC 는 세 시나리오가 한 값일 때 저자가 반대 논거에 값으로 놓은 WACC 와 자본비용 대안 사양. 범위 가운데 하나라도 품으면 안, 범위가 있는데 모두 벗어나면 밖, 범위가 없으면 판정하지 않는다.
  안과 판정하지 못한 값은 「…만 바꿔 맞추면 그 값은 X」 로, 밖은 「…하나만으로는 닿지 않습니다. 닿으려면 X 까지 … 하는데 이는 (견준 끝)보다 높습니다 · 낮습니다」 로 싣는다.
  풀린 값이 모두 밖이면 「가정 하나만 근거 범위 안에서 바꿔서는 닿지 않는다」 를 먼저 적는다. 새 문턱을 두지 않는다.
  저자는 `Narrative.가격` 에 범위 밖 값을 가격의 전제로 적지 않고, 두 변수를 함께 푼 값이나 비영업자산 몫을 본다
- **종가가 세 시나리오 범위 밖이면 그 사실을 먼저 적는다(1.1.6).** 0번 요약 결론의 「가격」 줄이 종가의 자리(범위 위 · 아래 · 안)를 엔진 값으로 적는다.
  저자는 `Narrative.가격` 에 그 가격이 전제하는 세계를 명사구로 적는다. 엔진으로 셈하지 않은 조건을 지어내지 않는다.
  「가격의 전제」 줄은 그 글 뒤에 도구가 금액으로 푼 세계를 잇는다. 매출 증가율만 바꿔 종가에 맞춘 경우의 예측 마지막 해 매출(장부 키 「역세:i:끝매출」), 기준 시나리오 대비, 최근 연간 실적 대비 배수,
  그때의 영구기간 영업이익률, 반대 논거를 모두 받아들인 주당가치(「반:합」)다. 재료가 없는 문장은 뺀다.
  `관측.생산능력.매출환산상한` 에 예측 마지막 해의 값이 있으면 그 매출이 조사가 찾은 능력(매출 환산)의 몇 배인지 한 문장을 잇는다(문장 틀 「전제.능력」). 없으면 싣지 않는다
- **선택 표 「레짐 기대값」(1.1.6 — `스크립트/레짐.py` · 신호 「끝」 393 · `_raw/레짐.json` 「레짐/1」 · 자체검사 61 · R-175).** 가정 `관측.레짐` 을
  선언했을 때만 돈다. 레짐마다 이름 붙은 가정 묶음(시나리오 · 바꿈(반대 논거와 같은 꼴) · 반대 논거 번호 · βU 대안 사양)을 **엔진으로만 셈한다**(장부 키
  「레:i」 — 손으로 적은 값은 받지 않는다). 확률은 기저율 패널에서 세우는 규칙이 기본이다 — 대상과 같은 규모 · 같은 산업 집단(창이 30개 미만이면 다음 집단)의
  회사-5년 창마다 그 창이 넘은 가장 높은 레짐(5년 매출 CAGR · 5년 평균 영업이익률이 그 레짐 경로 이상)에 세고, 어느 레짐도 못 넘은 창은 가장 낮은 레짐(그 경로
  아래 전부)이다. 판단으로 바꾸면(`확률.규칙 = 판단`) 값(합 1)과 근거가 함께 있어야 표가 서고 기저율 확률을 나란히 싣는다. 표는 레짐 · 가정 묶음 · 주당가치 ·
  확률 · 근거 · 기대값과 **시장가가 함축하는 최상위 레짐 확률**(나머지 레짐 사이의 확률 비율을 그대로 두고 기대값이 종가가 되는 최상위 레짐의 확률)을 싣는다.
  **기준값은 바꾸지 않는다.** 실물옵션 가산 · 지어낸 레짐 값과 확률은 받지 않는다
  1.1.7 — **기저율 밖**: 가장 낮은 레짐의 경로조차 함께 넘은 창이 `레짐설정.json` 「기저율밖문턱」(기본 3) 아래면 확률을 세우지 않는다. 그 아래의 창을 모두
  가장 낮은 레짐에 세면 확률이 그 레짐에 몰려 기대값이 그 레짐 값과 같아진다 — 표는 「기저율 밖 — 확률을 세울 수 없음」 · 관측 n 개 가운데 넘은 창 수 ·
  가장 가까운 창의 CAGR · 이익률 · 레짐마다 그 경로를 넘은 창 수만 싣고 기대값 줄을 내지 않는다. **작은 집단**: 레짐 확률마다 윌슨 점수 구간(「구간.신뢰수준」 90%),
  고른 집단의 창이 「작은집단문턱」(100) 아래이거나 기저율 밖이면 「넓힘차례」(같은 규모 → 전체)로 넓혀 다시 센 판을 나란히 싣는다(기대값은 고른 집단의 확률)
- **두 변수를 함께 푼다(1.1.2).** 범위 밖에 선 축을 그 범위 끝(종가 쪽)에 두고 같은 가격이 되는 둘째 축을 다시 푼다(엔진 `역산둘` · 장부 키 「역둘:i:j:v」 ·
  워크북에 싣는 시트는 없다). 비영업자산(평가조정 원천 장부 21 · 20 · 31)이 주주가치의 문턱(`정합설정.json` 「브리지역산.문턱」 — 기본 25%)을 넘으면
  브리지 축(비영업할인)을 반드시 싣고 그 축을 먼저 범위 끝에 둔다. 선언한 시나리오 축(민감도 손잡이)도 한 줄씩 푼다 — 「시나리오 축 전부와 브리지 항목으로」
- **평가값과 종가의 차이가 문턱을 넘으면 반대쪽을 셈한다(1.1.2).** 차이(종가 대비)가 `정합설정.json` 「반대논거.문턱」(기본 30%)을 넘으면
  보수성 점검표(민감도 표의 가정마다 폭의 종가 쪽 끝 주당가치)와 반대 논거(가정 `Narrative.반대논거` — 시장 쪽 논거 셋 이상 × 이 평가 밖의 근거 ×
  바꾸는 가정과 값, 주당가치는 엔진으로 셈한다 · 장부 키 「반:i」)를 본다. 워크북에 싣는 시트는 없고 셋 미만이어도 막는 관문은 없다. 「매출에 넣지 않은 사업」 몫으로
  차이를 통째로 돌리지 않는다 — 가정의 보수성부터 보인다
- **역산 결과는 값이 아니라 문장으로 적는다.**
  「시장은 이 회사가 ~라고 보고 있다」
- **역산으로 나온 값을 가정 시트에 되돌려 넣지 않는다.**
  넣는 순간 그것이 역산값인지 내 판단인지 아무도 구별할 수 없게 된다.
  **역산 결과는 별도 시트에, 「이것은 역산값이다」를 적어서 남긴다**

### 한 방향 규칙 — 가정 하나를 고치면 짝을 함께 본다

가정 줄 하나하나가 실적 범위 안이어도 줄과 줄이 서로 다른 세계를 말할 수 있다. 매출은 해마다 느는데 인원은 그대로이거나, 성장하는데 설비투자가 상각보다 작거나, 낙관 시나리오에서 매출만 오르는 꼴이다. 다모다란은 이것을 어긋난 DCF 라 부르고 원인을 변수를 하나씩 고치는 습관에서 찾는다. 성장을 바꾸면 재투자와 위험도 바뀐다.

**도구.** `python 스크립트/정합경로.py 가정.json` 이 회계연도별 정합 경로표와 짝 판정을 낸다. 자체검사 69 가 같은 함수를 쓴다. 가정을 다 채운 뒤와 가정 하나를 고친 뒤마다 돌린다. 값을 정하지 않는다.

**경로표를 읽는 차례.** 수요(매출 · 판매량 · 판매단가), 사람(인원 · 1인당 매출 · 1인당 인건비 · 인건비율), 비용(원가율 · 판관비율 · 영업이익률 · 증분 영업이익률), 자본(CAPEX ÷ 매출 · CAPEX ÷ 상각 · 매출 ÷ 유무형자산 · 순운전자본), 수익(재투자율 · ROIC). 위에서 아래로 인과가 흐른다. 줄마다 실적 범위가 곁에 선다.

**가정 하나를 고쳤을 때 함께 다시 볼 줄.**

| 고친 가정 | 함께 다시 볼 줄 | 묻는 것 |
|---|---|---|
| 매출 성장(판매량) | 능력 · 가동률, 인원, 성장 CAPEX, 운전자본, 물량에 묶인 원가 줄 | 늘어난 물량을 누가 어디서 만드나 |
| 매출 성장(판매단가) | 투입단가, 물가(106), 임금(504), 판매량 | 값을 올릴 힘이 있나. 원가도 같은 물가를 쓰나 |
| 인원 · 임금 | 1인당 매출, 인건비율, 물가, 자동화 투자 | 1인당 매출이 실적에 없던 속도로 오르지 않나 |
| 원가율 · 판관비율 | 증분 영업이익률, 고정 성격 줄, 동종의 비율 | 늘어난 매출이 매출총이익률보다 많이 남지 않나 |
| CAPEX · 상각률 | CAPEX ÷ 상각, 매출 ÷ 유무형자산, 능력, ROIC | 성장하는데 설비 순장부가 줄지 않나 |
| 회전일수 | Δ순운전자본 ÷ Δ매출, 거래 조건의 근거 | 성장하는데 운전자본이 현금을 내지 않나 |
| 원가 · 판관비 줄 하나, 회전일 하나, 상각률, 무형 취득 | 그 줄의 실적 범위와 실적에서 한 해에 움직여 본 폭 | 합계 비율은 띠 안인데 이 줄만 이음매에서 꺾이지 않나 |
| 투입단가(원재료 · 공공요금 지수, 단위원가) | 판매단가 변동률 | 판가와 투입단가의 차가 해마다 마진으로 쌓이지 않나 |
| 환율 | 순외화노출(외화 매출 − 외화 원가), 기준 환율 | 환율 수준만으로 마진이 움직이지 않나 |
| 물가(106) | 판매단가, 임금, 영구기간 열의 임금 | 물가만 고치고 단가와 임금은 그대로 두지 않았나 |
| 영구기간 열 | 마지막 예측 해의 같은 줄, 영구 ROIC, g | 영구기간 열에서만 비율이 움직이지 않나 |
| 비관 · 낙관의 매출 | 그 시나리오의 인원, 설비투자, 원가 구조, 회전일 | 매출만 움직이지 않았나. 마진이 물량과 무관하지 않나. 비관인데 줄 하나가 기준보다 유리하지 않나 |

**어긋남이 서면 셋 가운데 하나를 한다.** ① 짝이 되는 가정을 함께 움직인다(성장을 올렸으면 인원 · 투자도). ② 고친 가정을 되돌린다. ③ 어긋나도 되는 까닭을 근거와 함께 적는다. 정당한 예외는 도구가 짝마다 적는다(남는 능력, 자동화, 선수금 사업, 규모의 경제, 가격이 이끄는 성장). 근거는 `검토의견.<키> = {"의견", "근거", "닫을": ["매출과 인원"], "검사": "69"}` 로 짝 하나씩 닫는다. 근거 없이 `검토의견.R-182` 로 한꺼번에 닫지 않는다.

**한계.** 문턱은 모두 판단값이다(`정합경로.문턱`, `관측.정합경로문턱` 으로 덮는다). 인건비를 인원으로 추정하지 않는 구조는 사람 묶음이 서지 않는다. 판매단가는 매출 ÷ 불변가격 매출액이라 제품 구성 변화가 섞인다. 증분 영업이익률의 위쪽 끝은 공헌이익률이 맞지만 변동비를 따로 알 수 없어 실적 매출총이익률을 대신 쓴다. 줄 계단은 실적 해가 둘 이상이어야 서고, 실적이 세 해뿐이면 실적 변동 폭이 좁아 계약으로 정해진 변화도 걸린다(그 계약을 근거로 닫는다). 투입단가는 단가가 따로 서는 줄(가격지수를 단 매출액비율 줄, 물량단위원가 줄)만 잰다. 매출액에 연동하는 줄은 판가를 그대로 따르므로 재지 않는다. 환율 경로는 엔진에 하나뿐이라 매출과 원가가 다른 환율을 쓰는 일은 없다. 보는 것은 순노출과 환율 수준이다. 상대 통화의 물가 가정은 엔진에 없다. 산업 대표값 대조는 가정 곁에 `_raw/산업분포_*.json` 이 있을 때만 서고, 그 값은 큰 회사 쪽으로 쏠린 집계값이라 실적에도 산업에도 없는 수준일 때만 어긋남으로 낸다. 세액공제율, 인원의 물량 탄력, 매출자본비율의 작은 변화는 이 도구가 잡지 못한다.

**독자에게 닿는 자리.** 가정 곁의 `_raw/정합경로.json` 은 자체검사 69 가 읽고, 어긋난 짝의 수와 이름은 독자에게 주는 요약의 한계에 싣는다. 경로표 자체는 `_raw/정합경로.json` 과 도구의 화면 출력에 있다.

**실증 기준(`짝기저율.py`).** 문턱이 판단값이라는 한계를 줄이려고 국내 상장사 표본에서 짝이 실제로 어떻게 움직였나를 쟀다. 정합 경로표는 그 표(키트에 실린 `스크립트/짝기저율_KR.json` 표본판, 또는 사용자가 공용 캐시에 지은 것)를 읽어 둘을 덧붙인다. ① 매출과 비용 구조 · 판관비 · 설비투자 · 운전자본의 값이 **같은 성장대 실제 회사 분포의 어디인가**(아래에서 몇 %). 판정이 같은 방향이어도 드문 쪽 끝(기본 10%)이면 어긋남으로 올린다. ② 이 회사의 실적 범위로 선 어긋남이 **실제 회사에서 얼마나 자주 있었나**. 잰 결과는 이렇다(5해 창 · 표본 410곳 · 2019~2025). 방향은 문헌과 같다 — CAPEX ÷ 상각(추정)의 가운데 값이 축소 0.74 · 정체 0.81 · 성장 1.40 · 고성장 2.18 로 성장대를 따라 오른다. 흩어짐은 크다 — 성장 회사의 32% 가 CAPEX 가 상각에 못 미쳤고, 26% 는 증분 영업이익률이 매출총이익률을 넘었고, 53% 는 순운전자본율이 직전 세 해 범위를 15% 넘게 벗어났다. 그래서 실적 범위를 벗어났다는 것만으로는 드문 일이 아니다. 어긋남마다 그 빈도를 함께 읽고, 흔한 조합이면 근거를 짧게, 드문 조합이면 길게 적는다. 표시통화가 원화이고 예측기간이 둘에서 여섯 해일 때만 붙는다. 표본은 작고(업종을 가르지 못했다) 살아남은 회사만 잡혔고 창이 겹친다. 감가상각비는 현금흐름표에 따로 적은 회사가 드물어 유형자산 잔액의 변화로 되짚은 추정이다. 표를 다시 지으려면 `python 스크립트/짝기저율.py --받기표본 600 --짓기`(OpenDART 인증키 · 수십 분).

### 판정 규칙

- **내 가정과 시장의 가정을 같은 표에 나란히 적는다.** 항목을 맞춰 적어야 갈리는 자리가 보인다
- **갈리는 항목을 하나로 좁힌다.** 여러 개면 각각의 기여도를 따로 본다
- 시장의 가정을 **세 가지로 검사한다** 과거 최대 실적, 산업 시장 규모, 생산 능력
- **배수는 검산용이다.** 기준 이익을 바꾸면 배수가 몇 배로 달라지므로 배수만으로 판정하지 않는다.
  배수를 쓸 때는 **분모가 어느 해인지 반드시 적는다**
- **판정은 문장으로 쓴다.** 「나는 ~를 가정했고 시장은 ~를 본다. 갈리는 지점은 ~다」
- **검사를 피하려고 판단을 바꾸지 않는다(1.1.2).** 문구 검사(용어 · 문체 · 요약 글 관문)에 걸리면 문구를 고친다. 그 검사를 통과하려고 평가 판단(현금흐름 시점 · 할인
  관례 · 계정의 자리 따위)을 바꾸지 않는다. 바꿨다면 원래 근거로 되돌리고 그 근거를 판단대장에 적는다.
  `_기록/판단대장.md` 의 「검사에 걸려 · 검사를 피하」 류 기록은 판단을 되돌릴 자리다(기계 관문은 없다. 사람이 본다). 근거가 있는 판단이면 그 경보를 검토의견으로 닫는다(영구 FCFF 절벽 ㉝ 도
  `검토의견.R-67` 로 닫힌다). 판단을 바꿨으면 판단대장에 검사 전 값과 뒤 값(세 시나리오 주당가치)을 둘 다 적고, 바꾸기 전 판단을 대안 사양으로
  가정에 남긴다(위험 · 반대 논거와 같은 `바꿈` 꼴 — 엔진이 셈한다)
- **근거 있는 판단이면 경보 하나를 겨눠 닫는다(1.1.3 — 두 검사가 부딪히거나 검토 번호가 「*」 라 닫을 길이 없던 자리).** `검토의견.<키>` =
  `{"의견", "근거"(판단의 근거 — 10자 이상), "닫을": [경보 글 일부 …], "검사": 기호(선택), "구조지문"(선택)}` 이면 그 글이 든 경보만 목록으로 내린다
  (오류 · 선언과 값의 어긋남은 닫지 않는다). 검사 때문에 판단을 바꿨다면 바꾸기 전 · 뒤 세 시나리오 주당가치를 판단대장에 함께 싣는다
- **판단대장의 값 영향은 가정으로 옮긴다(1.1.2).** 대안 베타 · 대안 사양은 `자본비용.대안[]`(WACC 값 또는 `βU` — βU 로 대면 엔진이 WACC · 주당가치를 다시 셈한다)으로,
  위험의 값 영향은 `관측.위험[].바꿈`(그 위험만 켰을 때 — 엔진 셈) 또는 `영향없음`(셈하지 않은 까닭)으로 옮긴다. 글이 대안의 이름을 대면 가정에 그 값이 있어야
  한다
- **판정 전에 내 입력이 한쪽으로 몰렸는지 먼저 본다.** 입력마다 근거가 허용하는 범위를 적고
  내 값이 그 범위의 어디에 있는지 표시한다. **전부 같은 쪽 끝에 있으면 판정이 아니라 습관이다**
  근거 범위 옆에 **같은 집단에서의 자리(기저율 백분위 — `기저율.py`)**를 함께 적는다(2026-10-21). 근거 범위 안이어도 같은 집단의 꼬리에 몰렸으면 그것도 쏠림이다
- **평단은 판정의 근거가 아니다.** 내가 산 가격은 회사의 가치와 무관하다
- 판정 문장과 그날의 주가·시가총액·기준일을 함께 남긴다. **나중에 되짚을 수 있어야 한다**

### 민감도 규칙

- **분해 파라미터도 흔들어 본다.** 관측치를 둘로 가를 때 쓴 몫 — 매출 성장을 물량과 단가로 나눈 비율 같은 것 — 은 입력처럼 보이지 않아 민감도에서 빠지기 쉽다. 그 몫이 여러 줄을 한꺼번에 움직이면 축보다 무거울 수 있다. 관측 구간마다 값이 갈리면 양 끝을 다 넣어 보고, 폭이 작으면 작다는 것도 적는다


- **민감도는 시장과 무관하다.** 주가를 보지 않고 내 가정만 흔든다.
  주가를 고정하고 푸는 것은 역산이고 방향이 반대다
- **한 번에 하나씩 흔들고, 서로 물린 둘은 매트릭스로 같이 흔든다**
- **안 움직이는 가정을 「중요하지 않다」로 읽지 않는다.**
  다른 가정이 그 효과를 막고 있는지 확인한다
- **영구성장률의 영향은 영구 ROIC가 자본비용을 얼마나 넘느냐로 정해진다.**
  ROIC = WACC이면 영구성장률은 값을 전혀 움직이지 않는다.
  **성장은 그 자체로 가치를 만들지 않는다** — RONIC × 영구성장률 표(14번 Ⅵ)의 첫 칸은 RONIC = 영구기간 WACC − 2.5%p(성장이 가치를 깎는 자리),
  둘째 칸이 RONIC = WACC 다(S9-13). 표 Ⅱ(영구기간 영업이익률 × WACC)의 세로 눈금은 관측(대상 영업이익률 최근 일곱 해 → 운영 동종 → 성숙 동종)의
  범위에서 고른다(「눈금은 지나온 구간에서」 — 지금 값을 감싸는 관측이 없으면 ±1 · ±2%p)
- **입력마다 근거가 정한 범위와 내 값의 자리를 같이 적는다.**
  전부 같은 쪽 끝에 있으면 판단이 아니라 습관이다 — 거친 바퀴의 한 표가 줄마다 `위치`(범위 안 %)와 `쏠림`(순위 줄 셋 이상이 모두 같은 쪽 끝)을 낸다(S9-01).
  **같은 잣대로 견준다** — 가치 동인을 견줄 때 손잡이마다 폭을 달리 정하면(배율 ±10% · 가산 ±1%p) 순위가 근거가 아니라 폭 관례를 잰다. 모든 손잡이를
  근거가 허용하는 범위의 끝까지 민다
- **반대쪽 끝을 안 고른 이유를 한 줄씩 적는다.** 이 칸이 비면 고른 것이 아니다
- **가정을 성격에 따라 둘로 가른다.** 확인하면 되는 값은 일을 더 하고,
  판단해야 하는 값은 그렇게 정한 이유를 적는다
- 민감도 결과는 **주당가치 변화율**로 적는다. 금액만 적으면 크기 감이 안 온다

### 완주 규칙

- **자료가 무엇을 주는지 먼저 판정하고 그 결과로 방법을 정한다.** 순서를 바꾸지 않는다
- **확인 못 한 것은 원인을 갈라 적는다.** 공시 자체가 없다 / 공시는 있으나 가른 기준이 다르다 /
  다른 서류에는 있다. 「자료 없음」으로 뭉뚱그리지 않는다
- **크기를 확인할 수 없으면 값 하나를 고르지 말고 변수로 세운다.**
  답할 수 없는 질문을 답할 수 있는 질문으로 바꾼다
- **값을 바꿨으면 그 값이 박혀 있는 자리를 전부 찾아 함께 고친다.**
  수식으로 참조한 자리는 따라오고 값으로 적어 둔 자리는 따라오지 않는다
- **결과를 내기 전에 입력이 한쪽으로 몰렸는지 훑는다.**
  입력마다 근거가 허용하는 범위와 내 값의 위치를 적는다
- **검증행이 통과한 것과 제대로 채운 것은 다르다.**
  합계에서 거꾸로 맞추는 항등식을 같이 건다
- **완주 기록에는 막힌 자리와 바뀐 자리를 최종 숫자와 같이 남긴다.**
  결과만 남기면 다음에 같은 자리에서 다시 막힌다
- **완주 직전에 도구가 본체와 같은 판인지 대조한다 — `python 스크립트/도구대조.py`**
  *(2026-09-11 신설. 현대자동차 회차 실측.)*
  「회차를 시작할 때 본체에서 도구를 새로 복사한다」는 조문은 **시작만** 정해 두었는데,
  **긴 회차에서는 그사이 본체가 고쳐진다.** 실측(약 3시간 회차): 복사 뒤 다른 세션이
  `자체검사.py`(+1시간)·`dcf엔진.py`(+2시간)를 고쳤고 회차는 **옛 판으로 끝까지 돌았다.**
    · 그 회차는 **없는 결함 둘을 보고할 뻔했다** — ⓪ 「유동성 2.5년, 문턱 미달」은 새 판으로
      재면 **45.0년, 안 걸림**이었고 ⑩ 「매출 2.36배」도 새 판에서 사라졌다
    · **이것은 조용히 틀리는 종류다.** 대조(엔진↔워크북)는 **같은 옛 엔진끼리** 재므로
      0곳이 나오고, 자체검사도 옛 검사가 제 기준으로 도니 멀쩡하다 — **아무도 안 운다**
    · 그 회차는 엔진 변경이 검사 측정 기준뿐이라 값이 안 갈렸다. **운이 좋았던 것이고
      규약이 막은 것이 아니다** — 계산부가 바뀐 판이었으면 워크북·완주 기록이
      통째로 옛 값으로 굳은 채 나갔다
    · **본체가 새것이면** 다시 복사하고 실행, 붓기, 재계산, 대조, 자체검사를 **통째로**
      다시 돌린다. 값이 안 변한 것을 확인하는 것까지가 이 절차다
    · **회차가 새것이면** 회차에서만 고친 것이다 — 「고치는 곳은 본체다」로 되돌린다.
      본체에 옮기고 회귀 넷을 통과시킨 뒤 다시 복사한다
    · `대조.py` 가 이 대조를 먼저 돌려 갈리면 알린다. **막지는 않는다** — 회차 전용
      스크립트를 두는 것은 정상이고 본체가 없는 자리에서도 돌아야 한다

### 틀리는 자리를 막는 규칙

**값을 가져올 때**
- **고점·저점은 전 기간에서 찾는다.** 최근 며칠만 훑지 않는다
- **시세는 장 마감 후 확정치만 쓴다.** 장중 조회값을 모델에 넣지 않는다
- 조회 시각을 값과 함께 근거 칸에 적는다

**값을 넣을 때**
- **한 모델에 두 번 나오는 값은 셀 하나에만 적는다.**
  무위험이자율과 세율이 대표적이다. 나머지는 그 셀을 참조한다
- **값을 넣기 전에 그 칸을 읽는 수식이 무엇을 계산하는지 확인한다.**
  국가위험프리미엄은 시장위험프리미엄에 포함하고 자기자본비용 식에
  따로 더하지 않는다. 참고값으로 남길 때는 어디에 이미 포함됐는지 비고에 적는다
- **위험을 반영한 자리를 한 줄로 적는다.** 현금흐름과 할인율에 같은 걱정을
  두 번 넣지 않는다
- **비율과 그 역수를 이름이 아니라 산식으로 규칙에 적는다.**
  투하자본회전율 = 매출 증가분 ÷ 순재투자, 자본집약도는 그 역수

**기간을 맞출 때**
- **연 단위로 정의된 비율·일수를 쓰는 수식은 분자가 몇 개월치인지 확인한다.**
  재무기준일이 기중이면 첫 열을 연율화한 뒤 회전기간을 곱한다
- **금액 행에 반기 열이면 반년치를 넣는다.**
  12번의 **금액 행(148 CapEx · 152 처분)은 「그 기간에 나가는 돈」**이다. 반기 열에 연간과
  같은 값을 넣으면 **연환산하면 두 배**가 된다. 실측(한화오션): 「2026 잔여」에 7,000억을
  넣어 유지 CapEx 탄성이 **−9.46** 으로 나왔다 — 매출은 느는데 투자가 반토막인 판이었다.
  **비율 행(80·84·92)은 해당 없다** — 비율은 기간과 무관하다. 자체검사 ㉖ 이 본다.
- **할인연수는 예측기간과 영구가치를 두 줄로 나눠 적는다.**
  예측기간은 기중, 영구가치는 기말. 영구가치의 연수가 마지막 해보다 커야 한다

**유사기업과 영구 열**
- **유사기업 수를 값과 함께 적는다.** 무차입베타를 평균·중앙값·개별 자본구조
  반영 평균 세 가지로 내서 대조하고, 대조가 안 되거나 벌어지면 표본이 모자란 것으로 본다
- 결과를 산업 평균 베타 같은 외부 기준값과 나란히 놓는다
- **영구 열을 닫기 전에 세 값을 역산해 적는다.**
  명목 영구성장률을 실질로 환산하고, 재투자율을 성장률 ÷ 투하자본이익률로 묶고,
  내재 투하자본이익률을 가중평균자본비용과 나란히 둔다
- **영구성장률 상한을 먼저 확인한다.** 명목 경제성장률과 평가에 쓴 무위험이자율

**검증행**
- **채운 칸에 출처가 있는가**와 **비어 있는 칸이 몇 개인가**를 따로 센다
- **빠뜨림을 잡는 것은 항등식이다.**
  재무상태표 자산 합계 − 영업자산 − 비영업자산 = 0
- **비영업자산에서 빼는 것은 이자부부채와 그와 실질이 같은 부채성 항목이다.**
  법인세부채는 그해 현금으로 나가는 세금과 다른 잣대의 숫자라 이 계산에 넣지 않는다

### 값을 받을 때의 규칙

- 값·출처·기준일·확인상태 네 칸을 채운다.
  넷이 다 차지 않은 숫자는 워크북에 넣지 않는다
- 금리, 주가, 재무수치를 기억으로 답하지 않는다. 조회한 값을 쓴다
- **값을 어떻게 냈는지 함께 적는다.** 계산해서 낸 값인지,
  실제로 돌려보고 확인한 값인지 가른다.
  확인이 어디까지 갔는지도 적는다
- 계정명·행 이름·태그를 가정하지 않는다.
  공시 원문에서 실제로 쓰는 이름을 먼저 훑는다
- **내가 정한 것과 클로드가 채운 것을 구분해 적는다**
- 파생 지표는 혼자 내지 않는다.
  상관은 단순상관과 잔차상관을 둘 다, 순위는 순위를 만든 값까지,
  평균은 표본 수와 함께 낸다

### 못 찾았을 때의 규칙

- 찾지 못한 값을 비슷한 값으로 메우지 않는다.
  확인 불가로 적고 원인을 넷 중 하나로 분류한 뒤 대안 경로를 제시한다
    조회 경로 문제 / 항목 부재 / 보고 의무 없음 / 보고 시점 미도래
- **「없다」고 답할 때는 어디를 어떻게 찾았는지 함께 적는다.**
  표만 훑었는지 본문까지 읽었는지 밝힌다
- 자료에서 이유를 찾을 때는 검색어에 걸린 줄만 읽지 않고
  그 대목의 앞뒤를 함께 읽는다. 못 찾으면 못 찾았다고 적는다
- **값을 그 이름으로 못 찾으면 그 값을 입력으로 쓰는 다른 계산을 찾는다.**
  주식기준보상 주석에는 평가기준일 종가가, 리스 주석에는 할인율이,
  손상검사 주석에는 성장률과 할인율이 들어 있다.
  **그렇게 얻은 값은 같은 보고서 안의 다른 표와 한 번 대조하고,
  어느 주석에서 왔는지를 출처 칸에 적는다**

### 현장 관측치 규칙

- 세거나 잴 수 있는 관측치만 가져온다. 목표주가·전망·추정치는 가져오지 않는다
- 찬성 신호를 모았으면 반대 신호도 같은 방식으로 찾는다.
  한쪽만 있으면 한쪽만 있다고 보고한다
- 같은 관측이 독립된 출처 세 곳에서 나오지 않으면 참고로만 둔다
- 현장 관측치는 가정 시트에 직접 넣지 않는다

### 대사 규칙

- 시세는 장 마감 후에 조회한다. 고저점은 전 기간을 훑는다
- 결과를 크게 움직이는 값은 다른 경로로 한 번 더 가져와 맞춰 본다
- 두 값이 다르면 어느 쪽을 쓸지 정하기 전에 차이의 원인을 먼저 적는다
    기준일 차이 / 연결과 별도 / 갱신 시점 차이

## 재무제표를 가져올 때

- 연결재무제표 기준으로 가져온다
- **재무기준일(F)은 평가기준일(T) 전에 제출된 마지막 정기보고서의 기간 끝이다** — **회사의** 분기말이다. 결산월이 12월이 아닌 회사(미국 1월 · 9월 결산, 국내 3월 결산)는
  달력 분기말과 다르다. 도구가 먼저 알린다 — `sec_원천.py` 는 기준일이 회사의 어떤 분기 종료일(±10일)에도 맞지 않으면
  「태그 끊김」 경보보다 앞서 「가까운 분기말 A · B 로 기준일을 고치거나 실적 열을 직전 분기로」를 내고(셋째 열이 빈 것은 태그
  문제가 아니다 — 없는 태그를 찾거나 다른 기간 값으로 손으로 메우지 않는다), `dart_fetch.py` 는 기업개황 `acc_mt` 가 12 가 아니면
  멈추고 묻는다(`--결산월확인` 으로 진행). 재무기준일을 옮겨도 **시장 자료 · 유사기업 · 시세는 평가기준일 그대로다**(날짜 둘 — 「평가 설정」).
  `dart_fetch.py` · `sec_fetch.py` 에 `--평가기준일`(또는 `--가정`)을 주면 재무기준일을 점검한다 — F 의 보고가 T 뒤에 제출됐으면(T 에 알 수 없던 재무)
  앞 분기말로 물리고, T 전에 더 늦은 기간의 정기 보고가 제출됐으면 F 를 그 기간 끝으로 옮기라고 경보한다(`기준일인자.재무기준일점검` — 52 · 53주 결산 ± 7일)
- **A1 원본 확보는 원문까지다**(2026-10-16). `dart_fetch.py --회사 … --가정 가정.json`(또는 `--기준일 <재무기준일> --평가기준일 <평가기준일>`) 이 API 재무 · 앵커와 함께 **기준일 보고서
  (같은 기간 [기재정정]이 있으면 정정본)와 최신 · 과거 사업보고서 원문**(`--원문해수`, 기본 여섯 회계연도를 덮을 만큼)을 받는다 —
  `_raw/반기` · `_raw/사업YYYY`. 관문 ③(약정 한도) · C1-b(부문 비중) · A2(주석) · A3(동인 원천)가 **같은 파일**을 읽는다.
  원문 받기는 A1 의 소유다 — `동인원천.py --받기` 는 그 밖의 과거 해가 모자랄 때만 같은 함수로 메운다.
  `--수시공시` 를 붙이면 수시공시 창의 끝은 평가기준일 T 다(정보 경계 — 재무기준일이 아니다). 짓기에 재무기준일을 넘겨 (F, T] 공시에 「사이」 표지가 선다
- **해외 회사의 연구개발비(연구개발자본화)는 비용 처리분을 실적 열 전부와 그 앞 상각연수만큼 받는다** — 13번 536(미국 `ResearchAndDevelopmentExpense` ·
  A3 가 낸다) · 실적 열보다 오래된 해는 12번 A-(810 + d)(10-K 의 다섯 해 표 · 지난 10-K). 누계 실적 열(10-Q 누계)도 적는다 — 비면 그 회계연도를 읽는
  열이 「확인 불가」 다(0 으로 메우지 않는다). 개발비를 자산으로 올린 금액(537)은 넣지 않는다
- **재무기준일이 반기·분기면 API 손익이 3개월이다. 누계가 아니다.**
  `fnlttSinglAcntAll` 은 반기·분기 보고서에서 손익(IS·CIS)의 `thstrm_amount` 에 그 분기
  3개월치를 주고, 누계는 `thstrm_add_amount` 에 둔다(실측 SGC에너지 2026 반기:
  수익 5,770억 대 **1조 1,884억**). `thstrm_nm` 은 둘 다 「제 60 기 반기」라 구분할 칸이 없다.
  **재무상태표와 현금흐름표는 멀쩡하고 손익만 틀리므로 「자산 = 부채 + 자본」 검산으로는
  절대 안 잡힌다.** 마진율도 분자·분모가 같은 기간이라 맞아 보인다 — **틀리는 것은 수준**이고,
  매출채권 회전일수처럼 재무상태표와 손익을 섞는 값이 두 배로 튄다.
  **13번 원천에는 누계를 붓고, 원문 손익계산서의 「누적」 열과 대조해 확인한다.**
  `dart_fetch.py` 가 알아채면 화면에 크게 알리고 받은 JSON 에 `_읽는법` 을 박는다
- **연차 손익의 법인세비용 부호가 뒤집힌 회사가 있다.**
  「세전 **+** 법인세비용 = 당기순이익」으로 내는 회사가 있어, 표시된 양수가 실제로는
  법인세**수익**이다(실측 SGC에너지 2025: 표시 11,933,905,957 이 주석 32 에서는
  「(11,933,905,957)」 수익). 스캐폴드 73행은 `71 − 72` 라 표시값을 그대로 부으면 순이익이
  통째로 틀린다. **같은 보고서 안에서도 반기 손익은 부호가 정상인 경우가 있다** —
  주석의 법인세 조정표와 부호를 맞춰 보고 어느 쪽을 썼는지 근거 칸에 적는다.
  **도구가 먼저 잡는다**(2026-10-16) — `dart_원천.py` · `sec_원천.py` 의 소계 대조에 「법인세차감전 − 법인세비용 = 순이익(중단영업이
  있으면 계속영업이익)」 줄이 있고, 어긋나면서 「71 + 72」가 맞으면 「법인세 부호 반전 의심」 주의(모순 장부 M-06 critical)를 낸다.
  실측(오이솔루션 FY2024 · FY2025): 두 해 모두 반전 의심으로 잡혔다
- 평가기준일 · 재무기준일과 자료 기준일이 다르면 반드시 명시한다(두 날짜를 나란히 적는다)
- **A2(`dart_원천.py`)는 실적 회계연도 수를 `--해수` 로 받는다**(2026-10-18 S10-16 — 기본 2, 템플릿 `실적연도수 3` 이면 `--해수 3`). 앞의 해는
  앵커 사업보고서의 전기 · 전전기 열에서 채운다. 회계연도가 둘이면 엔진 4번 실적의 연 증가율이 하나라 거친 바퀴 매출 근거가 서지 않는다.
  **영업이익(13번 66)은 워크북과 같은 항등식으로 낸다**(S10-13) — 66 = 62 − 63 − 65. 기능별 표시 회사는 API 영업이익이 이 항등식과 다를 수 있는데,
  13번 66 은 스캐폴드 수식이라 다른 값을 부으면 엔진 ≠ 워크북이 된다. 공시값은 `검산행.66_공시` 와 주의 한 줄에 남긴다(앵커 네 줄 항등식은 공시값으로 본다)
- **모델에 싣는 열과 판단의 근거로 쓰는 열은 길이가 다르다.** 싣는 열은 최근 2개 사업연도와 직전 반기 셋이고,
  그와 별도로 **시나리오 앵커용 시계열**을 받는다. 매출·매출원가·판관비·영업이익 네 줄만,
  **영업이익률의 부호가 두 번 바뀔 때까지, 최소 여섯 개 사업연도.** 부호가 안 바뀌면 어디까지 갔는지 적는다.
  국내는 `dart_fetch.py` 의 앵커 루프가 해마다 전체 재무를 받아 시계열을 쌓는다. **미국 앵커 루프는 `sec_앵커.py` 다**(IREN 회차에서 만들었다 — A2 갈래 산출을 승격).
  `python 스크립트/sec_앵커.py` 한 줄이고 **이미 받아 둔 `_raw/companyfacts.json` 하나만 읽는다**(추가 조회 없다).
  결산월을 자동 감지하고, **`us-gaap` 과 `ifrs-full` 을 둘 다 훑어** 결산월 말 종료 330~400일 duration 만 채택한 뒤
  us-gaap 우선·없는 해만 ifrs-full 로 메워 **20-F ↔ 10-K 서식 전환을 잇는다.** 부호 전환을 세고 멈춘 이유를 파일에 적는다.
  실측(IREN): FY2020~FY2026 **7개 연도 · 부호 전환 4회**를 냈다 — FY2020~22 는 20-F(IFRS)라
  **매출원가·판관비 구분이 아예 없어 두 칸을 비웠다**(지어내지 않는다).
  부호 전환을 세면서 스스로 늘어나고, 멈춘 이유(전환 2회 도달 / 자료 소진 / 상한)를 파일에 적는다.
  이미 받아 둔 해를 그대로 두고 뒤로만 늘리려면 `--앵커만` 을 쓴다(`통째로()` 를 다시 부르면
  `_raw/` 를 통째로 덮는다).
  **관문 ② 의 재료는 부호의 모양이다 — 「두 번 안 바뀌었다」 자체가 걸린 것이 아니다**(2026-10-16 고침 — 종전 문장은 꾸준히 흑자인
  회사를 관문에 세웠다. 자체검사 ⓪ 의 정의가 정본이다).
    전부 흑자 · 전환 0회     평상시 구간이 넓다 — **안 걸린다**(유통 · 소비재 · 플랫폼 · SaaS 의 다수). 앵커 루프는 여섯 해를 확보하면 멈춘다
                             **— 이익률이 고를 때만**(최고 ÷ 최저 < 2배). 아래 「흑자 속 사이클」 참조
    전부 적자 · 전환 0회     최근이 단조 개선이면 T4(전환 미완)의 예고 — 관문이 아니다 / 아니면 **걸린다**
    전환 1회 이상            한 번 꺾여 돌아오지 않았는지, 진폭이 사이클인지 한 번의 사건인지를 본다
  **관문 판정과 사이클 진폭은 다른 질문이다 — 흑자 속 사이클**(2026-10-16, S1 재리뷰 N-01). 흑자를 지키면서 이익률이 몇 배로 출렁이는
  회사(예: 해운 · 메모리 · 정유 · 화학 소재 — 국면이 갈리는 유형)는 관문 ② 에는 안 걸리지만, 여섯 해에서 멈추면 한 국면(대개 상승 국면)만
  받아 정상 이익률 · 상하한 · 국면 범위(A3)가 정점에 묶인다. 그래서 **전부 흑자여도 관측 이익률의 최고 ÷ 최저가 2배 이상이면 여섯 해에서
  멈추지 않고** 전환 2회 · 자료 소진 · 상한까지 간다(`dart_fetch.사이클진폭배수` — 종전 루프가 받던 것과 같다). 기록에 `이익률진폭`
  (최저 · 최고 · 배수 · 모양)을 싣고 `관문2재료` 문장이 판정과 진폭을 나눠 적는다. **모양**이 「오르내림」(앞 고점에서 1/3 넘게 내렸다가
  저점에서 1.5배 넘게 오른 적이 둘 다 있다)이면 흑자 속 사이클 — 관측 창이 한 국면에만 걸쳤는지(아래 「관측 창이 한 국면에만 걸쳐
  있는지 먼저 본다」) 보고, 「한 방향」이면 규모의 경제 · 구조 변화로 옮겨 간 것인지 사이클의 한쪽 국면인지를 가린다.
  미국 `sec_앵커.py` 는 받아 둔 companyfacts 를 다 쓰므로 멈춤은 없고, 같은 진폭 · 문장을 낸다(`--최대` 로 늘린다).
  **진폭으로 못 잡는 자리** — 최근 여섯 해가 고른 고마진 정점이면 진폭이 2배 미만이라 여섯 해에서 멈춘다. 자체검사 ⑧ 이 앵커의
  「멈춘 이유」를 읽어 **이익률이 국면을 타는 유형**(`메타.생애주기.덧표지` 에 경기순환 · 원자재)이면 경보로 부른다 — 그때는
  `dart_fetch.py --회사 … --기준일 … --앵커만 --앵커끝까지` 로 자료가 마를 때까지 더 받거나(호출은 늘어난 해 수만큼 — 대개 다섯 이하),
  한 국면이 아니라는 근거를 213행 근거 칸에 적는다. 표지가 없는 회사는 목록으로만 남고 운영 동종 띠(㊼)가 그물이다(2026-10-16, S2-17).
  **앵커 읽기는 한 곳이다 — `스크립트/앵커읽기.py`.** 계정 이름은 앞의 번호 머리(「Ⅰ.매출액」 · 「1. 영업이익」)와 빈칸 · 주석 번호를 떼고
  견주고, 안 걸리면 표준계정코드(매출 `ifrs-full_Revenue` · 영업이익 `dart_OperatingIncomeLoss`), 그다음 금융업 계정이다. `dart_fetch` 의
  앵커와 자체검사 ⑱ 의 관측 이익률이 같은 함수를 쓰고, **읽지 못한 해는 까닭과 함께 목록으로 남긴다**(받기기록 `읽지못한해` · ⑱ 목록 —
  조용히 해를 잃지 않게. S2-16)
  실측(2026-10-16, 기준일 2026-06-30): HMM 은 종전 루프가 2020~25 여섯 해(전부 흑자 · 평균 28.8%)에서 멈췄고, 고친 루프는 2015~25
  열한 해(2015~19 적자 포함 · 평균 11.4%)를 받았다. 삼성전자 · 금호석유화학도 여섯 해 → 열한 해. NAVER · BGF리테일 · 고려아연
  (진폭 1.3~1.6배)은 그대로 여섯~여덟 해에서 멈춘다
  도구가 이 읽기를 함께 적는다 — `dart_fetch.py` 앵커 기록의 `관문2재료` · `sec_앵커.py` 의 `관문2재료`(기준 단절로 끊은 옛 사슬이 있으면
  이었다면의 해 수 · 전환 수를 참고로 함께 싣는다 — ASC 606 · IFRS 15 같은 기준 개정 차이로 끊긴 해를 관문 ② 의 관측으로 볼지는 사람이 정한다)
- **앵커 층은 2단계에서 받는다.** 4단계에서 받으면 그 위에 세운 3단계 판단을 다시 쓰게 된다
- 앵커 표에는 **관측 영업이익률의 최저·최고·평균**을 같이 적는다. 상한·하한 대조가 이 값을 쓴다
- **앵커 표를 구조 블록으로 끊는다.** 끊는 기준 넷 — 영업이익률의 부호 전환,
  매출 규모의 자릿수급 변화, 제품 구성·경쟁 구도의 변화, **연결 범위의 변화**(대형
  편입·처분 — 성장처럼 보이는 것이 범위 효과일 수 있다). 어디서 왜 끊었는지 적는다.
  블록 사이가 다른 회사면 옛 블록의 값은 지금 회사의 관측이 아니다.
  **도구가 후보를 짚는다**(2026-10-16) — `dart_원천.py` 의 앵커 네 줄은 해마다 「매출 − 매출원가 − 판관비 = 영업이익」을 대 보고
  (`항등식` — 부호 반전이면 그렇게 적는다), 매출이 이듬해의 1/3 미만이거나 3배를 넘는 해를 `구조단절후보` 로 낸다.
  `동인원천.py` 는 그 해들(항등식 어긋남 · 기업개황 설립일이 그 해 중간인 부분 연도 · 구조 단절 후보)을 회전일수 · 국면 범위에서 빼고,
  회전일수가 음수이거나 365일을 넘는 칸은 「확인 불가(산식 재료 이상)」로 돌린다 — 범위의 끝을 이상치가 정하지 않게(결정 6)
- **상한·하한 대조는 가장 최근 블록의 범위로 한다.** 앞 블록은 표에 보이되 산정에서 뺀다.
  진행 중인 반기·분기도 연환산해 최근 블록에 넣는다 — 연간 관측만 쓰면
  최근 실적이 이미 상한 위에 있는 채로 대조하게 된다.
  **턴어라운드(최근 블록이 적자·저마진)의 회복 시나리오 상한은 직전 흑자 블록에서
  가져오되 그 사실을 적는다** — 최근 블록만으로는 회복을 담을 자가 없다
- **최저와 최고인 해에는 그 해에 무슨 일이 있었는지 한 줄을 붙인다.** 구조조정·긴급 자금·매각·
  팬데믹처럼 되풀이되지 않는 사건의 해이면 표에 그렇게 적는다. **관측치라는 사실만으로는
  그 값을 미래의 평상시로 쓸 근거가 안 된다** — 그 판정을 Normalization 규칙과 시나리오 규칙이 이 열을 보고 한다
- **재무제표를 받은 자리에서 모델 형태를 판정한다.** 완주 규칙이 「자료가 무엇을 주는지 먼저 판정하고
  그 결과로 방법을 정한다」고 한 것을 **매출 추정 방법만이 아니라 모델의 형태에도** 적용한다.
  판정 없이 연결 DCF로 출발하면 그 형태가 안 맞는 회사에서 **다 만든 뒤에야 드러난다.**
  물을 것은 셋이다.
    ① **지분이 절반이 안 되는데 연결에 크게 기여하는 종속기업이 있는가.**
       부문 매출이나 부문 영업이익이 연결의 3분의 1을 넘으면 그렇다. 그러면 연결 FCFF를 통째로 할인하고
       마지막에 소수주주 몫을 한 번 빼는 형태가 안 맞는다 — 그 회사와 본체는 위험이 달라 할인율이 갈려야 하는데
       하나로 뭉개진다. **상장돼 있으면 평가기준일 시가로 떼어 비영업자산에 넣고 나머지만 DCF로 세운다.**
       시가를 쓰는 것은 상장 종속기업의 가치를 두 번 추정하지 않기 위해서다
    ② **부문이 매출 구분 상한(여섯 — 1~5 + 6 기타)보다 많은가.** 많으면 어느 부문을 묶었는지와
       **묶인 부문들의 손익 성격이 어떻게 다른지**를 적는다. 적자 부문과 흑자 부문을 한 줄로 묶으면
       그 줄의 마진이 무엇을 뜻하는지 사라진다
    ③ **부문별 운전자본·자본적지출이 공시로 갈리는가.** 안 갈리면 그 사실을 적고 어느 쪽으로 갔는지 남긴다
  **셋 다 「아니오」면 연결 DCF로 간다.** 하나라도 걸리면 형태를 정하고 그 이유를 완주 기록에 적는다
- **그리고 현금흐름할인법 자체가 성립하는 회사인지 함께 판정한다.** 셋을 묻는다.
    ① 미래 매출이 아직 팔지 않는 물건에 달려 있는가 — 물량·단가가 공시에 없고 대체 경로도 없다.
       재료는 셋이다(자체검사 ⓪) — `관측.생산능력`(물리 능력) · `관측.반복매출비중`(구독 · 유지보수 · 수수료처럼 지금 고객에게서
       되풀이되는 매출의 비중 — 수익 인식 주석 · 절반 이상이면 안 걸린다) · `관측.기존제품매출`(「예」 = 지금 매출이 이미 팔리는
       제품에서 난다 · 「아니오」 = 허가 전 · 출시 전 제품에만 달려 있다 — 걸린다). 비제조 유형(소프트웨어 · 플랫폼 · 바이오)도 재료가 있다
    ② 관측 이익률에 평상시라 부를 구간이 없는가 — 부호가 오갔거나 한 번 꺾여 돌아오지
       않았고, 그 진폭이 사이클이 아니라 한 번의 사건에서 왔다.
       **부호가 일관된 적자인데 추세가 단조 개선이면 여기가 아니라 T4(전환 미완)의
       예고로 분류한다** — 관문을 과민하게 만들지 않는다
    ③ 현금과 유동성이 예측기간을 못 견디는가 — 취지는 생존이다. 현금성자산에 시장성유가증권과
       회사가 공시한 가용 유동성을 더하고, 존속 전망 서술이 있으면 함께 본다.
       증자 없이 여러 해(3년 이상)를 버티면 걸린 것이 아니고,
       예측기간 초입 몇 해 안에 마르는 것이 숫자로 보이면 걸린 것이다
  **둘 이상 걸리면 워크북을 채우지 않고 멈춘다.** 사람에게 이렇게 묻는다 —
  「이 회사는 현금흐름할인법으로 값을 내기 어렵습니다. **대안으로 생애주기 단계에 따른 배수로 주당가치를 내볼까요?**」
  하나만 걸리면 진행하되 그 자리를 어떻게 다뤘는지 적고,
  영구가치 비중이 상한에 걸리기 쉬운 회사라는 것을 멈춤에서 미리 알린다.
  **넷째 — 기준 시나리오의 영업가치가 순차입금 + 비지배를 못 덮는가**(S8-09 — 엔진 기준 시나리오의 주주가치(2번 66) ≤ 0). 걸리면 멈춤 문항에
  대안 평가 규칙의 대안 값을 함께 올린다 — `python 스크립트/대안평가.py <가정.json>` 이 C2 표본의 EV/매출 · EV/EBITDA · PER · PBR 중앙값 · 사분위와
  주당가치 규칙의 브리지로 주당 값을 낸다(단계와 배수는 사람이 고른다). 자체검사 ㉞ 의 영구 이자보상은 영구 차입(목표 D/E 면 영구가치의 부채 몫, 아니면
  기준일 차입 × (1 + g)^예측 길이)으로 잰다
  **억지로 값을 만들지 않는다**
- **검산은 받아 온 자리에서 먼저 한다.** 워크북에 넣기 전에 여섯을 돌린다 —
  유동·비유동 중복 계정명, 소계와 구성 항목의 합, 매출−매출원가−판관비=영업이익,
  영업이익−영업외손익−법인세비용=당기순이익(법인세가 수익이면 부호가 뒤집힌다), 자산총계=부채총계+자본총계,
  **사용권자산 ↔ 리스부채 짝**(2026-10-16 — 19 사용권자산이 있는데 39 · 47 리스부채가 비면 리스부채를 기타금융부채 · 기타채무에 묶어
  공시한 회사다. 리스 비중이 큰 유통 · 외식 · 항공 · 숙박에서 이자부부채가 통째로 작아지고, EBITDA 에서 빠진 리스비와 겹쳐 가치가
  이중으로 부푼다. `dart_원천.py` 가 「리스부채 짝 끊김」 주의(M-06 critical)와 후보 금액을 낸다 — 주석으로 39 · 47 로 옮긴다).
  2026-12-03(2차 회차 결함 8): `_raw/사업YYYY` · `_raw/반기` 원문이 있으면 `dart_원천.py` 가 주석 표를 먼저 읽는다. 기타금융부채 명세의 리스부채를
  구성 합이 같은 13번 줄(35 · 52 등)에서 갈라 39 · 47 로 옮기고, 77 · 78 은 현금흐름표 주석 조정 내역, 75 는 금융원가 명세 「이자비용」 에서 채운다.
  출처는 산출의 `원천근거`(출처, 기준일, 확인상태)에 적는다. 묶인 줄을 못 가리면 옮기지 않고 「묶임: 어느 줄에 들어 있음」 을 남긴다
  **워크북 검증 블록은 두 번째 그물이지 처음 잡는 자리가 아니다**
- **한 번 연 보고서에서 필요한 것을 다 뽑는다.** 요약 재무제표에 없는 것이 뒤 단계마다 하나씩 필요해지는데,
  그때 가서 받으러 가면 같은 보고서를 다시 열고 파서를 다시 짠다. **주석과 본문을 처음에 같이 훑는다.**

  **앞단 본문에서 뽑을 것** — 사업의 개요 · 사업부문 구분 · 생산능력과 생산실적과 가동률 ·
  매출 실적과 가격변동추이 · 수주 상황과 주요 계약 · 임직원 현황 · 설비투자 계획 · 주주에 관한 사항.
  사업부문은 유사기업을 고르는 재료이고, **가동률은 물량을 축으로 삼을 수 있는지를 가른다**.
  판가와 가동률은 A3(`동인원천.py`)가 뽑는다 — 「주요 제품 등의 가격변동추이」 표 → `판가공시`(품목별 기간 단가), 「생산실적 및 가동률」의
  가동률 표 · 문장 → `가동률공시`(0~1). 표가 없고 문장뿐이면 「확인 불가 — 까닭」이다. 판가는 판매단가 변동률(34 꼴 · 6s3)의 근거 후보이고
  (공시가 웹을 이긴다 — B2 CP3 보다 먼저 본다), 가동률은 자체검사 ⑨ 의 관측 최고 가동률이 된다(S2-13)

  **주석에서 뽑을 것**
    비용의 성격별 분류 (종업원급여·감가상각비·원재료) — 제조와 판관으로 배분할 재료
    판매비와관리비 명세 · 차입금 명세(이자율 범위·만기) · 금융수익비용 명세(이자비용 단독)
    법인세 주석(유효세율 조정·이월결손금·이연법인세) · 영업부문 정보
    발행주식총수와 자기주식수 · 신용평가에 관한 사항 · 종속관계기업과 비지배지분
    계약부채·선급금·미수금·미지급금·충당부채
- **미국 기업이면 `companyfacts`를 통째로 받는다.** 그 회사가 태깅한 **모든 항목의 모든 연도**가 한 JSON에 들어 있다.
  분기·연도별로 나눠 부르지 않고 한 번 받아 그 안에서 꺼내 쓴다
- **미국 기업의 서술은 최신 10-K(외국계 발행인이면 20-F) 한 건에서 다 뽑는다.**
    Item 1 Business (사업부문·고객 집중도) · Item 1A Risk Factors · Item 2 Properties (생산설비) ·
    Item 7 MD&A (부문별 실적과 회사의 설명, 물량·단가 언급)
    주석 — Segment information · Revenue disaggregation (제품별·지역별) · Leases · Debt ·
    Income taxes (유효세율 조정·이월결손금·이연법인세) · 표지의 발행주식수
  **국내와 다른 자리가 셋이다.** 신용등급은 10-K 의 MD&A·유동성 절에 스스로 적는
  회사가 있다(코카콜라류) — **10-K 본문을 먼저 훑고**, 없으면 신평사나 IR, 그래도 없으면 합성등급으로 간다.
  리스는 운용·금융 각각 유동·비유동 **최대 넷**인데, 있는 것만 더한다 — 금융리스가
  없거나 차입금에 이미 포함된 회사(코카콜라류)가 있으니 태그 유무와 중복을 함께 확인한다.
  임직원 수와 급여가 국내만큼 안 나온다. **주주 정보는 10-K에 없고 DEF 14A를 따로 받는다**
- **조회 응답 원본을 파일로 남긴다.** 뒤 단계는 그 파일을 읽는다. **같은 보고서를 두 번 열지 않는다.**
  여러 갈래로 나눠 돌릴 때 특히 그렇다. 나중에 다시 부르면 **값마다 소유 갈래를 하나씩 두는 규약이 깨진다**
- **미매핑 목록은 재작업 예고다.** 계정 자동매핑을 쓰면 매핑 안 된 계정이 남는다. 그 목록을 **파일로 남기고 금액이 큰 것부터 확인한다.**
  미매핑이 남은 채로 다음 단계에 가면 소계가 안 맞아 워크북을 다 만든 뒤에 되돌아온다
- **매핑표는 앞 종목 기준으로 만들어져 있다.** 업종이 다르면 안 맞는 계정이 무더기로 나온다. 그 사실을 이상 징후로 읽지 말고 **이 종목의 계정을 확인하는 일로 받는다**

**새로 판정한 계정은 작업 폴더 안에 쌓는다 — 공용 매핑표를 작업 중에 고치지 않는다.**

「작업 폴더 밖을 뒤지지 않는다」와 「한 번 알아낸 것을 두 번 알아내지 않는다」가 여기서 부딪히는데, **시점을 갈라 두면 부딪히지 않는다.**

- **작업 중에는 격리한다.** 공용 매핑표는 0단계에서 작업 폴더로 복사해 온 사본을 쓰고, 그 사본만 고친다.
  **저장소나 다른 종목 폴더의 원본을 작업 중에 건드리지 않는다.** 그 종목의 판정이 남의 작업에 조용히 섞이면 되돌릴 수가 없다
- **이 종목에서 새로 판정한 계정은 `계정매핑_추가분.json`에 따로 쌓는다.** 계정 이름·태그·어느 항목에 넣었는지·왜 그렇게 판정했는지 넷을 적는다.
  사본을 통째로 덮어쓰지 않는 이유는 **무엇이 원래 있던 것이고 무엇이 이번에 는 것인지**가 보여야 하기 때문이다
- **승격은 종목이 끝난 뒤 사람이 한다.** 추가분을 놓고 「이 판정이 다른 회사에도 맞는가」를 보고 저장소 매핑표에 넣는다.
  업종에만 맞는 판정이 공용으로 올라가면 다음 종목이 그것을 물려받는다. **판단이 필요한 일이므로 후보와 근거만 내고 고르지 않는다**

정리하면 **격리는 작업 중에, 축적은 작업 뒤에** 한다. 두 규칙이 같은 시점에 부딪히지 않는다.
**과거 관측 증가율만으로 물량을 세웠으면 그것이 어느 제품의 관측인지 적는다.** 제품이
바뀌는 중인 회사에서 옛 제품의 증가율로 새 제품의 미래를 세우면, 지금 이 회사를 움직이는
것이 모델에 한 줄도 안 들어간다. 회사가 공개한 제품 로드맵·수주잔고·고객의 설비투자 발표는
공시가 아니어도 **회사 발화와 관측으로서 근거가 된다** — 그것도 없으면 세우지 않되,
무엇을 못 담았는지를 판정 문장에 적는다.

**현금흐름표의 상각비 라인 금액과 XBRL 태그 값을 대조한다.** 회사가 상각비를
회사 확장 태그로만 올리면 companyfacts 에 없고, 표준 태그(Depreciation)는 유형자산
감가상각만이라 무형·사용권자산 상각이 빠진다. 다르면 원문 라인의 값을 쓰고 출처를 갈라 적는다.

**원문은 보고 기간 · XML 로 고른다(2026-10-25 FX-A — 유니버스 국내 본문 187개 중 9개를 말없이 버리고 5개를 한 해 밀어 읽던 결함).**
- **보고 기간은 표지에서 읽는다** — 「사업연도 … 부터 … 까지」의 한글 날짜 · 점 날짜(DART 문서 6.x 판) 모두. 정정 보고서는 앞의 정정 신고 쪽을 건너 표지까지
  내려가 읽는다(정정일 · 최초제출일을 사업연도로 읽으면 회계연도가 한 해 밀린다). 그래도 못 읽은 원문은 버림 목록(`원문버림`)에 적는다 — 말없이 버리지 않는다.
  재무기준일 보고서를 못 읽으면 경보(`원문경보`)
- **표는 XML 로 읽는다** — 원문 곁의 XML(받아 둔 그대로)을 격자(`스크립트/공시표.py` — ROWSPAN · COLSPAN 펼침)로 읽어 병합 행 · 「-」 칸의 자리를 지킨다
  (txt 는 병합이 사라져 열이 밀린다). XML 이 없으면 옛 txt 길
- **표 읽기는 기준일 보고서부터** — 가장 늦은 기간의 보고서(반기 · 분기 포함) 먼저, 그다음 사업보고서를 늦은 것부터. 가동률 · 수주 · 투자 · 약정은 기준일 반기 표가 먼저다.
  표의 주제(능력 · 실적 · 가동률 · 수주 · 투자)는 앞 글의 번호 머리 바로 뒤 첫 주제 낱말로 가른다. 각주(※ · *)의 낱말은 주제가 아니다
- **미국 · 해외 발행사도 기준일 분기 보고를 받는다(2026-10-25 FX-C)** — `sec_fetch.py --기준일` 이 기간 끝 ≤ 기준일 + 7일 중 가장 늦은 정기 보고(52/53주 결산 허용 ·
  제출이 기준일 뒤여도 그 기간을 담았으면 첫 출처 — 국내 반기보고서와 같은 자리) + 직전 보고 + 기준일 앞 마지막 연차 + 기준일 뒤 첫 보고를 받는다. 해외 발행사(20-F · 40-F)는
  기준일 − 30 ~ + 120일의 6-K 첨부를 열어 기준일 분기를 담은 것만 `6K_<제출일>_<n>.htm` 으로 남긴다. 무엇을 왜 받았는지 `_raw/sec_공시고르기.json`.
  읽기는 `python 스크립트/미국원천읽기.py --기준일 <재무기준일> --평가기준일 <평가기준일>` → `_raw/미국원천.json`(공시 표지 · Item 1 · 2 · MD&A 조각 · 약정 · capex 가이던스(공표일) · RPO ·
  기준일 누계(회계연도 누계 — 분기 보고의 TTM 아님) · 유형자산 자산군(열은 머리의 연도로) · 능력 문장 · 인원 · 통화 섞임 · 구조 단절 후보). 태그 목록은
  `스크립트/미국약정태그.json`(설정 — 코드에 회사 이름 없음). A3 · F 가 이 파일을 읽는다(없으면 옛 회차처럼 `10K_*` 를 직접).
  날짜 둘 — 이 불릿의 「기준일」 은 모두 재무기준일 F 다(`--가정` 이면 `기준일.재무기준일`). `미국원천읽기.py` 는 보고 고르기를 F 로 하고,
  **capex 가이던스의 「기준일뒤」 경계는 평가기준일 T** 로 긋는다 — (F, T] 에 공표된 가이던스는 첫 예측 열 추정의 근거로 쓴다(계약 0-5). T 를 안 주면 F = T(옛 동작)
- **미국 · 해외 발행인의 부문 매출 · 부문 손익은 XBRL 인스턴스의 차원 사실에서 받는다(2026-10-25 Y3-2 C).** companyfacts 는 비차원 사실만 싣는다 — 부문 축이
  붙은 사실은 어느 도구에도 오지 않아, 기준일이 기중이면 부문 누계 실적을 사람이 10-Q 원문 Segments 표에서 손으로 읽었다(T3 재현).
  `python 스크립트/sec_부문.py --raw _raw [--기준일 <재무기준일>] [--최대 4]` 가 `submissions.json` 에서 기간 끝 ≤ 기준일 + 7일인 XBRL 정기 공시 가운데
  **가장 늦은 연차 보고서 하나와 그 뒤 분기 보고서(해외 발행인은 XBRL 6-K)를 늦은 것부터** 골라(고침 판 /A 는 원판이 있으면 뺀다 · `--접수번호` 로 지정)
  인스턴스 · 라벨을 `_raw/xbrl/<접수번호>.xml` · `_lab.xml` 로 받고 → `_raw/부문매출.json`. A1 에서 미국 · 해외 발행인이면 `sec_fetch.py` 뒤에 한 번 돌린다 —
  부문이 하나인 회사는 「확인불가 · 항목 부재」 로 끝나 종료 1 이고 실패가 아니다. 신호 단계에는 넣지 않는다(값을 내는 원천 도구다). 지킬 것 —
    ① **축** — 표준 이름공간(us-gaap · ifrs-full · srt)의 `…SegmentsAxis` 꼴. 회사 확장 부문 축은 쓰지 않고 경보로만 적는다
    ② **맥락 꼴** — 부문 축 하나 · 부문 축 + 통합 항목 축의 영업부문 멤버(`OperatingSegmentsMember`)는 그 부문의 값(겹치면 하나). 부문 축 + 제품 · 지역 축은 부문 안
       분해라 뺀다. 통합 항목 축 하나만이면 영업부문 멤버는 「부문 합(공시)」, 부문 간 제거 · 전사 · 조정 멤버는 「축 밖 조정」 — 검산에만 쓴다
    ③ **개념은 실측으로 고른다** — 매출 · 손익 후보를 여럿 두고(손익은 회사 확장 부문 손익 개념도 이름 꼴로 받는다) 공시마다 「보고부문 × 기간 덮음 → 부문 합 검산
       통과 → 후보 차례」. 고른 까닭과 후보별 덮음을 `개념고름` 에 남긴다. 실측 여섯 곳의 부문 손익 측정치가 영업이익 넷 · 매출총이익 하나 · IFRS 영업활동 손익 하나로 갈렸다
    ④ **검산** — 보고부문 합 = 비차원 총매출(맞음) · 보고부문 + 기타 부문 + 부문 축 조정 + 축 밖 조정 = 총(맞음(조정 포함)) · 총을 다른 매출 개념에서 가져왔고
       계약 외 매출(`RevenueNotFromContractWithCustomer`)이 차를 메우면 맞음(총 개념 차). 그 밖은 매출이면 「어긋남」(종료 1) · 손익이면 참고. 허용은 공시 정밀도 한 눈금
    ⑤ **기간 id 는 키트 기간축 · 미국원천읽기 기준일 누계 표지와 같은 꼴** — 회계연도 = 그 기간이 속한 회계연도(52/53주 7일 허용) · FY2025A · 2Q26A(결산월에서 센 분기) ·
       1H26A · 9M26A. 12월 결산이면 `신고서재무.기간id` 와 글자까지 같다. 같은 칸이 여러 공시에 있으면 늦게 접수한 공시의 값을 쓰고 다른 값은 `이전값` 에(재작성 · 부문 재편)
    ⑥ **값은 인스턴스 그대로**(원 단위 · 부호 그대로). 13번으로 옮기는 일은 사람이 구분 ↔ 멤버를 적었을 때 `공시채움.py` ⑥ 이 한다(매출 분해 규칙의 불릿)
  실측(2026-10-25): SpaceX 10-Q 2Q26 — 1H26A Space 1,581 · Connectivity 7,548 · AI 3,379(합 12,508) 이 T3 가 원문 표에서 읽은 값과 차 0 ·
  Tesla 10-K FY2025 · 10-Q 3Q26 — 자동차 87,604 · 82,056 · 70,241, 에너지 10,086 · 12,771 · 8,428(FY2024A · FY2025A · 9M26A) 이 본선 손 값과 차 0 ·
  Amazon(부문 셋 · 10-K + 10-Q 둘) · Apple(9월 결산 52/53주 · 지역 부문 다섯) · Alphabet(기타 부문 · 전사 헤지 매출) · Novo Nordisk(20-F · IFRS · DKK) 검산 어긋남 0
- **정기보고서에 연간 재무가 3해 미만이면 신고서를 받는다(2026-10-25 Y1 · 설계 `연구/재무이력없음_20261025/02_설계.md`).** 상장 직후 회사 · 분할 신설회사는
  이력이 없는 것이 아니라 키트가 서류를 안 받은 것이다 — 감사받은 3개년 손익 · 현금흐름, 2개년 재무상태표, 부문 주석이 신고서에 있다. 스위치가 없으면 옛 동작이다.
  **미국**: `python 스크립트/sec_fetch.py --ticker <티커> --기준일 <재무기준일> --신고서` 가 S-1 · S-1/A · F-1 · F-1/A · 424B1 · 424B4 · 10-12B(· /A) 가운데 기준일 앞
  마지막 공모 회차(가장 늦은 제출에서 180일 안)의 확정 판 하나를 받는다(424B4 > 424B1 > 최신 S-1/A · F-1/A > S-1 · F-1 · 10-12B · DRS 는 열지 않음) →
  `_raw/신고서_<양식>_<접수번호>.htm`(양식의 「/」 는 뺀다) · `.txt` · `sec_공시고르기.json` 「신고서」 칸. **신고서 재무는 XBRL 태깅이 없는 일이 많아**(실측 companyfacts
  연간 사실 0건) HTML 표를 읽는다 — 칸 줄(「이름 | 값 | 값」)과 세로 줄(점선 머리 줄 뒤에 기간 수만큼 숫자 줄이 하나씩) 두 꼴.
  **국내**: `python 스크립트/dart_fetch.py --회사 <고유번호> --기준일 <재무기준일> --신고서`(`--신고서만` 은 통째 받기를 건너뜀)가 발행공시(C)를 기준일 앞 7년 창으로 한 번
  부르고, 대상의 증권신고서(지분증권) 마지막 묶음의 확정 판(투자설명서 마지막 판 > 신고서 정정 마지막 판 > 원 신고서 · 첨부정정 · 정정제출요구 단독은 고르지 않음)을 받는다.
  **대상 자신의 신고서가 없고 분할로 생긴 회사면 분할회사를 원문에서 잇는다** — 대상 사업보고서의 분할 문장(「○○㈜에서 인적 분할되어」 꼴)의 이름을 고유번호 대조표와
  **정확히** 대 본다(㈜ · (주) · 주식회사 · 빈칸만 뗌 · 부분 문자열 금지). 가장 많이 가리킨 이름이 하나일 때만 잇고, 동률 · 같은 이름 여럿이면 멈추고 후보를 적는다
  (`--분할회사 <고유번호>`). 이은 뒤 그 회사의 증권신고서(분할) 확정 판과 분할기일이 든 해의 사업보고서(감사보고서 주석의 분할 · 중단영업)를 받는다 →
  `_raw/신고서/<접수번호>/` · `dart_공시목록_<C|A>_<고유번호>.json` · `dart_신고서고르기.json`. 일일 한도(020)면 멈추고 `남은받기` 에 적는다.
  **읽기**: `python 스크립트/신고서재무.py --raw _raw --기준일 <재무기준일> [--시장 KR]`(또는 `--가정 가정.json`)(국내는 `신고서재무_국내.py` 가 읽는다 · 표는 `공시표.py` 격자) →
  `_raw/신고서재무.json`(「신고서재무/1」 — 가정_스키마). 지킬 것 —
    ① 값은 원문 표에서만(웹 · 언론 숫자 금지) · 단위 머리로 백만 단위 · **부호는 원문 표시 그대로**(괄호 = 음수 · 현금 유출 음수 · 비용 줄은 원문이 양수면 양수)
    ② **감사구분은 감사인 보고서 의견 문단이 덮는 기간에만 「감사」** — 신고서 중간 재무는 「미감사 중간」, 문단이 덮지 않거나 못 읽은 연간 표는 「미감사」(경보)
    ③ **감사받지 않은 이력은 참고다** — 분할 신고서의 부문 재무(검토 · 경영진 배부)는 `참고이력: true`, 분할회사 감사보고서 주석의 중단영업은 감사 관측(원천종류
       「분할회사 주석」). 둘은 별도 배부 ↔ 연결로 기준이 달라 한 시계열로 잇지 않는다. 짧은 첫 사업연도(설립 · 분할)는 FY 로 부르되 `개월` · `짧은기` 를 남긴다
    ④ **보고실체변화를 원문 문장에서 찾는다** — 공통지배 소급 결합 · 분할 · 주식분할 소급. 그 해가 앵커 표 구조 블록 경계 후보다(관문 ⑤ 재정의와 함께 Y2 가 읽는다)
    ⑤ 검산 셋(자산 = 부채 + 중간자본 + 자본 · 매출 − 비용 = 영업이익 · 부문 매출 합 = 매출) — 어긋나면 값을 고치지 않고 「어긋남」. 종료 1 = 검산 어긋남 · 매출 못 읽음 ·
       서류 없음(확인불가 「항목 부재」 는 정보)
  실측(2026-10-25 · 기준일 2026-06-30 · 회차 `회차_신고서_20261025/`): 미국 신규 상장사 하나 — 424B4 하나에서 3개년 손익 · 현금흐름 · 2개년 재무상태표 · 부문 셋 ·
  1Q 중간 · 보고실체변화 셋(공통지배 소급 결합 둘 · 5대1 주식분할 소급) · 검산 13건 통과. 국내 분할 신설회사 하나 — 사업보고서 분할 문장 27개가 한 회사를 가리켜 이었고
  (OpenDART 신고서 5회), 중단영업 2023(감사) · 분할 부문 2020 ~ 2023 반기(검토 · 참고) · 정기 10개월 첫 기 · 검산 7건 통과. 국내 일반 공모 한 건에서 증권신고서 경로
  (감사 3개년 · 1Q 중간 둘 · 검산 6건)
- **감사받은 연간 해 수는 정기 앵커와 신고서재무를 합쳐 센다 — `이력판정.py`(2026-10-25 Y2 · 관문 ⑤ 재정의).** 신고서재무를 돈 뒤 앵커 층과 같은 때에
  `python 스크립트/이력판정.py --raw _raw --기준일 <재무기준일> [--시장 KR|US] [--앵커에보태기]`(또는 `--가정 가정.json`) → `_raw/이력판정.json`(「이력판정/1」 — 가정_스키마).
  **센다** — 정기 앵커의 해(매출 · 영업이익이 읽히는 해) + 신고서재무의 감사 · 개월 10 이상(짧은 첫 사업연도는 세고 경보) · 참고 이력 아님 · 매출 있음 기간.
  **세지 않는다** — 미감사 중간 · 미감사 · 검토 · 경영진 배부 · 분배 시점 · 개월 10 미만 조각(까닭과 함께 `제외[]`). 같은 회계연도는 **정기가 쥔다**(다르면 `겹침[]` 에 둘 다 · 경보).
  **구조 블록 경계** — 분할 전 사업(분할회사 주석 · 신고서의 분할 대상 사업)에서 대상(정기 · 대상 자신의 신고서)으로 넘어간 해는 「원천 바뀜」, 신고서 `보고실체변화[]` 의
  분할 · 사업결합 해는 경계, 공통지배 소급 결합 · 주식분할 소급은 경계가 아니라 「소급」 표지(신고서가 전 기간을 한 보고실체로 고쳐 적었다). 같은 등록 회사가 신고서에서
  정기로 넘어간 것은 경계가 아니다. **해 수는 가장 최근 구조 블록 안에서 센다** — 관문 ⑤ 의 뜻은 같은 회사의 비교 가능한 연간이 세 해 있느냐다. 경계 앞 해는 버리지 않고
  관문 ② 재료(부호 · 진폭)와 앵커 관측(표지 달린 해)에만 쓴다(`전체해수` · `블록시작`). 실측(분할 신설회사): 경계 앞 2023 매출이 경계 뒤 2024(10개월)의 1/3.5 였다.
  **경로** — 해 수 3 이상 「평소」 · 1 ~ 2 「젊은 회사」(DCF 적합성 ⑥ 이 걸린다) · 0 「범위 밖」. 관문 ② 재료는 합친 해로 국내 `dart_fetch` · 미국 `sec_앵커` 의 같은 함수로 다시 센다.
  **`--앵커에보태기`** — 감사 연간 가운데 정기 앵커에 없는 해를 앵커 파일에 그 꼴 그대로(국내 fnltt 항목 · 미국 표 줄) 보태고 `원천` 표지를 단다(고치기 전 판
  `<앵커>_신고서보탬전.json` · 두 번 돌려도 같은 파일 · 앵커가 없으면 새로 만든다). **부호를 모델 규약으로 바꾸는 자리가 여기다**(매출 양수 · 영업 손실 음수 · 비용 양수).
  **참고 이력은 앵커 최상위 `참고이력[]` 에만 둔다** — 앵커를 읽는 여섯 곳(`dart_원천` · `동인원천` · `이례표시` · `자체검사` · `정상화` · `조합이례도`)은 고치지 않아도
  관측 범위 · 상하한 · 정상화 · 기저율 대조에서 뺀다(회색 행). 받기기록의 해 수 · 부호전환수 · 관문2재료 · 진폭 · 영업이익률 최저 · 최고 · 평균은 합친 해로 다시 쓴다.
  보탠 해는 A2(`dart_원천.py`)가 앵커 네 줄(관측)에만 쓰고 **13번 실적 열에는 쓰지 않는다**(재무상태표 칸이 없고 보고실체가 다를 수 있다 · 주의 한 줄).
  국내 신고서 정기 읽기(`신고서재무_국내.정기읽기`)도 보탠 해를 건너뛴다(보탠 값이 「정기」 로 되돌아오는 순환을 막는다). **정기 받기(`dart_fetch.py --앵커만` ·
  `sec_앵커.py`)를 다시 돌렸으면 보태기를 다시 돈다** — 받기는 보탠 해를 남기지만 최상위 `참고이력` 을 지운다.
  실측(2026-10-25 · 회차 `회차_신고서_20261025/`): 국내 분할 신설회사 — 감사 연간 셋(분할회사 주석 2023 · 정기 2024 10개월 · 2025) · 최근 블록(2024 ~) 해 수 2 →
  젊은 회사 · 경계 2024(분할 · 원천 바뀜) · 참고 이력 4 · 관문 ② 전부 흑자. 미국 신규 상장사 — 신고서 2023 ~ 2025 해 수 3 → 평소 · 소급 표지 셋 · 관문 ② (−, +, −).
  산출(`신고서재무.json` · `이력판정.json` · `미국원천.json` · `원천_조립.json` · `동인원천.json` · `투자능력.json`) 머리에 `재무기준일`(F)이 서고 `평가기준일` 은
  T(알 때 — `--가정` · `--평가기준일`) · 모르면 지금처럼 그 날이다. 재무 날짜를 읽는 도구는 `재무기준일` 을 먼저 본다(`기준일인자.재무날짜읽기`)
- **미국 인원은 네 길로 읽는다(2026-10-25 FX2-C · FX2-A).** 차례: PN 산출(`직원수_10K.json`) → `dei:EntityNumberOfEmployees` → PN 본문 정규식 →
  `미국원천읽기.본문인원`(① 「As of <날짜>, … had/employed (approximately) N … employees/people」 ② 「N person-strong team」 ③ 각주 번호가 수와 낱말 사이에 낀
  「workforce … comprised of N people」 ④ 20-F 「Employees」 절 표 — 머리의 연도 열 · Total 줄). 날짜가 기준일 + 7일 뒤인 후보는 버리고 가장 늦은 날짜 → 표 →
  큰 수 차례. 인원의 기준일이 비면 A3 가 10-K 파일 이름의 결산월 · 연차 보고서 기간 끝으로 회계연도를 잡아 541 · `사업지표.직원수` 에 넣는다(실측: 미국 21곳 16 → 21)
- **재무기준일 뒤 · 평가기준일까지의 자본거래는 공시에서 모은다(2026-10-25 날짜 둘 — `사이자본거래.py`).** F 의 재무상태표에는 그 사이의 증자 · 자기주식 ·
  배당이 없다. `python 스크립트/사이자본거래.py --가정 가정.json --회사 <고유번호>` (미국 `--국가 US --ticker …`) → `_raw/사이자본거래.json`(「사이자본거래/1」).
  ① 결과(증권발행실적보고서 · 발행결과 자율공시 · 자기주식 취득 · 처분 결과보고서 · 신탁 해지결과 · 전환 · 교환 · 신주인수권 · 주식매수선택권 행사)만 다리에 든다 —
  결정(유상증자 · 자기주식 취득 · 처분 · 소각 · 무상증자 · 분할 · 감자)은 기록이다. 결정 기간이 (F, T] 를 걸치는데 결과가 없으면 **확인 불가**(실행분 미공시)
  ② 자기주식 결과보고서는 일자 줄을 (F, T] 로 가른다 ③ 처분 목적 · 상대방이 보수 · 보상 · 임직원이면 현금 0(주식수만) · 확인 필요 표지
  ④ **배당** — 결정일 ≤ F 면 반영하지 않는다(F 재무상태표의 미지급배당금 또는 F 전 지급 — F 앞 120일 결정까지 훑어 표지한다). F < 결정일 ≤ T 면 지급일 ≤ T,
     지급일이 없으면 배당기준일 ≤ T 일 때 반영(T 주가는 배당락 뒤 · T 에 미지급배당금). 배당기준일이 T 뒤면 반영하지 않는다
  ⑤ 소각은 유통주식수를 바꾸지 않는다 ⑥ 전환 · 교환은 주식수만(사채 금액은 재무기준일 이자부부채에 들었는지 사람이 보고 131 에 더한다)
  ⑦ 못 읽은 사건은 0 으로 메우지 않는다. 미국은 10-Q 가 T 뒤라 8-K 배당(주당 × 표지 주식수 — 참고)과 「사람이 적는다」 줄(자기주식 매입 · 행사 · 공모)이다.
  그다음 `공시채움.py 가정.json --적기` ⑦ 이 13번 131 ~ 135(기준일 열)와 `관측.사이자본거래` 를 채운다(이월 판에서만 — 02_줄번호 3절).
  기본 사슬 `회차실행.py 돌기` 는 F ≠ T 면 원천 뒤에 이 둘(「사이」 · 「사이채움」 단계)을 돌린다. 파일이 없거나 날짜가 가정과 다르면 자체검사 경보 · 넘긴몫 `사이미실행` · 납품관문이 막는다(미국시험 4회차).
  실측(2026-10-25 · F 2026-06-30 · T 2026-10-23 · 국내 메모리 대형사): 사건 8 · 반영 3(ADR 원주 제3자배정 증자 · 보상 처분 82주 · 분기 배당) ·
  진행 중 자기주식 취득 결정 하나가 확인 불가(취득 기간이 T 뒤에 끝나 결과보고서가 T 뒤) · F 앞 배당 결정 하나는 미지급 표지 · 두 번째 돌기 OpenDART 0 콜

**외국 발행인(20-F · 40-F)과 대만 회사(2026-10-24 W13).**
- **A1 은 `sec_fetch` 뒤에 `sec_xbrl보충.py --확인만` 을 돈다** — companyfacts 가 늦게 싣는 공시가 있으면 보충한다(실측 TSM: FY2025 20-F 가 접수 반년 뒤에도
  companyfacts 에 표지 주식 수 하나만 실려 원천 조립이 FY2024 에서 멈췄다). `sec_원천.py` 가 submissions 를 보고 빠진 공시를 주의로 알린다.
- **대만 회사(ADR 포함)의 반기 · 분기 열은 MOPS 에서** — 20-F 발행인도 반기 재무는 SEC 에 XBRL 로 오지 않는다(6-K 문서뿐). `tw_원천.py --종목 … --연도 … --분기 …`.
  다리 넷(대만 확장 태그 → IFRS 표준 이름): 營業成本 OperatingCosts → CostOfSales · 營業毛利 → GrossProfit · 현금흐름 조정 감가상각 · 상각 → DepreciationExpense ·
  AmortisationExpense · 一年內到期長期負債 → CurrentPortionOfLongtermBorrowings. **지급 · 취득 칸은 양수로**(IFRS 정의 — MOPS 는 sign="-" 로 낸다).
- **IFRS 대응표 38 유동성장기부채**(`sec_원천.IFRS잔액표`) — 합계 태그(CurrentPortionOfLongtermBorrowings)를 먼저. 종전 표에 38 이 없어 IFRS 발행인의
  1년 안에 갚을 사채 · 장기차입이 이자부부채에서 통째로 빠졌다(TSM 2025년 말 1,369억 대만달러).
- **ADR 회사의 종가는 표시통화 원주 종가로** — 미국 ADR 은 원주와 비율(TSM 1 ADR = 원주 5주)과 프리미엄이 달라 역산 · 시가총액을 어긋나게 한다.

## 매출 분해 규칙

**스킬 `매출스트림-조사`는 이 규칙의 웹 쪽 재료(축 후보·관측치·시장 규모)를 모은다.** 공시가 주는 만큼의 판정과 방법 후보 표는 합류에서 낸다 — 공시 분해와 웹 산출물을 나란히 놓아야 하는 일이다(판정 파일 `_raw/매출구분판정.json`).

- 매출을 다루기 전에 이 회사가 무엇을 팔아 돈을 버는지 먼저 규정한다.
  매출 스트림마다 P(단가)와 Q(수량)에 해당하는 것을 이름으로 적는다
- 매출 추정 방법은 후보와 근거를 제시하고 고르지 않는다.
  P×Q / 생산능력 / 수급 결합(점유율 + 생산능력) / 시장×점유율(대조 전용) / 성장률 중
  이 회사의 자료로 실행 가능한 것과 불가능한 것을 갈라 보고한다(목표 역산은 v13 에서 걷었다 — 아래 ④)
- 제품별 단가와 물량이 공시에 있는지 먼저 확인한다.
  단가가 금액인지 변동률인지 구분해 보고한다
- 없으면 지어내지 않는다. 부문마다 공시가 주는 만큼으로 가고, 안 되면 한 칸 내려간다(번호로 부르지 않는다 — 방법 이름으로)
    단가 · 물량 모두 공시 → P × Q / 매출 + 물량 절대치 → 단가 역산(근사치임을 밝힌다) / 매출 + 단가 변동률 → 물량 지수 역산 /
    부문별 매출만 → 부문별 성장률 / 매출이 한 줄 → 성장률(시장 규모 × 점유율은 대조로)
- **고객 수 · 고객당 매출이 공시되면 매출 구분의 경로를 그 곱으로 세울 수 있다 — 원가는 공시 단위(부문)로 둔다(1.1.6 — `스크립트/고객경로.py` ·
  최상위 `고객경로` · `_raw/고객경로.json` 「고객경로/1」 · 자체검사 62 · R-176).** 엔진에 새 경로를 박지 않는다 — 수준 경로가 이미 판매량(고객 수 — 판매량꼴 = 저량:
  기간 길이로 연환산하지 않는다) × 판매단가 지수(고객당 매출)다. 선언 블록 {구분, 이름, 합칠구분(고객 수가 여러 부문에 걸쳐 한 줄로만 공시될 때 — 그 구분의 실적
  매출을 더하고 걷는다), 부문(원가 단위 — `_raw/부문매출.json` 멤버 · 비면 `_부문멤버`), 고객수{실적 · 기말 · 경로(시나리오 × 열) · 출처}, 고객당매출{변동률(시나리오 ×
  열 · 전년 대비) · 출처}, 순매출유지율 · 잔여이행의무(선택 — 대조 줄), 근거}를 `python 스크립트/고객경로.py <가정> --쓰기` 가 엔진 칸(구조.매출구분[s] · 6s0 · 6s1 · 6s3 ·
  표 6s7 · 원천 550+s · 555+s · 580+s · 586+s · 594 · 근거 · 원천근거)으로 옮기고 엔진 매출 = 기준 매출 × 고객 수 ÷ 기준 고객 수 × 고객당 매출 지수 × 기간을
  스스로 대조한다. 옮기면 없어지는 줄(증가율 경로 · 합친 구분)을 가리키는 자리(driver · 신호 · 서사연결 · 반대 논거 바꿈 …)가 있으면 멈춘다(`--걷기`).
  **원가 · 인건비 · 투자가 판매량에 연동하면 고객 수가 그 물량이 된다** — 멈추고 `--원가 매출`(연동기준 판매량 → 매출액 · 원가를 공시 단위에) 또는 `--원가 고객`
  (고객 수를 따르게) 가운데 하나를 고른다. 매출 구분과 부문이 갈리므로 **실적 열마다 「구분 매출 합 = 부문 매출 합」 검증행(차이 0 이어야 함 · 허용 0.5%)**을
  점검(자체검사 62)이 싣는다. 코호트 단위(가입 연도별 고객의 매출 확장)는 넣지 않는다 — 공시 자료가 없다
- **젊은 회사 경로는 `도착점` 블록에 적고 `도착점짓기.py` 로 엔진 칸에 옮긴다(2026-10-25 Y3 — 엔진에 새 경로를 박지 않는다).**
  위 줄의 「시장 규모 × 점유율은 대조로」 를 지우지 않고 보완한다 — 이력이 짧거나 매출이 몇 배로 크는 회사는 도착점(시장 규모 × 점유율)이 매출의 출발점이다.
  이력판정 경로가 「젊은 회사」(감사 연간 1 ~ 2해)이거나 DCF 적합성 ⑥ 이 걸린 회사, 매출이 몇 배로 크는 회사는 `가정_템플릿_도착점형.json` 에서 출발해
  `도착점` 블록(사업 단위마다 기준매출 · 시장 규모 · 점유율 · 도착매출 · 경로 · 기준마진 · 목표마진 · 회전율 앞 · 뒤 · 서사 / 확장옵션 / 세율 / 안정 / 실패확률 —
  가정_스키마 「`도착점` 블록」)을 채운다. 엔진은 블록을 읽지 않는다. `python 스크립트/도착점짓기.py <가정.json> [--낼 …] [--점검]` 이 블록을 이미 있는 칸으로 옮기고
  엔진을 돌려 스스로 대조한다(허용 차 0.5% — 도착 매출 합 · 도착 마진 · 회전율 두 구간 · 예측기간 · 연차별 단위 매출 · 안정 자본비용을 적었으면
  영구 WACC(허용 1e-7)). 옮기는 규칙:
    사업 단위 → 매출 구분 하나씩. 기준매출 > 0 이면 증가율 경로(그 해 단위 매출 ÷ 앞 해 − 1 · 판매단가 줄 0 · TV = g · 밑은 13번 86 ~ 91 — 비면 적고 다르면 멈춘다),
      기준매출 = 0(출시 전 · 신사업)이면 수준 경로(밑값 = 판매단가 · 금액 Q · 판매단가 1).
      경로 꼴 = 직선 · 늦춤(가운데 해 ceil(N ÷ 2) = 기준 + 격차 ÷ 3 · 그 앞 해들은 가운데 해까지, 그 뒤 해들은 도착까지 남은 격차의
      20 · 30 · 40 · 50% …(0.1 씩 · 0.9 까지) · 끝 해 = 도착 — 다모다란 갱신 판. N = 10 누적 분율 0.0667 · 0.1467 · 0.2213 · 0.2773 · 0.3333 ·
      0.4667 · 0.6267 · 0.7760 · 0.8880 · 1) · 램프업(S 자) · `경로.분율`(선례 곡선)
    도착 매출 = 도착매출.값 → 비면 채택한 시장 규모 **한 줄** × 점유율. 시장 규모는 출처별로 나란히 두고 평균 내지 않는다(채택 둘이면 멈춘다).
      「회사 제시(걸러냄)」 은 채택 표시가 있어도 쓰지 않는다
    확장 옵션 → 시작연차 전 0 인 수준 경로 구분(빈 번호 1 ~ 5) · 시작연차 − 1 의 0 에서 도착까지 직선. **근거 문장(공시 · 계약 · 투자 결정의 원문)과 출처가 없으면
      짓지 않고** 기록 `모델밖가치` 에 — 역산에서 다룬다.
      마진은 `기준마진`(선택)이 있으면 단위 마진과 같은 꼴(기준연도 기준마진 → 도착연도 목표마진 직선 · 연차 k = 기준 + (목표 − 기준) × k ÷ N),
      없으면 시작연차부터 목표마진(2026-10-25 Y3-2)
    회사 영업이익률 → 원가 줄 둘(1 매출원가 · 5 판관비 — 매출액비율 · 실적 잔여 · 몫 = 마지막 회계연도 매출원가 ÷ (매출원가 + 판관비))이 열마다 받는다.
      회사 마진 = 단위 마진(기준마진 → 목표마진 직선, 도착연도에 닿는다 · 옵션은 기준마진이 있으면 같은 꼴, 없으면 목표마진)을 그해 단위 매출로 가중한 값. 엔진에 「마진 한 줄」 이 없어서
      열마다 손잡이가 있고 마진에 선형인 매출액비율 줄로 맞춘다. 인건비는 미분리(원가 줄이 인건비를 품은 총액 — 인원 경로가 블록 밖에서 마진을 흔들지 않게).
      상각 · 재고 변동 · 판관비 배분 · 개발비 자산화가 마진을 흔드는 몫은 엔진을 돌려 흡수한다. TV = 도착 마진 · 213(대조 기준값) = 도착 마진
    재투자 → 성장규칙 = 매출자본비율 · 859(열마다 · 시나리오마다). 목표 = Σ 단위 매출 증분 ÷ 그 단위 회전율(앞 1 ~ 5년차 · 뒤 6 ~ 10년차). 엔진 재투자
      (2번 21 − 20 + 22 — 운전자본 · 유지 투자와 상각의 차를 담는다)가 목표와 같게 859 를 맞춘다. 판매량연동 유지규칙은 상각연동으로 바꾼다(단위에 판매량 지수가 없다).
      라인 · 구분 없는 프로젝트가 남아 있으면 멈춘다(같은 성장에 투자가 두 번)
    예측기간 → 도착연도까지 연간 열(기중 평가면 잔여 기간 열이 첫 회계연도 — 연차 1). 모자라면 `연장.py` 의 `늘리기`(둔화 층)로 다른 줄의 늘린 열을 채우고,
      넘치면 `연장.py` 의 `되돌리기` 와 같은 규칙으로 빠진 열의 값을 지운다(2026-10-25 Y3-2 — 기중 기준일 판이 「예측기간이 도착연도보다 깁니다」 로 멈추던 자리).
      경계는 연차에 맞춘다 — 상세 연간 열 = 회전율 앞 구간 끝 연차(10년이면 5 · 아니면 ceil(N ÷ 2)) − (잔여 기간 열이 있으면 1), 수렴 = 나머지.
      그래서 수렴 열(연도별 WACC 가 걷는 열)이 언제나 연차 앞 구간 끝 + 1 ~ N 이다(10년이면 6 ~ 10 — 기중 6/30 = 2H + 상세 4 + 수렴 5). 상세가 3 ~ 10 밖이면 멈춘다 ·
      연장사유 T3 · T4 · 영구 WACC 를 따로 둔 판은 연도별 WACC 를 켠다
    세율 → 196: 수렴시작연차 앞은 시작, 그 해부터 도착연도에 끝(비면 `WACC.영구기간.한계세율`)으로 닿는 직선 · TV = 끝
    안정 → 212 = g(「무위험이자율」 이면 `WACC.영구기간` 의 무위험이자율) · 219 = ROIC. 자본비용을 적었으면 영구 βU 를 역산한다(2026-10-25 Y3-2 —
      엔진 칸을 새로 만들지 않고 같은 산식 안에서 값만 옮긴다): `WACC.영구기간` 의 무위험이자율 · 시장위험프리미엄 · D/E · 타인자본비용 · 한계세율을 두고
      βU 하나를 엔진 `wacc계산` 의 영구기간 WACC 가 그 값이 되도록 이분법으로 푼다(허용 1e-7). `WACC근거.10` 첫머리 「[도착점 역산] 영구기간 βU …
      — 안정 자본비용 x% 를 내는 βU」(예측기간 βU 의 출처는 「 / 예측기간 βU — 」 뒤에 남긴다). 영구 WACC 를 따로 두지 않은 판이면
      `구조.할인.영구WACC = 따로` 로 바꾼다(키트 기존 꼴 — 연도별 WACC 도 켠다). 워크북 3번 βU 영구 칸이 그 값을 보이고 근거가 역산임을 말한다(엔진 = 워크북).
      닿는 βU 가 없으면(βU 0 의 영구 WACC 가 이미 목표보다 높다) βU 를 두고 `옮길수없음` 에 적는다 — 대조가 어긋남으로 남는다
  칸마다 근거 4칸(`근거` — [딱지 + 출처, 기준일, 산정, 확인상태])과 `서사연결`(단위 서사 ↔ 그 단위 매출 줄 · 원가 비율 · 859)을 적고, 기록 `도착점짓기`
  (칸[]마다 값 · 출처 · 기준일 · 확인상태 · 서사연결[] 문장 ↔ 칸 · 대조[] · 거절[] · 모델밖가치[] · 옮길수없음[] · 처음{전판 · 걷은칸 · 바꾼것} ·
  단위경로[](단위마다 연차 1 … N 의 목표 · 엔진 · 누적 분율 — 옮겨 온 모델의 곡선과 견준다) ·
  재투자갈래{열[](CAPEX − D&A + 순운전자본 증가 = 재투자 · 목표 · 유지 · 성장 CAPEX) · 첫해CAPEX · 마지막실적CAPEX · CAPEX배수} ·
  연구개발자본화{…}(켠 판만 — 가정_스키마))을 남긴다.
  대조의 참고 줄 — 주당가치 · 반기 첫 열 두 줄(기중 기준일: 첫 해 연간 매출 ÷ 누계 실적 연환산(배) · 잔여 열 마진 대 누계 실적 마진(%p) — 값은
  바꾸지 않는다: 잔여 열 매출 = 첫 해 연간 경로 − 누계 실적 · 잔여 열 마진 = 경로 마진) · 첫 회계연도 CAPEX ÷ 마지막 회계연도 실적 CAPEX(크기의 배 —
  매입채무에 유형자산 취득 미지급이 섞여 순운전자본이 크게 풀리면 859 가 그만큼 CAPEX 를 부풀린다). 채택 시장 규모 연도가 도착연도와 다르면 경고 글이
  「연차로 같은지」(시장 연도 = FY기준 + 몇 · 도착연도 = FY기준 + N)를 함께 적는다 — 옮겨 온 모델이 「기준연도 + N」 을 N년차의 다음 해 숫자로 적는 일이 흔하다
  고치기 전 판은 처음 지을 때 한 번만 곁 `_raw/도착점짓기_전판_<이름>.json` 에 남는다. **두 번 돌려도 같은 파일이 난다** — 블록을 고쳤으면 다시 돌린다.
  도착점짓기가 쓰는 줄(매출 구분의 30 · 34 꼴 · 6s0 · 80 · 112 · 859 · 196 · 212 · 213 · 219 · 안정 자본비용을 적었으면 `WACC.영구기간.베타u` · `WACC근거.10` 첫머리 ·
  연구개발비 자본화 블록을 적었으면 `구조.투자.연구개발자본화` · `구조.투자.연구개발원가줄` · 804 · 805 · 810 + d)은 손으로 고치지 않는다 — 다시 지으면 덮인다.
  **국내 회사(메타.국가 · 없으면 표시통화 KRW)는 `도착점.조정` 의 연구개발비 자본화 · 리스 재조정을 거절한다** — K-IFRS 제1038호 · 제1116호가 이미 자산 · 부채로
  올린다(이중 조정). 해외 회사의 연구개발비 자본화는 엔진 층으로 옮긴다(2026-10-25 Y3-2) — 블록 `도착점.조정.연구개발자본화` 를 객체로 적는다:
  {상각연수(2 ~ 10 정수), 매출대비(값 · {시작, 끝} 연차 1 → 도착연도 직선 · 연차 1 … N 목록), 과거{기간 ID: 비용 처리한 연구개발비}, 근거, 출처}.
  도착점짓기가 `구조.투자.연구개발자본화 = 예` · `연구개발원가줄 = 0`(매출액 × 804 — 원가 줄 둘은 짓기가 맞추므로 원가 줄 k 를 읽히면 고리가 생긴다) ·
  가정 804(연차별 · TV = 도착연도 값) · 시점가정 805 · 과거의 실적 열은 원천 536(비면 적고 다르면 멈춘다) · 그보다 오래된 해는 시점가정 810 + d 로 옮긴다.
  **켜면 맞추기 기준이 조정 기준이다** — 블록의 목표 마진 · 회전율은 연구개발비를 투자로 본 값(다모다란)이라 원가 비율은 조정 영업이익률(2번 119)이,
  859 는 조정 재투자(2번 117)가 목표와 같게 맞추고 도착 마진 · 영구 열 마진 · 회전율 대조 · 213 도 같은 기준이다. 같은 블록의 끈 판과 견주면 열마다
  조정 재투자 = 끈 판 재투자 · 보고 영업이익 + 115 = 끈 판 영업이익 · FCFF 차 = 법인세 차(비용 처리의 세효과 — 방법론 5-4 · 세금은 보고 기준)다.
  맨 참값(true)은 지어내지 않고 `옮길수없음` 에 「상각연수 · 매출대비 · 과거 연구개발비를 블록에 적는다」 로 남긴다. 조정 값이 확인 불가인 예측 열이
  있으면(읽는 해의 연구개발비가 비었다) 멈춘다. 연구 순투자(115)가 블록 회전율이 요구하는 재투자보다 크면 성장 투자를 0 아래로 둘 수 없어
  그 열이 `옮길수없음` 과 회전율 대조 어긋남으로 남는다(매출대비 · 회전율을 다시 본다). 리스 재조정은 엔진 칸이 없어 `옮길수없음` 그대로다.
  시나리오는 블록 한 벌이라 매출 경로가 세 시나리오 공통이다 — 비관 · 낙관의 축(점유율 · 목표 마진 · 회전율)은 사람이 고른다.
  짓기 뒤 `도착점가드.py`(기저율 가드 — 값을 고치지 않는 경보 · 근거 범위 · 「기저율 · 이례 신호 규칙」 절)를 돈다. 실패확률은 주당가치 규칙의 확률 가중 대조가 읽는다.
  **연결(2026-10-25 본선)** — `엔진/스키마.py` 최상위키에 `도착점` · `도착점짓기` 를 넣었다(엔진 · 붓기 · 자체검사가 「스키마에 없는 최상위 키」 경보를 내지 않는다).
  자체검사 ㉔(R-61 원가 · 판관 스택)는 도착점형의 원가 줄 둘에 내는 경보를 그대로 둔다 — 도착점짓기가 `스위치사유.원가스택` · `스위치사유.인건비산정방식` 에
  까닭을 적어 경보 끝에 실린다(목록으로 내리지 않는다 · 총괄 판단).
  실측(2026-10-25 · 키트 예시 가상도착(주) — 지어낸 숫자): 기준 FY2025 210,000 → 도착 FY2035 740,000 · 도착 마진 20.51%(단위 마진의 매출 가중) · 대조 0 어긋남 ·
  비관 · 낙관도 도착 마진 맞음. 기중 평가(6/30 · 물량·단가형 예시를 도착점으로) 판도 대조 0 어긋남
  Y3-2 뒤(2026-10-25 밤): 예시 주당 75,179.4원(늦춤 꼴 고침 — 종전 75,080) · 대조 맞음 18 · 참고 2 · 어긋남 0.
  T3 재현(다모다란 갱신 판 — `연구/재무이력없음_20261025/_Y3-2_A/실측_A.json`): 분율 없이 늦춤 꼴만으로 영업가치 1,236,702.6(기중) · 1,229,904.8(기말) — 분율 판과 같다(차 1e-9) ·
  확장 옵션 기준마진 0 이면 기말 1,224,448.006489 = 다모다란 값 · 안정 자본비용 8.25% → 영구 βU 0.721053 이 스스로 선다 ·
  6/30 판을 상세 5 · 수렴 5 그대로 지으면 상세 4 · 수렴 5 로 맞추고 연도별 WACC 가 FY2031 ~ FY2035 다섯 걸음(8.3745% → 8.2500%)으로 걷는다.
  연구개발비 자본화를 켠 T3 판(`_Y3-2_A/실측_A_연구.json` — 상각 5년 · 매출대비 0.20)은 기준연도 연구자산 13,717.2 · 상각 2,033.8 · 조정 6,609.2 가 다모다란 값과 같고,
  영업가치는 끈 판보다 +75,110.8(+6.1%)이다 — 키트가 세금을 보고 기준으로 두어 비용 처리의 세효과를 남긴 몫이라 **켠 판은 다모다란 값과 같아지지 않는다**
  (값 비교는 끈 판으로 · 켠 판은 투하자본 · ROIC 진단용)
- **엔진이 아직 못 담는 자리 — 도착점짓기가 걸리면 기록 `옮길수없음[]` 에 적는다(2026-10-25 Y3 · 엔진을 고친 것이 아니다).**
  이번 판의 블록 칸은 전부 기존 엔진 칸으로 옮겨졌다(예시 · 기중 평가 회차 모두 대조 0 어긋남). 옮길 수 없는 자리는 조건부로 다섯이다.
    ① 해외 회사의 연구개발비 자본화(`도착점.조정.연구개발자본화`) — **엔진에 들어왔다(2026-10-25 Y3-2)**: `구조.투자.연구개발자본화` · A-804 · 805 · 810 + d ·
       원천 536(8번 701~706 · 2번 115~119 · 141). 도착점짓기가 그 칸으로 옮긴다(옮길수없음에서 뺀다) — 블록은 객체 꼴(위 「해외 회사의 연구개발비 자본화는 …」) ·
       맨 참값은 옮기지 않는다(그때만 `옮길수없음` 에 남는다)
    ② 해외 회사의 리스 재조정(`도착점.조정.리스재조정` — 운용리스 비용이 영업비용 한 줄인 회사) — 영업이익 되돌림 줄이 없다. `스위치.리스부채포함 = 포함` 은 부채 · 상각 밑값만 맞춘다
    ③ 안정 단계 자본비용(`도착점.안정.자본비용`) — 2026-10-25 Y3-2 부터 영구 βU 역산으로 옮긴다(위 「안정」). 닿는 βU 가 없을 때만(βU 0 의 영구 WACC 가
       이미 목표보다 높다 — 무위험이자율 · D/E · 타인자본비용이 정한 바닥) `옮길수없음` 에 적는다. 엔진 자리가 아니다 — 사람이 그 셋이나 안정 자본비용을 다시 본다
    ④ 매출 구분 상한 6 — 사업 단위 다섯 + 확장 옵션이면 빈 구분 번호(1 ~ 5)가 없다(가정_스키마 「매출 구분 상한은 여섯」)
    ⑤ 자본 회수 — 단위 매출이 줄어 회사 매출이 누적 최고를 못 넘는 열(재투자 목표가 음수)은 성장 CAPEX 102 의 `max(0, …)` · 누적 최고(103)가 받지 못한다.
       원가 비율이 0 아래로 가야 하는 열은 엔진 자리가 아니라 사람이 상각률 · 목표 마진을 다시 본다
  고칠 때는 같은 묶음에서 워크북 생성기 줄명세 · 붓기 · 엔진 회귀를 함께 고치고 기존 회사 값 불변을 회귀로 보인다(계약 `연구/재무이력없음_20261025/05_Y3계약.md` 0절 2).
- **합류의 판정은 파일로 남긴다 — `_raw/매출구분판정.json`**(2026-10-16, S2-07). `python 스크립트/매출구분초안.py` 가 A3(부문 이름 ·
  판매량공시 · 사업지표 · 판가공시 · 가동률공시)와 B1(경제 갈래)을 모아 초안을 쓰고 Q 후보를 거른다(단위 빈칸 · 금액 기준 능력 · 세 해 미만은
  「Q 로 못 씀 — 까닭」). 본선이 구분마다 `판정` · `방법` · `매출구분`(모델 구분 번호)을 채우고 `상태` 를 「확정」으로 바꾼다.
  자체검사 ⑮ 가 그 `방법` 과 구조의 선언(경로 · 판매량산정)을 대 보고, 관측에 안 옮긴 공시갈래수 · 경제갈래수를 이 파일에서 읽는다.
  파일이 있는데 `상태` 가 「확정」 이 아니거나 `구분` 이 비면 ⑮ 가 경보한다(2026-12-03 · 검토 R-58). 초안인 채로는 방법 대조가 돌지 않는다
  (`--관측이관` 이 관측.매출스트림 으로 옮긴다 — 사람이 적은 값은 안 덮는다). `--대응 "매장수:1"` 이면 13번 원천 초안을 낸다(가정에는 본선이 붓는다)
- **원가 줄(`구조.원가줄[]` 1~7)은 성격별 비용 주석에서 실측한다 — `스크립트/성격별비용.py`.** (2026-09-09 조문화)
  원가를 「재료비 한 줄 100%」로 뭉개면 고정비가 사라져 **영업레버리지가 없어지고**, 비관에서 매출이 줄 때
  비용이 기계적으로 따라 줄어 하방이 방어된다. 성격별 분류 주석이 있는 회사에서 뭉치는 것은 경보가 아니라
  오류다(검사 ㉔ — 2026-10-17 S3-05: 첫 예측 열 영업비용(상각 뺀)에서 매출 · 물량에 비례하지 않는 몫이 0 이면 오류(성격별 실적이 없는 서식은 경보), E 의 `고정비몫`(성격 사전) 절반
  아래면 경보, 판매량 +10% 판의 영업이익 탄력성(DOL)과 실적 DOL 을 나란히 싣고, 물가연동 줄의 매출 대비 비율이 관측의 0.7~1.3배 밖이면 경보).
  `대체`(개발비 자산화 · 자본화 — 음수 줄)는 연구개발보다 먼저 분류한다(대체가 원가 줄 5 의 음수 실적이 되던 자리). 스크립트는 항목마다 매출 대비 비율과 갈 자리를 **제안만** 한다 — 원가 줄 1~4(5번 10 · 13 · 14 · 15,
  비율 80 · 84 · 88 · 92) · 5 연구개발(6번 12 · 112) · 6 판촉·물류(6번 14 · 116) · 7 수수료·기타 판관(6번 15 · 120),
  종업원급여는 `구조.인건비`(13번 531), 상각은 8번(13번 579), 재고 변동은 5번 153(13번 578).
  열 해 시계열은 A3 의 `_raw/동인원천.json` 「성격별비용」이 같은 대응으로 낸다.
  값은 사람이 정하고, 고정 성격(인건·상각·R&D)은 비율이 아니라 물가·인원·자산 동학으로 간다(동인은 E 가 판정 — 「동인 지도 규칙」).
  반기·분기 표는 「3개월 | 누적」 두 열이라 **누적**을 쓴다. 재고변동처럼 시점 항목이 섞이면 넣은 판과 뺀 판을
  모순 장부에 올린다(LG엔솔: 41.6% vs 54.5% — 주당가치 10만 원 차이).
- **여섯 방법은 매출 구분마다 자리가 있다 — `구조.매출구분[]`(v13).** 방법을 이름으로 부르고 자리를 안다.
  구분은 번호 1~6(1~5 + 6 기타)이고 구분마다 `경로` · `판매량산정`(직접 · 능력 · 저량) · `판매량꼴`(유량 · 저량) · `라인[]` · `단가경로` ·
  `상위`/`연동구분` 을 고른다.
    ① P×Q            → `경로 = 수준` + `판매량산정 = 직접`(판매량 A-6s0 · 판매단가 변동률 A-6s3) — 공시가 둘 다 주는 구분.
                        증가율 경로면 30 · 34 꼴(판매량 증가율 · 판매단가 변동률)
    ② 생산능력        → `판매량산정 = 능력` + `라인[]` : 라인 생산능력(A-668+2j) × 가동률 × 수율(A-273 · 277 꼴) = 판매량
    ③ 시장×점유율     → **대조 줄로만** 선다(`점유율대조 = 예` — 시장 규모 · 점유율 A-281 · 285 꼴, 4번 069 · 070 꼴). 값에 쓰지 않는다 —
                        시장 규모가 출처 · 분모 문제(`제약.산업상한`)를 안고 있어서다. 시장으로 판매량을 세우려면 그 수량을 `직접` 판매량에 적고 근거를 남긴다
    ④ 목표 역산       → v13 에서 걷었다 — 목표 매출에서 판매량을 거꾸로 푸는 길이 없다. 목표는 대조(점유율 · 역산)로 본다
    ⑤ 점유율+생산능력 → ②로 세우고 ③을 대조로 붙인다(`점유율대조 = 예`)
    ⑥ 매출성장률      → `경로 = 증가율`(기본)
    ⑦ 잔고 소진 · 저량 → `판매량산정 = 저량`(굴림: 유입 A-57s · 유출률 A-57(5+s) · 전환율 A-58s — 아래 ⑦ 절). 판매량이 서 있는 양이면 `판매량꼴 = 저량`
  하위 구분(`상위` — 공시 합계 한 줄을 예측에서 가른다) · 라인 몫 빌려 쓰기(`배분라인[]`) · 다른 구분에 묶인 단가(`단가경로 = 연동`)도 있다.
  **기준 기간 매출이 없는 구분**(출시 전 제품 · 신작 · DLC · 신사업 라인 · 파이프라인)은 `밑값 = 판매단가` 로 선다(2026-10-16, S2-03) —
  수준 경로의 매출은 기준 기간 매출 × 판매량 비 × 단가 지수 비라 기준 매출이 0 이면 판매량을 세워도 0 이다. 밑값 = 판매단가 이면
  기준 기간 매출 = 표 6s7 의 판매량(기준 물량 — 예: 첫 해 계획 물량) × 기준 판매단가(시점가정 56s — 금액 ÷ 판매량 단위)이고,
  매출 = 판매량 × 기준 판매단가 × 단가 지수 비다(기준 매출이 있는 구분은 옛 식 그대로). 아래 「크기를 모르면 실측 단가 × 회사가 말한 물량으로
  환산」의 결과를 담는 그릇이 이것이다 — 근거 칸에 밑값 · 배수 · 출처를 적는다. 판매량은 0 보다 큰데 매출이 0 인 구분은 자체검사 ⑮ 가 오류로 막는다.
  **하위 구분은 수준 경로만 받고**(상위 실적 × 기준 배분 → 하위마다 판매량), **판매단가 수렴 · 연동은 수준 경로 전용**이다 — 물량을 공시하지
  않는 경제 갈래를 하위로 가르려면 판매량 단위를 지수(기준 = 1)로 세우고 그렇다고 적는다. 증가율 경로의 단가 정상 수준은 정상화(S8)에서 본다
  키의 정본은 `스크립트/엔진/구조.py` 의 `구조틀`.
  **값을 지어내는 것이 아니라 구조를 세우는 것이다.** 능력·가동률·점유율이 [회사주장]·[외부평가]·
  [가설]이어도 근거 칸 태그에 그렇게 적고 세운다. 아스트라 대조에서 확인된 우리 결함 — 값을
  모르는 자리에서 「지어내지 않는다」가 「구조를 지운다」로 미끄러져 단일 스트림 + 원가율 한 칸이
  됐고, 그 순간 이 회사의 서사(ESS 전환·가동률 회복)를 만질 다이얼이 사라졌다.
- **⑦ 수주잔고 소진 — 수주업의 제자리 (2026-09-09 신설, 한화오션 3차).**
  조선·플랜트·방산처럼 진행률(투입법)로 수익을 인식하는 회사는 매출을 성장률로 세우지 않는다.
  **매출 = 기초 수주잔고 × 소진율**, `잔고(t) = 잔고(t−1) + 신규수주 − 매출` 로 굴린다.
  잔고·신규수주·기납품액은 사업보고서 「수주상황」 표가 반기마다 준다 —
  **`기말잔고 = 기초잔고 + 신규수주 − 기납품액` 항등식으로 신규수주를 역산하고,
  공시의 「수주총액 = 전기 이월 잔고 + 당기 신규」와 대조하면 원 단위로 닫힌다.**
  실측(한화오션): 네 시점 모두 차 0. 추정이 아니라 공시가 스스로 닫아 주는 자리다.
  **시나리오는 신규수주의 양으로 가른다** — 관측 분포(여러 해의 연환산 신규수주) 안에서 고른다.
  **엔진이 저량을 굴린다 — `판매량산정 = 저량`**(2026-10-17, S2-04 — 앞 판의 「엔진 밖에서 굴린다」를 걷었다).
  `기말 저량 = 기초 + (유입 − 유출) × 기간(년)` · `유출 = 기초 × 유출률` 을 4번 1s0(저량 기말) · 1s4(저량 유출)로 굴리고, 판매량을 거기서 낸다.
    · 잔고 소진(수주잔고 · 계약 잔액 · RPO) — `판매량꼴 = 유량`: **판매량 = 기초 잔고 × 소진율**(유출 그 자체가 매출 물량)
    · 기반이 매출을 내는 저량(가입자 · 좌석 · 점포 · 설치기반) — `판매량꼴 = 저량`: **판매량 = 기간 평균 저량 × 전환율**(부착률 따위 —
      A-58s, 비우면 1). 유출률은 이탈률 · 폐점률 · 폐기율이다
  입력은 유입(A-57s — 연간 기준: 신규수주 · 신규 가입 · 신규 출점 · 판매 대수) · 유출률(A-57(5+s) — 연율)과 기초다 — 공시 저량이면
  `저량공시 = 예` 로 13번 600+s(기말 저량) · 605+s(기간 유입)에 실적을 옮기고 평가기준일 열이 기초가 된다. 공시가 없으면 시점가정 59s(기준일 저량).
  **시나리오는 유입(신규수주의 양 · 신규 가입)으로 가른다** — 이제 그 축이 12번 열별 가정이라 거친 바퀴가 직접 민다(`--배선 "신규수주=57s"`).
  잔고 항등식은 모형 안에서 잰다 — 4번 1s4 의 실적 열이 (앞 열 저량 + 유입 − 저량) ÷ 기간(년)의 내재 유출이고, 잔고 소진형이 판매량을 공시하면
  그 둘이 0.5% 안에서 같아야 한다(자체검사 ⑮ — 다르면 잔고 · 신규 · 기납품 가운데 하나의 범위가 다르다). 실적의 내재 유출률 밖으로 첫 예측
  열의 율을 잡으면 경보다. 유출률 × 기간이 1 을 넘거나 저량이 음수가 되면 엔진이 멈춘다.
  **잔고 소진형의 매출은 소진액 그 자체다**(2026-10-17 S2R2-01) — 잔고(13번 600+s · 4번 1s0)는 명목 계약금액이라 소진액만큼 줄고, 엔진은 그 구분 매출 =
  기준 매출 × 소진액 ÷ 기준 판매량 × 환율 조정 계수 × 매출 조정 계수로 셈한다 — **판매단가 지수를 매출에 다시 곱하지 않는다**(곱하면 가격 효과가 잔고 금액에
  한 번, 지수에 한 번 들어가 예측 열의 잔고 항등식이 깨진다). 판매량공시 = 아니오 로 두고 표 6s7 의 판매량 = 기준 기간 그 구분 매출(소진액)이다(판매량공시 = 예
  인데 13번 기준 기간 판매량 586+s 가 비면 엔진이 멈춘다). 자체검사 ⑮ 가 예측 열의 「구분 매출 ÷ (소진액 × 환율 조정 × 매출 조정)」이 열마다 같은지 0.5% 로 본다
- **잔고 소진형에서도 P 와 Q 를 가른다 — 단가 0% 로 묶지 않는다.** 다만 **P 는 매출이 아니라 물량 지수의 디플레이터다** — 원가 · 인원이 읽는 그 구분의
  판매량 지수(4번 1s3 → 191 · 92) · 인원 가중 지수(193 · 194)는 소진액 ÷ 실현단가 지수다
  잔고는 **원화 계약금액**이라 값 안에 이미 가격이 들어 있다. 그렇다고 전부를 물량 한 줄에
  담으면 **인건비·재료비만 오르는 내적 모순**이 생긴다(가격은 고정인데 원가만 상승).
    · **P 는 실현단가의 믹스 변화다** — 저선가 수주분이 빠지고 고선가 수주분이 매출로
      인식되면서 실현단가가 현행 가격지수로 수렴한다. **수렴이 끝나면 0 이다**(지수가
      횡보하면 더 오를 근거가 없다). 외부 가격지수(클락슨 신조선가지수 등)가 그 자를 준다
    · **P 는 시나리오와 무관하게 둔다** — 지금 인식되는 물량의 가격은 **이미 체결된 계약**이
      정한다. 시나리오별로 가르면 같은 잔고에서 물량이 반대로 움직여 **방향 검사 ①이
      역전을 잡는다**(실측: 실제로 잡혔다). 시나리오는 신규수주의 **양**으로 가른다
    · Q 는 값에서 P 를 빼고 남긴다 — `Q = (1+값증가율)/(1+P) − 1`. 이렇게 갈라야
      **인원(`인원경로 = 물량연동`) · 유지 CAPEX(`유지규칙 = 판매량연동`)를 물량에 걸 수 있다**(단가가 올라도 사람과 설비는 안 는다)
  **가동률이 100% 부근이면 물량의 상방이 물리적으로 닫혀 있다** — 그 사실을 근거에 적는다. 자체검사 ⑨ 가 능력 경로 구분의
  가동률 × 수율(4번 068 꼴 ÷ 1s8)이 1 을 넘는 열을 **오류**로, 관측 최고 가동률(`관측.생산능력.관측최고가동률` · A3 `가동률공시`)을 넘는 열을
  경보로 낸다(S2-06). 낙관에서 물량을 더 담으려면 가동률이 아니라 라인 능력(증설)으로 담는다
- **부문 마진이 갈리면 전사 한 줄로 묶지 않는다.** 공시가 부문별 **매출총이익까지만** 주고
  영업손익은 한 부문에 합산하는 회사가 있다(합계가 정확히 맞으면 합산의 증거다).
  그때는 **판관비를 매출 비중으로 배부해 부문 영업이익률을 추정하고, 배부 기준을 바꿔
  결론이 뒤집히는지 함께 낸다.** 뒤집히지 않으면 그 결론은 배부 기준에 안 걸린다.
  실측(한화오션 2026 상반기): 상선 +19.9% vs EP·특수선 −0.9% — **전사 13.3% 한 줄로
  묶으면 이 갈림이 통째로 사라진다.** 믹스 변화가 만드는 마진 개선도 같이 사라진다
- **경제 갈래수를 공시 갈래수와 따로 적는다**(`관측.매출스트림.경제갈래수`). 사업의 P·Q 가 다른
  갈래가 몇인지다. 공시 갈래 < 경제 갈래이면 **예측 매출 구분은 경제 갈래로 세우고**(공시가 합계 한 줄이면 `상위` 로 묶인
  하위 구분 — 실적은 상위의 공시 한 줄, 기준 배분 A-53s), 그 배분은 공시가 준 부분 정보(지역표·능력 배분)와
  IR 믹스([회사주장])로 정해 근거를 적는다.
  배분 근거가 두 출처에서 갈리면 모순 장부 X-계열에 올린다. 근거가 전혀 없으면 뭉치되 「경제 갈래
  N을 못 담았다」를 판정 문장에 적는다. 자체검사 ⑮ 가 `관측.매출스트림` 의 공시갈래수 · 경제갈래수(없으면 합류 판정 파일)를 모델 갈래 수와
  견준다 — **모델 갈래는 합계 경로를 빼고 하위 구분을 따로 센다**(이미 쪼갠 것을 덜 쪼갰다고 하지 않게. S2-07)
- **유형별 매출 구분 — 무엇이 Q 이고 무엇이 P 인가**(2026-10-16, S2-08 — 범용성 결정 「처음부터 회사 유형 → 그 유형의 동인」을 매출 쪽에도).
  경제 갈래를 세울 때 유형에서 출발한다. 아래 낱말은 모두 「예:」다 — 종목 이름이 아니라 유형의 꼴이다. 공시 원천의 이름은 A3 산출 칸이다.

    | 유형 | 경제 갈래의 예 | Q | P | 공시 원천 | 기본 방법 | 엔진 선언 |
    |---|---|---|---|---|---|---|
    | 설비 제조 | 예: 제품군별 웨이퍼 · 패널 | 라인 능력 × 가동률 × 수율 | 판매단가 지수(수렴 · 연동) | 생산능력 · 가동률공시 · 판가공시 | ② 생산능력 + ③ 대조 | 수준 · 능력 · 라인[] |
    | 조립 제조 | 예: 차종 · 모듈 | 판매 · 인도 수량 | 대당 단가 | 판매량공시 · 판가공시 | ① P×Q(물량 공시) 아니면 ⑥ | 수준 · 직접 · 판매량공시 |
    | 소프트웨어 · 구독 | 예: 좌석형 앱 · 소비형 크레딧 | 좌석 · 가입자(저량) | 좌석당 단가 | 사업지표(가입자 · ARPU) · RPO | 가입자 공시면 저량 굴림(신규 · 이탈률), 없으면 ⑥ | 수준 · 저량 · 판매량꼴 = 저량 / 증가율(+ 원가가중 · 인원가중) |
    | 플랫폼 · 중개 | 예: 커머스 · 광고 · 결제 | 거래액(금액 Q) | 테이크레이트(비율) | 사업지표(거래액 · 주문) | 거래액 3해 이상이면 ①, 아니면 ⑥ | 수준 · 직접(판매량 = 거래액) |
    | 유통 · 소매 | 예: 업태별 점포 | 점포 수(기말 · 기간 평균) | 점당 매출 지수(동일점 성장) | 사업지표(매장수 · 면적) | ① 꼴(출점 · 폐점률로 굴리면 저량) | 수준 · 직접 · **판매량꼴 = 저량** · 판매량공시 = 예(13번 550+s · 555+s) |
    | 서비스(인력) | 예: 컨설팅 · 아웃소싱 | 인원 × 가동률 | 시간당 단가 | 직원수 | ② 꼴(라인 = 인원 집단) | 수준 · 능력 |
    | 게임 · 콘텐츠 | 예: 신작 본편 · DLC · 라이브 IP | 판매 장수 · 설치기반 × 부착률 | 장당 단가 | (공시 드묾) · 회사 발화 | 신작은 밑값 = 판매단가, DLC 는 저량 굴림(전환율 = 부착률), 라이브는 ⑥ | 수준 · 직접 · 밑값 / 저량 / 증가율 |
    | 수주 | 예: 선종 · 프로젝트 | 기초 잔고 × 소진율 | 실현단가 수렴 | 사업지표(수주잔고) · 수주상황 표 | ⑦ 잔고 소진 | 수준 · 저량 · 판매량꼴 = 유량 · 저량공시(13번 600+s · 605+s) |
    | 바이오 · 제약 | 예: 출시 제품 · 파이프라인 | 환자 수 × 처방 | 연간 약가 | 임상 · 기술이전 공시 | 출시 전은 밑값 = 판매단가, ③ 대조 | 수준 · 직접 · 밑값 · 한시적(마일스톤) |

  **사업지표를 Q 로 옮기는 손은 `매출구분초안.py` 다** — 단위 빈칸 · 금액 기준 능력(원가로 매긴 생산능력) · 세 해 미만 이력은 Q 로 못 쓴다.
  저량 지표(매장 · 가입자 · 좌석)는 기말이 13번 555+s, 기간 평균이 550+s(앞 기말과의 평균)다 — s 는 매출 구분 번호라 구분 1 이면 556 · 551 ·
  기준 기간 587 이다. 금액 Q(거래액)면 P 는 비율(테이크레이트) 지수다.
  **판매량이 저량이면 `판매량꼴 = 저량` 을 적는다**(2026-10-17, S2R1-01). 엔진은 판매량을 기간에 흐르는 양으로 보고 실적 열을 ÷ 기간(년),
  기준 기간 값(586+s)을 × 연환산 배수로 연간 기준으로 바꾼다 — 서 있는 양(점포 1,250개)에 그것을 걸면 반기 기준일(키트 표준 6월 30일)에서
  기준 판매량이 2,500 이 되고 첫 예측 열 매출이 반으로 꺾인다(실측: 구분 매출 1H 5,720 → 2H 2,845). 저량꼴이면 둘 다 걸지 않는다.
  자체검사 ⑮ 가 누계 열 판매량 ÷ 직전 회계연도가 0.8~1.2배인데 유량으로 둔 구분(거꾸로 저량인데 기간 길이만큼인 구분)을 경보한다 — **반기 이하 누계 열에서만**
  (9개월 누계의 유량은 0.75 × (1 + 성장률)이라 성장이 6.7% 를 넘으면 0.8배를 넘어 저량과 가를 수 없다 — S2R2-04). 합류 초안(`매출구분초안.py`)은 저량 꼴의
  기준 기간 판매량(586+s)을 기간 평균(550+s 의 직전 회계연도)으로 낸다(기말 값이면 첫 예측 열부터 그 구분 매출이 기말 ÷ 평균만큼 꺾인다 — S2R2-03)
- **물량 가중 — 원가가중 · 인원가중(표 6s7)**(2026-10-16, S2-01 · S2-02). 4번 191(전사 판매량 지수) = Σ 원가가중 × 구분 판매량 지수,
  193 · 194(인원 가중 판매량 지수) = Σ 인원가중 × 구분 판매량 지수다. **가중은 기준 기간 물량 원가(인원)의 구분별 몫이고 합이 1 이다** —
  출처는 부문별 원가 · 인원 공시(없으면 기준 기간 매출 비중을 쓰고 그렇다고 근거 칸에 적는다). 191 · 193 을 읽는 선언(물량단위원가 · 판매량연동 ·
  인원 물량연동)이 있으면 **합계 경로를 뺀 모든 구분**(수준 · 하위 · 증가율)이 가중을 적어야 한다 — 칸이 비거나 합이 1 이 아니면 엔진이
  오류로 막는다(비면 그 구분의 물량이 0 으로 읽혀 원가 · 인원 · 유지 CAPEX 가 소리 없이 빠졌다 — 실측 주당 8.4배). 증가율 경로 구분은
  표 6s7 에 원가가중 · 인원가중 두 칸만 적고, 판매량 지수는 직전 회계연도 = 1 의 누적곱이다. 물량 원가가 없는 구분은 0 을 적는다.
  **인원 지수(193 · 194)는 기준일 = 1 이다** — 증가율 구분의 지수(회계연도 평균의 비)는 회계연도 가운데끼리 기하 보간해 기준일 수준으로 다시 맞춘다
  (기간 평균 = A × (A다음 ÷ A)^(0.5 − 기간 ÷ 2) ÷ L0 · 기말 = √(A × A다음) ÷ L0 · L0 = A(첫 예측 열)^(누계 기간 + 0.5) — S2R1-03. 반기 기준일 · 연 20% 성장이면
  종전 꼴은 첫 열 인원 수준을 약 9.6% 높게 잡았다). 저량 굴림 구분의 밑은 굴림의 기준일 기저(기준일 저량 × 첫 예측 열 소진율 · 전환율 — 판매량공시와 무관),
  밑이 비거나 0 이면 엔진이 멈춘다(종전에는 인원이 0 명으로 소리 없이 떨어졌다 — S2R2-02)
  **기준 기간 매출이 없는 새 구분(`밑값 = 판매단가` — 신제품 · 신작 · 신사업 · 파이프라인)의 가중은 합 1 에 들지 않는 더하는 몫이다**
  (2026-10-17, S2R1-02). 고정 가중 지수는 기준 몫이 0 인 구분을 담지 못한다 — 0 이면 새 매출이 원가 없이 영업이익이 되고(실측 주당 36.10 → 39.16),
  합 1 안에 넣으면 출시 전 열(판매량 0)에서 기존 원가가 그만큼 깎인다(실측 191 1.049 → 0.944 · 주당 46.53). 그래서 **합 1 은 기존 구분(밑값 =
  실적)의 가중이고**, 새 구분은 `기준 물량(표 판매량) × 기준 단위원가 ÷ 기존 구분의 기준 기간 물량 원가` 를 적는다(인원가중도 같은 꼴 —
  근거 칸에 단위원가 · 출처). 그러면 191 = 기존 지수 + 새 구분 몫 × (판매량 ÷ 기준 물량)이라 출시 전에는 기존 원가가 그대로이고 출시하면 그 원가가
  더해진다. 비우면 엔진 오류, 0 이면 ㉖ 경보(라이선스 · 로열티처럼 정말 없으면 근거를 적는다). 기존 구분이 하나도 없으면(전부 새 구분) 새 구분의 합이 1 이다.
  인원 지수(193 · 194)의 새 구분 밑은 기준일 판매량(출시 전 0)이 아니라 기준 물량이다 — 0 으로 나눠 인원 지수 전체가 0 이 되던 자리(실측: 인원 8,900명 → 0)
  193 · 194 는 능력 경로에서도 **산출**(능력 × 가동률 × 수율)을 센다(옛 이름 「전사 생산능력 지수」) — 가동률을 낮추면 인원이 준다. 인원이
  능력(라인 수)을 따르는 회사면 그 사실과 인원 탄력성의 근거를 적는다(자체검사 ㉖ 이 알린다. S2-11)
- **매출 구분 상한은 여섯이다**(구분 1~5 + 6 기타 — `구조.매출구분[].번호`). 구분은 P×Q 전용 칸이 아니다 —
  `경로 = 증가율` 이면 판매량 증가율 × 판매단가 변동률로 굴러서 **판매단가를 비우면 판매량 칸이 그냥
  성장률**이 된다. 부문 매출만 있는 회사도 매출 구분을 성장률 칸으로 쓴다.
  **일곱 갈래 이상으로 쪼갤 수 있는 회사에서는 이 상한이 묶는 쪽이 된다** — 그때는
  「사람이 묶기로 한 것」이 아니라 **「도구가 못 담은 것」**이므로 그렇게 적는다.
  자체검사 ⑮가 `관측.매출스트림.공시갈래수` 를 상한과 견줘 둘을 갈라 말한다
- **부문 매출을 13번 86 ~ 91 에 옮기는 일은 구분 ↔ 부문 멤버를 사람이 적은 뒤 도구가 한다(2026-10-25 Y3-2 C).** 매출 구분을 부문으로 세웠으면
  `구조.매출구분[s]._부문멤버` 에 `부문매출.json` 의 멤버 QName(「ns:이름Member」 — 로컬 이름도 받는다)을 적는다. 둘 이상을 한 구분으로 묶으면 목록으로 적는다(그 합).
  그다음 `python 스크립트/공시채움.py 가정.json --적기` 의 ⑥ 이 그 구분의 빈 칸(연간 실적 · 누계 열)을 **열의 시작 · 끝 날짜로 맞춰** 채운다(공시 값 합 ÷ 환산배율 ·
  `[공시]` · 근거 4칸 — 공시 · 접수번호 · 개념 · 멤버(표시 이름) · 기간 끝 · 감사 구분 · 부문 합 검산 판정). **값이 있는 칸은 건드리지 않는다**(0 이 적힌 칸도 두고 까닭을 적는다).
  멤버를 적지 않은 구분 · 하위 구분(상위 > 0 — 실적 줄을 비우는 자리) · 그 기간이 부문매출.json 에 없는 열 · 통화가 다른 파일은 옮기지 않고 `_raw/공시채움.json` 못채움에 까닭을 남긴다.
  **어느 멤버가 어느 구분인지는 도구가 고르지 않는다** — 부문을 묶거나 가르는 일은 매출 분해 규칙의 판정이고, 도구는 사람이 적은 짝을 공시 값으로 채울 뿐이다.
  키는 밑줄 키라 엔진 구조 검증 · 구조 지문 밖이다(적어도 워크북을 다시 짓지 않는다 — 실측: 예시 가정의 엔진 결과 · 자체검사 요약이 키 전후로 같다).
  미룬 것(다음 묶음) — `_부문멤버` 의 정식 키 승격 · 13번 93(공시 부문 합계) 채우기 · 합류(`매출구분초안.py`)의 멤버 후보
- **공시가 나눠 주는 만큼 쪼갠다. 스캐폴드 칸 수가 쪼갤 수 있는 한계가 아니다.**
  형태 판정 절의 ②(부문이 매출 구분 상한보다 많은가)가 여기서 다시 쓰인다 —
  거기서는 **모델의 형태**를 정하려고 묻고, 여기서는 **매출을 얼마나 잘게 세울지**를 정하려고 묻는다.
  상한(여섯)까지는 **구분을 늘린다.** 묶을 때는 어느 부문을 묶었는지와 묶인 것들의 손익 성격이
  어떻게 다른지를 적는다 — 적자 부문과 흑자 부문을 한 줄로 묶으면 그 줄의 마진이 뜻을 잃는다.
  **공시가 몇 갈래까지 나눠 주는지를 숫자로 적어 넘긴다**(`관측.매출스트림.공시갈래수`).
  적어야 자체검사 ⑮가 「덜 쪼갰다」를 잴 수 있고, 안 적으면 그 검사가 헛돈다.
  NVDA 회차에서 매출의 91.6%가 한 칸에 들어갔는데 아무도 울지 않은 자리다
- **매출을 균등하게 쪼개지 않는다. 무게가 몰린 데를 쪼갠다.**
  공시가 준 갈래를 그대로 받아 **각각에 다이얼을 하나씩** 다는 것이 기본값이 되기 쉬운데,
  그러면 **디테일이 값을 안 움직이는 데 붙는다.**
  실측(씨젠): 시약이 매출의 77~81% 인데 장비(16%)·용역(5%)과 같은 대접을 받고 있었다.
  용역 다이얼을 아무리 정교하게 돌려도 5% 다.
    ① **1위 스트림이 나머지 전부의 합보다 크면 그 안을 본다** — 고정 %를 안 쓴다.
       실측: 씨젠 시약 77~81% > 나머지 19~23% → 걸림 / SGC 건설 48% < 나머지 52% → 안 걸림.
       **고정 문턱은 이미 한 번 실패했다**(구조 블록의 「한 해에 3배」가 두 해 걸친 붕괴를
       못 잡았다). 잘 도는 문턱은 전부 회사 자신의 데이터에서 계산된다
    ② **나머지는 CAGR 하나로 올린다.** 거기 근거를 더 대는 것은 낭비다.
       쓸 CAGR 은 **회사가 자기 문서(사업보고서)에 인용한 시장 성장률**이 있으면 그것을
       먼저 쓴다 — 화자가 회사에 가장 가깝다(씨젠: 체외진단 5.62%, Grand View Research)
- **쪼개는 축은 「성장 동인이 다른가」로 고른다. 갈래 수가 목적이 아니다.**
  실측(씨젠): 지역 4갈래(국내·유럽·아메리카·기타)가 공시에 있었지만 **안 썼다** —
  같은 시약을 어디에 파느냐일 뿐이라 방향이 갈리지 않는다. 대신 **호흡기/비호흡기**로 갈랐다.
  그쪽은 한쪽이 빠지고(−4.7%) 한쪽이 크는(+22.9%) **방향이 반대인 축**이었다.
- **쪼개야 하는지는 무게가 아니라 「방향 어긋남」이 정한다 — 그 신호가 있다.**
  **회사나 애널리스트가 말한 「부분 성장률」이 우리가 세운 「뭉친 성장률」과 크게 어긋나면,
  그 안에 반대 방향이 숨어 있다.**
  실측(씨젠): 회사가 「비호흡기 +22.9%」라 했는데 우리 시약 전체는 +9.1% 였다.
  **그 13.8%p 어긋남이 곧 「안이 갈려 있다」는 증거**였고, 열어 보니 호흡기가 −4.7% 였다.
  뭉쳤을 때는 그 구조가 한 칸에 가려져 있었다. 자체검사 ㉓ 이 이 어긋남을 숫자로 잰다 — 조사 관측치 `값` 에서 성장률을 읽고
  1위 갈래의 같은 기간 실적 성장률과 견줘 5%p 넘게 어긋나면 경보, 숫자를 못 읽은 관측치는 나열만 한다(S2-09)
- **쪼갤 재료가 없으면 뭉치되, 「못 쪼갰다」고 적고 밴드로 감도를 낸다.**
  비중을 지어내면 **쪼갠 것이 오히려 더 틀린 값을 만든다.**
  실측(씨젠): 개별 제품군(HPV·STI·GI)의 금액이 회사·증권사·언론 어디에도 없어 성장률로
  가중치를 역산해 봤으나 미지수 3개에 식 1~2개라 식별되지 않았다 — **역산했으면 지어낸
  비중**이었다. 대신 「비호흡기 비중 30~60% 이면 호흡기는 −11.6 ~ +3.2%」처럼 **밴드로**
  감도를 냈다. 지어내는 것보다 「이만큼 모른다」를 보여주는 쪽이 낫다
- **성장이 새 라인에서 오면 쪼개기가 아니라 라인과 프로젝트다.**
  「매출 구분 쪼개기」와 「라인 · 프로젝트」는 같은 문제의 두 도구다.
    성장이 **기존 라인 안**에서 갈린다  → 매출 구분을 쪼갠다 (씨젠 호흡기/비호흡기)
    성장이 **새 라인**에서 온다        → 라인(`라인[]` · A-668+2j)과 프로젝트(`구조.투자.프로젝트[]` · A-86p)를 세운다
                                         (SGC 데이터센터 — v12 판에서는 증설 블록이었다)
  무게가 고르게 퍼진 회사는 부문별로 나란히 세우고 **새 성장이 붙는 데만 따로** 본다.
  실측(SGC): 건설이 48% 로 1위지만 값을 움직인 것은 발전 쪽 데이터센터였다 —
  건설은 크지만 그냥 크던 대로 크는 라인이라 파고들 이유가 없었다
- **예측에서 잰 「성장 기여도」로 판정하지 않는다 — 순환논리다.**
  내가 넣은 성장률을 되읽는 것뿐이다. 기여도를 쓰려면 **실적 시계열**로 재야 한다
  (씨젠: 2025 전체 성장 +14.5%p 중 시약 +9.2%p = 63%)
- **국내 공시가 막히면 그 회사가 다른 시장에 낸 서류를 확인한다.**
  해외 상장 서류·채권 발행 서류가 그것이고, 두 서류를 섞기 전에 합계가 맞는지 확인한다
- 공시에 없으면 실적발표 컨퍼런스콜 전문을 확인한다.
  말로 준 변동률은 표현 그대로 옮기고 숫자 변환은 하지 않는다
  **그 표현이 이 회사에서 실제로 몇 %였는지는 `표현실현.py` 가 잰다**(2026-10-21) — 분기 · 반기보고서 「가격변동추이」가 말로 준 물량 · 단가 변동을
  같은 분기 품목별 수익 주석의 매출과 짝지어(1 + 매출 = (1 + 물량)(1 + 단가)(1 + 환율)) 실현이 품었는지 · 어디로 벗어났는지를 적는다.
  숫자 변환은 `밴드사전.json` 이 하고 대장이 그 밴드의 근거다(「기저율 · 이례 신호 규칙」 절)
- 시장 규모는 출처별로 나란히 제시한다. 평균 내거나 하나로 합치지 않는다
- 증권사 리포트에서 모델의 축(무엇으로 쪼개는지, 어떤 단위를 쓰는지)은
  가져오되, 그 축에 채워진 추정치와 목표주가는 가져오지 않는다
- 한국IR협의회 기업리서치센터의 리서치 보고서(인소싱 · 아웃소싱 · 밸류업)도 같은 규칙이다(2026-10-25 결정).
  축 · 사업 구조 · 원 출처가 달린 산업 자료 · 리스크 요인은 가져오고, 보고서의 추정치 · 목표가 · 적정가치는 가져오지 않는다.
  기준일 앞에 나온 보고서만 근거로 쓰고, 뒤에 나온 것은 목록에 `기준일뒤: true` 로만 둔다.
  커버리지는 시가총액으로 거르지 않는다 — 목록 확인은 한 번의 요청이라 회사마다 언제나 본다(대형주는 대개 「봤고 없었다」)
- 회사가 공시하지 않는 항목은 리포트의 과거 실적 칸도 추정치로 취급한다
- 리포트를 대량으로 내려받지 않는다. 필요한 것만 열어 확인한다
- **커버리지가 없는 회사에서는 「리포트에서 축을 가져온다」가 원리적으로 안 돈다.**
  소형주는 증권사 리포트가 한 건도 없을 수 있다(실측: 시가총액 420억 종목에서 0건).
  리포트 둘을 견줘 「고친 칸이 축」을 찾는 기법도 비교 대상이 없으면 쓸 수 없다. 두 가지로 간다.
    ① **표적을 바꾼다** — 한국IR협의회가 중소형주용으로 내는 **기술분석보고서**(NICE디앤비 등)를
       먼저 찾는다. 목표주가·추정치가 애초에 없는 장르라 축을 안 주는 대신
       **생산능력·가동률·원재료 조달구조·조달자금 사용처**를 서술로 풀어 준다.
       실측에서 이 한 문서가 그 회차 산출의 7할을 냈다.
       2022년 5월 이후에는 협의회가 직접 쓰는 인소싱 보고서와 위탁 기관(나이스평가정보 · NICE디앤비)의 아웃소싱 보고서로 나뉘어 있다.
       `python 스크립트/kirs_리포트.py 목록 --종목 <6자리> --기준일 <평가기준일> --게시판 모두` 로 셋(인소싱 · 아웃소싱 · 밸류업)을 한 번에 본다.
       인소싱 보고서는 추정 손익표와 밸류에이션 표를 싣는다 — 그 표는 가져오지 않는다(아웃소싱 · 기술분석과 다른 점).
       AI 기업분석 게시판(`ai_report.html`)은 사람이 쓴 분석이 아니라 근거 출처로 쓰지 않는다. 2022년 5월 이전 기술분석 게시판은 종목코드 검색이 없어 도구 밖이다
    ② **비교 대상을 바꾼다** — 「리포트 둘 비교」 자리에 **회사 IR 자료의 연도별 자기 서술 비교**를 둔다.
       같은 회사가 해마다 무엇을 고쳐 말했는지가 축이 된다
       `문장비교.py` 가 연도별 사업보고서 「사업의 내용」의 새 · 빠짐 · 바뀐 문장과 숫자 바뀜을 인용 · 접수번호와 함께 뽑는다(2026-10-21) —
       구조 변화 낱말이 든 문장은 축 후보 · 구조 블록 끊기 후보 신호다
  **없는 것을 없다고 적는다.** 커버리지 0건이면 0건이라고 적고 대체 경로를 무엇으로 갔는지 남긴다

**웹조사 재료의 반영과 시장 대조**

- **금액이 없다고 0 으로 두지 않는다. 0 도 추정이다.**
  「규모를 몰라서 안 담았다」는 **0 으로 담은 것**이고, 0 은 관측 밖이라는 점에서 다른 어떤
  추정과도 다르지 않다. **0 을 고를 때도 근거가 필요하다** — 그것을 「보수적」이라 부르며
  넘어가면 안 된다. 그렇게 넘어간 자리가 값을 가장 크게 가른다.
  실측(한화오션): 웹조사가 성장 재료 11건을 물어왔는데 금액이 있는 것은 하나뿐이라
  나머지를 안 담았다. 담아 보니 **낙관 주당가치가 52,084 → 75,847원**, 시장 괴리가
  **2.7배 → 1.2배** 로 좁혀졌다. 「시장이 미쳤다」가 「시장은 낙관 언저리를 본다」로 바뀌었다.
- **크기를 모르면 「실측 단가 × 회사가 말한 물량」으로 환산한다. 환산 방법을 적는다.**
  지어내는 것과 환산하는 것은 다르다. 환산에는 **밑값과 배수가 있고 둘 다 출처가 있다.**
  실측(한화오션) — 넷을 이렇게 환산했다.
    특수선 파이프라인  현 잔고 **건당 평균 3.3억달러**(공시 잔고 ÷ 건수) × 연 2건 성사
    LNG 20척          회사가 지분 취득하며 밝힌 물량 × **2025 실측 척당 2.51억달러**, 4년 분할
    VLEC·LPG          회사가 인용한 미국 에탄 수출 10.8 → 18.3 MTPA → 해당 선종 배증
    필리조선소         인력 2,222명 = **본체의 8.6%** 비례
  **밑값은 그 회사의 실측에서 가져온다** — 업계 통상치를 끌어오지 않는다.
  환산이 약한 것은 약하다고 적는다(위 넷 중 필리조선소가 가장 약하다 — 미 해군 MRO 는
  신조와 단가 구조가 다르다).
- **환산해서 담을 자리는 대개 「낙관」이다.** 확정되지 않은 재료를 기준에 넣으면 기준이
  낙관이 된다. 다만 **낙관에 넣는 것과 안 넣는 것은 다르다** — 안 넣으면 그 재료가
  값에서 통째로 사라진다.
  수주 이전 단계(입찰·RFP·개념설계)는 **확정 잔고에 넣지 않는다.** 신규 수주 축의 낙관 쪽을
  올리는 데 쓴다.
- **값이 시장과 크게 어긋나면 「내가 안 담은 것」을 먼저 의심한다.**
  DCF 가 종가와 1.5배 넘게 벌어지면 둘 중 하나다 — ㉮ 주식이 그만큼 비싸다(싸다)
  ㉯ **내가 무엇을 안 담았다.** **㉯ 를 먼저 본다.**
  실측(한화오션): 매출을 **과거 3년 실측만으로** 세웠더니 DCF EV 14.11조 vs 시장 EV 37.80조
  로 **2.7배** 벌어졌다. 웹조사가 성장 재료 11건(미 해군 MRO · 필리조선소 · 잠수함 수출 ·
  LNG 교체 수요)을 물어왔는데 **하나도 안 담았다.** 「시장이 비싸다」가 아니라 **내가 덜 담은
  것**이었고, 둘은 담아 보기 전에는 구분되지 않는다.
  **역산으로 가른다** — 시장 값이 나오려면 무엇이 참이어야 하는지 되짚는다.
  실측: 시장 EV 를 정당화하려면 영구 매출이 33.5조(신규 수주 연 33.5조)여야 하는데
  실측 밴드는 11.0~15.4조였다. **그 2~3배를 무엇이 채우는지가 곧 물음이다.**
  자체검사 ⑰ 이 미배선 재료와 시장 괴리를 **한 자리에서** 낸다 — 따로 보면 미배선 한 줄이
  시가총액의 몇 배를 가르는지 안 보인다.
- **웹조사가 물어온 재료는 「담거나, 왜 안 담는지 적거나」 둘 중 하나다. 지나치는 것은 없다.**
  실측(한화오션): ⑰ 이 「제품 로드맵 6건이 안 세워졌습니다」로 울었는데 **한 줄이라 지나쳤다.**
  검사가 울었는데도 놓친 것이므로 **문면의 문제였다** — 그래서 시장 괴리를 같은 자리에 붙였다.
- **예측 기간 안에 살아 있는 법령은 값이 된다. 세율 경로에 접혔다고 넘어가지 않는다.**
  실측(2026-09-30 SK하이닉스 대조): D 갈래가 반도체 투자세액공제(조특법 제24조, 2029년 말
  투자분까지)를 물어왔는데, 가정은 세율을 2028년에 법정세율 27.5% 로 올리면서 공제를 남기지
  않았다. 법이 살아 있는 두 해에 세금을 다 걷은 것이다. 회사의 FY2025 실측 공제율(세율 조정표의
  「세액공제 발생액」 ÷ 유형·무형 취득 = 18.4%)로 두 해를 담자 기준 주당가치가 0.6% 올랐다.
  **공제의 기저는 그해 투자 전부다** — 프로젝트 CAPEX 도 들어간다(`구조.투자.프로젝트[].공제대상`, 기본 예 ·
  `구조.법인세.공제구분 = 가름` 이면 공제대상이 아닌 자산군 — 건물 — 의 몫은 뺀다).
  (v12 판 기록: 옛 엔진과 워크북은 전략 투자를 빼고 곱했고 같은 날 고쳤다)
  **⑰ 은 이제 처분이 없는 자리를 오류로 멈춘다** — 살아 있는 법령이 값에도 `미반영사유` 에도
  안 닿았을 때, 조사가 「상」으로 매긴 축이 비었고 `안담은사유` 도 없을 때(축의 `priority` 가 순위 정수면 1 부터
  `자체검사문턱.json` 축상순위까지가 「상」 이다. 판단값, 기본 3. 축배선으로 가정 줄에 이은 축은 담은 것으로 센다 · 2026-12-03). 경보는 지나칠 수
  있어서다(위 한화오션 — 한 줄이라 지나쳤다). 법령은 `_raw/외부제약.json` 과 가정 `제약.법령` 을
  **둘 다** 본다 — 가정에 옮겨 적지 않은 법령이 바로 새는 자리다.

### 이 종목의 매출 규칙

(비어 있는 것이 정상이다. 2-1단계 매출 스트림 조사와 합류의 판정(`_raw/매출구분판정.json`)이 끝나면
여기에 채운다 — 항등식, 분해 수준, 추정 방법, 축이 들어간다.)

**아래 두 절(하이닉스·테슬라)은 그 종목을 다룰 때의 예시다.** 다른 종목에서는
숫자도 구조도 가져다 쓰지 않는다.

### 하이닉스 매출 규칙

**예시 절 — 일반 규칙은 위 「매출 분해 규칙」이다.** 예시 케이스(설비 집약 제조 · 메모리 반도체)의 규칙 블록이라
다른 종목에 그대로 옮기지 않는다.

- 매출은 **기준연도 매출 × 물량지수 × 단가지수**로 세운다.
  기준연도 매출은 미국 상장 서류의 제품별 매출을 쓴다. DRAM 74,904 / NAND 20,690 (2025, 십억원).
  단가는 원화 기준 변동률로 받아 환율을 단가지수에 접는다. 환율을 따로 축으로 세우면 그 사실을 적는다
- **절대 비트나 절대 $/Gb를 만들어 내지 않는다.** 공시되지 않는다
- **말로 준 변동률은 밴드로 바꾼다.** 하나로 좁히지 않는다.
  밴드 하단·중앙·상단이 Bear·Base·Bull이 된다
- 변동률의 출처를 밝힌다. **공시(분기·반기보고서)와 컨퍼런스콜이 어긋나면 공시를 쓴다**
- **공시 표현이 밴드로 안 바뀌면 좁히지 말고 넓게 둔다.**
  「소폭」은 같은 회사가 2%와 8%에 모두 쓴 이력이 있으므로 1~9%로 둔다.
  컨퍼런스콜로 좁히기로 했다면 **어디까지가 공시이고 어디부터가 구두 발언인지 적는다**
- **물량지수에 HBM trade ratio 상한을 씌운다.**
  웨이퍼 증설이 그대로 비트 증가가 되지 않는다. 배율은 2.25~3.0으로 시나리오
- **HBM은 공시 구분(DRAM)의 하위 구분으로만 세운다**(2026-10-14 결정 — 옛 규칙 「매출 행으로 세우지 않는다」를 바꿨다).
  실적은 상위(DRAM) 공시 합계 한 줄, 예측은 하위 구분(HBM · 범용)마다 웨이퍼 배분(`배분라인`)과 웨이퍼당 매출 지수로 —
  절대 비트 · 절대 $/Gb 는 만들지 않는다. 근거가 빈 칸(기준 배분 s · 팹 배분율 a · 연동 배율 ρ)마다 밴드와 민감도를 단다.
  **중립 분할(배분 일률 · 단가 · 정상 수준 비례)의 값이 가르기 전과 같은지 먼저 본다**(`스크립트/구분가르기.py`)
- **단가지수가 영원히 오르지 않게 한다.** 예측기간 안에 꺾이는 경로를 그리고 그 시점의 근거를 적는다
- **HBM 비중 상승이 평균 단가를 올린다고 두지 않는다.** 프리미엄이 역전된 관측이 있다.
  HBM 단가는 연동(`단가경로 = 연동` — 계약 직전 열의 범용 × ρ)으로 세우고 정상 상태 ρ\* 는 팹 수익률이 배분과 무관해지는 값으로 잰다
- 현물·계약 가격 지표를 그대로 단가지수에 쓰지 않는다. **장기계약이 상단을 묶는다**
- 매출을 원화로 세우면 할인율도 원화로 맞춘다
- **세운 매출을 시장 규모로 나눠 내재 점유율을 계산해 보고한다.**
  공시된 점유율(DRAM 29~35%, NAND 18~21%) 범위를 크게 벗어나면 가정을 다시 본다
- **시장 규모는 금액 기준인지 수량 기준인지 확인하고 쓴다.**
  비트 기준 시장 통계는 공개되지 않으므로 금액으로만 검산한다
- 시나리오 축이 서로 물린 곳을 표시한다. **잠식이 없다고 두면 trade ratio는 의미가 없다**

### 테슬라 매출 규칙

**예시 절 — 일반 규칙은 위 「매출 분해 규칙」이다.** 예시 케이스(조립 제조 + 에너지 · 서비스 · 규제 크레딧)의 규칙 블록이다.

- 매출은 **스트림별로 세운다.** 자동차 판매·규제 크레딧·리스·서비스·에너지 다섯이고,
  하나의 성장률로 묶지 않는다
- **자동차와 에너지는 물량과 단가를 따로 세운다.**
  단가는 매출 ÷ 물량으로 역산하되 **근사치임을 적는다**
  (자동차 매출에는 리스분이 빠져 있고, 에너지 매출에는 태양광이 섞여 있다)
- **물량과 단가는 공시 본문에서 가져온다.** 연차·분기보고서 경영진 논의 첫 문단에
  생산·인도 대수와 저장장치 배치량이 문장으로 들어 있다. 표로 찾지 않는다
- **성장률은 해가 갈수록 낮춘다.** 낮추는 근거는 절대 매출 금액이다.
  얹은 성장률의 결과가 예측기간 마지막 해에 얼마가 되는지를 매년 확인한다
- **서비스는 누적 차량 대수에 묶는다.** 자동차를 줄이면서 서비스를 크게 늘리지 않는다
- **규제 크레딧은 따로 떼고 예측기간 안에 소멸시킨다.** 소멸 시점의 근거를 적는다.
  이 매출은 통째로 이익이라 마진 경로를 바꾼다
- **매출이 없는 사업은 매출 행으로 세우지 않는다.**
  시장 규모·점유율·목표 마진·투하자본회전율 중 공시로 확인되는 값이 하나도
  없으면 세우지 않고 역산으로 넘긴다
- **물량 가정이 과거 최대 생산 실적을 넘으면 증설 전제임을 표시하고
  설비투자 가정에 반영한다**
- 단가를 낮추는 가정에는 물량 증가가 따라와야 한다. **한쪽만 움직이지 않는다**
- **외국 회사의 계정은 공시 원문 이름으로 적는다.** 우리말로 옮기면 원문에서 그 줄을 못 찾는다.
  계산해서 만든 줄에는 계산값임을 표시한다
- 매출을 달러로 세우면 할인율도 달러로 맞춘다

## 시나리오 규칙

- **이름과 세계 서술을 먼저 쓰고 값은 거기서 뽑는다.**
  값을 먼저 쌓고 이름을 나중에 붙이면 「비관」이 실제 최악보다 온건해진다.
  **가정 시트에 이름·세계 서술·관측 근거를 적을 자리를 만들고, 첫 시트에 세 줄을, 시트마다의 띠에 이름을 수식으로 올린다**
  **이름은 세계를 말한다**(2026-10-25 R1) — 근거 범위 안의 자리 말(하단 · 상단 · 가운데 · 중앙 · 중간값 · 하한 · 상한 · 분위 · 범위 · 아래 끝 · 위 끝 · 끝값 —
  이런 자리 말)이 이름에 들면 시나리오 이름이 아니다(기계 검사는 없다. W 갈래와 사람이 본다). 시나리오 이름은 매개의 위치가 아니라 세계를 말한다
- **비관은 「하나의 이야기」다. 「모든 다이얼을 최악으로」가 아니다.**
  다이얼을 전부 나쁜 쪽으로 한 칸씩 미는 것이 흔한 방법이다. **각 칸은 다 그럴듯한데
  동시에 다 일어날 확률은 아무도 세지 않는다.** 그렇게 지으면 비관은 시나리오가 아니라
  **전멸**이 되고 주당가치가 음수로 떨어진다. 그러면 사람은 「비관이 이상하다」고 판단해
  **비관을 빼려 한다 — 잘못 지은 것이 도구를 버리게 만든다.**
  **먼저 「무엇이 어긋나서」 나빠지는지를 한 줄로 적는다.** 그 이야기가 미는 칸만 밀고
  나머지는 기준 그대로 둔다. **적는 자리는 `시나리오이야기.비관`** 이다 —
  `한줄`(문장)과 `driver`(그 이야기가 미는 12번 행 번호). **값을 넣고 나서 이야기를 붙이는
  것이 아니라, 이야기를 먼저 적고 그 이야기가 미는 칸만 민다.** 유사기업 컷기준을 값 보기
  전에 선언하는 것과 같은 이치다. 자체검사 ㉕ 가 **선언과 실제를 양방향으로 대조한다** —
  선언에 없는데 민 칸도, 선언해 놓고 안 민 칸도 잡는다. **미는 driver 는 2~3개다** — 다모다란이 시나리오를 세우는 수다
  (Strategic Risk Taking Ch.6). 그는 best/base/worst 3분할을 **「가장 조잡한 형태」**라 부른다.
  어떤 투자든 worst 는 통과 못 하고 best 는 실패하지 않아 **판별력이 0** 이기 때문이다.
  실측(한화오션): driver 4개 → EV 3.5배가 4.1배로 벌어졌다. 둘로 줄이니 제자리로 왔다.
  **성숙 기업의 bear↔bull 은 대체로 2~3배다**(그의 실제 밸류에이션 실측). 그보다 훨씬 넓으면
  driver 를 너무 많이 민 것이다. **넓다는 것 자체는 결함이 아니다** — 넓은 범위는 리스크의
  스냅샷이고, 이미 위험조정 할인율로 할인해 놓고 범위가 넓다고 물리면 **리스크를 두 번 세는
  것**이다(그가 「double counting」이라 부른다).
  **EV 는 조금 움직이는데 주주가치가 크게 벌어지는 것도 결함이 아니다** — 순부채가 셋 다
  고정이라 생기는 레버리지의 실제 성질이다. 실측: 한화오션 EV 3.5배 → 주주 7.2배(순부채÷EV
  +27%), 씨젠 EV 5.3배 → 주주 4.2배(순현금). **같은 모델이 낸 두 그림이고 차이는 자본구조뿐이다.** 실측(한화오션): 「수주가 안 들어온다」 하나면 충분한데
  외주단가·임금·CapEx 까지 같이 밀어 **−12,137원**이 나왔다. 셋을 물리니 **+10,854원**.
    · **CapEx 는 매출을 따라간다** — 매출이 빠지고 FCF 가 눌리는데 증설을 그대로 하는
      회사는 없다. 물량이 빠지면 **미루거나 접는다** — 유지보수 수준(감가상각을 조금
      웃도는 자리)으로 내린다. **되풀이 2회** — SGC 회차에서 저자가 이미 짚었다
    · **투입단가는 물량과 같은 방향으로 안 간다** — 물량이 빠지면 외주단가도 임금 상승도
      **눌린다.** 협상력이 회사 쪽으로 온다. 물량 하락과 단가 상승을 동시에 걸면
      **두 악재를 겹쳐 놓은 것**이다. 공급망 충격·환율 급등으로 정말 그러려면
      **그때는 물량이 왜 같이 빠지는지**를 근거 칸에 적는다
    · **기준에 대규모 증설을 넣었으면 비관은 그 증설에 대해 무언가를 말해야 한다.**
      **먼저 그 증설의 비관 조건 NPV 를 잰다** — 증설을 끄고 비관을 다시 돌려 값을 견준다.
      **끄는 쪽이 값이 오르면 NPV 가 음수다.** 투자해서 생산해서 팔아도 이득이 안 남으면
      **공장을 짓지 않는 것이 회사가 할 일이다.** 비관은 그 판단까지 담는다.
      **어느 쪽으로 담을지는 「회사가 어디까지 확정했나」가 정한다.**
        · **계약·착공 전이다** → 접을 수 있다. 프로젝트 CAPEX(A-86p)의 비관 열을 줄이거나 0 으로 둔다.
          **회수도 같이 빠진다** — 같은 라인의 생산능력(A-668+2j) 증분을 비관 열에서 같이 뺀다 · 「미룬다·줄인다」
        · **착공·계약·이사회 승인이 끝났다** → 못 접는다. **CapEx 는 그대로 두고 회수**
          (그 라인의 가동률 램프 · 판매량 · 판매단가)**를 줄인다** — 「했는데 안 찬다」.
          그것이 매몰된 돈이고, **대개 이쪽이 진짜 하방이다**
      **CapEx 만 깎고 회수를 남기면 공짜 매출이다** — 비관이 기준보다 비싸진다(오류).
      **둘 다 안 건드리면 「증설은 반드시 성공한다」를 세 시나리오에 공통으로 깐 것**이다.
      실측(SGC에너지): 비관에서 데이터센터 증설 5,864억의 NPV 가 음수였다 — 끄면 주당
      190원이 오른다. 자체검사 ㉕ 가 잰다.
- **비관 종착 마진이 이 회사의 실측 평시 구간 언저리에 놓이는지** 본다. 실측 바닥보다
      더 낮으면 그것은 평시가 아니라 위기다 — 위기를 그리려면 그렇다고 적는다
    · **우위가 깨지는 이야기면 영구에서도 깨진다(S9-08).** 비관의 이야기가 경쟁 우위(해자 · 점유율 · 가격 결정력)가 무너지는 이야기면
      영구 RONIC → 영구기간 WACC, 종착 마진 → 운영 동종 중앙(또는 평시)으로 간다. 그대로 두면(비관에도 초과수익이 영원) 그 까닭을 근거에 적는다 — 자체검사 ㊿
  자체검사 ㉕ 가 이 셋을 본다. **막지 않는다** — 정말 전멸을 그리는 회차도 있다.
- **시나리오 값은 회사가 실제로 지나온 기간에서 가져온다.**
  사이클 블록의 이익률, 공시된 변동률 밴드의 하단·상단이 그 출처다
- **가져온 자리를 적는다.** 「비관 18.4%」가 아니라 「비관 18.4% (2019~2022년 한 사이클)」
- **서로 다른 시기에서 가져온 값을 한 시나리오에 섞으면 표시한다.**
  각각은 실제 값이어도 함께 나타난 적이 없으면 그 이유를 적는다
  **`조합이례도.py` 가 이것을 숫자로 잰다**(2026-10-21) — 예측 해마다 (매출성장률, 영업이익률)이 회사 자신의 어느 실적 해와 가장 가까운지와 그 거리
  (전 상장사 패널의 강건 척도). 문턱을 넘은 해는 그 조합이 이 회사에서 함께 나타난 적이 없다는 뜻이다. 같은 도구가 (5년 CAGR · 평균 이익률 · 이익률 폭)
  조합이 같은 집단에서 얼마나 드문지(MCD D² · 경험 백분위)를 함께 낸다
- **축은 셋까지.** 나머지는 기준값에 고정하고 고정한 값도 근거를 적는다
- **실제로 민 칸을 센다(S9-07).** 자체검사 ㉕ 는 선언(방향선언 · driver)이 아니라 비관(낙관) ≠ 기준인 줄을 이야기 묶음(매출물량 · 판매단가 · 능력 ·
  투입단가 · 원가 · 인건비 · 투자 · 운전자본 · 법인세 · 영구 · 할인)으로 센다. driver 를 비워 두면 경보, driver · `딸린행` 밖의 묶음은 「선언 밖 갈림」 경보,
  WACC · 영구성장률이 시나리오마다 갈리면 따로 경보다. 축(driver)과 그 축이 물고 움직이는 줄(`딸린행`)을 `시나리오이야기.<쪽>` 에 갈라 적는다
- **축과 딸린 것을 갈라 적는다.**
  축은 셋까지이고, 그 축이 물고 움직이는 항목은 축으로 세지 않되 같이 가른다.
  가른 뒤에는 세 값의 순서가 축의 순서와 같은지 확인하고, 관측 범위 밖으로 나가면 그 사실을 적는다.
  시트에는 축인지 딸린 것인지를 표시한다
- **무엇을 축으로 삼을지는 감이 아니라 민감도가 정한다.**
  기준을 고정하고 한 묶음씩 뒤집어 주당가치가 몇 % 움직이는지 먼저 잰다 — `python 스크립트/거친바퀴.py 가정.json --시나리오값` 이 묶음마다 그 줄의
  비관 · 낙관 값으로 뒤집은 주당가치 변동과 ±5% 판정을 낸다(S9-14 — 엔진 `민감도.시나리오값덮기`).
  **그 민감도는 배선된 모형으로 잰다** — 동인 지도 v0 의 `구조`(원가 줄 산식 · 인건비 · 유지규칙 · 운전자본)를 건 엔진의
  거친 민감도다. 매출비율 한 칸짜리 잠정 원가로 잰 순위는 판가 · 물량 축의 순위를 뒤집을 수 있다(「모델링 요청을 받으면」 · 2026-10-16).
  **±5% 안에 드는 묶음은 시나리오로 가르지 않는다.** 결과 폭만 넓히고 설명을 더하지 않는다.
  **다만 축에 종속된 제약 항목은 민감도가 작아도 남긴다.**
  물량을 올리면서 생산능력을 고정하면 낙관에서 물량이 설비를 넘는다
- **가정 시트에 세 칸이 있다고 다 채우지 않는다.**
  시트 구조가 「전부 채워라」로 유도한다. 규칙보다 시트가 세므로 채우기 전에 민감도를 잰다
- **할인율은 시나리오 축에 넣지 않는다.** 민감도로 따로 본다
- **한 축을 흔들면 물린 축을 같이 흔든다.**
  단가↔물량, 매출↔재투자, 사업부↔사업부
- **축을 정하는 순간 축에 종속된 제약을 값보다 먼저 건다.** 매출을 축으로 삼으면 인원·설비·운전자본이
  매출을 따라 움직이게 배선한 다음 값을 채운다(원가 줄 `연동기준` · `인원경로` · `유지규칙` · 회전일수의 시나리오 줄 — 검사 ㊻ 이
  선언과 실제를 견준다). **상수로 두고 매출만 올리면 낙관 마진이 관측 최고를 넘는다**
- **안 움직이는 줄도 갈라 적는다.** (2026-10-25 M1 — 레터 재구성 계약 0절 8)
  축(driver)과 딸린 것(`딸린행`)을 적었으면, 그 이야기에서 **움직이지 않는 줄과 그 까닭**을 `시나리오이야기.<쪽>.그대로[]`(`{"줄": 번호, "까닭": 글}`)에 적는다.
  「매출은 미는데 판관비 · 인건비는 왜 그대로인가」가 한 문장으로 서야 한다 — 고정비라서 그대로인 것은 판단일 수 있고, 판단이면 말한다.
  `줄` 은 12번 가정 행 번호(딸린행과 같은 번호) · 시트 이름(매출 · 원가 · 판관 · 인건비 · CAPEX · 운전자본 · 세금) · 「시트:줄」 가운데 하나다. 갈린 칸을 그대로라 적거나
  움직인 시트를 그대로라 적으면 선언과 값이 어긋난 것이다(경보). 값은 고치지 않는다 — 따라가야 하면 배선(원가 줄 연동기준 · 인원경로 · 유지규칙 · 회전일수)이나
  딸린행으로 잇고, 아니면 까닭을 적는다. **이 조문의 집행기는 자체검사 52 와 `시나리오전파.py` 다.** driver 의 종류마다 따라가야 할 시트(범용 표 — `시나리오전파.규칙표`):
    · 물량 · 매출(판매량 · 능력 · 가동률 · 수율 · 저량 · 매출 증가율) → 원가 · 판관 · 인건비(인원) · CAPEX · 운전자본 · 법인세
    · 판매단가 → 운전자본(매출채권) · 법인세 — 값만 미는 이야기는 투입 물량(인원 · 설비)을 늘리지 않는다
    · 투입단가 · 원가율 → 운전자본(재고 · 매입채무) · 법인세
    · 인건비 → 법인세
    · 투자(프로젝트) → 매출(회수 — 「CapEx 만 깎고 회수를 남기면 공짜 매출이다」)
    · 투자(유지) · 운전자본 · 법인세 · 영구 · 할인 → 따라갈 시트 없음
  판관 · 원가는 그 시트에 선 원가 줄로 가른다 — 합계에 섞인 감가상각 · 인건비 배분이 움직여도 판관비 본체가 그대로면 그대로다. 인원으로 짓는 인건비를
  물량 축이 밀면 기말 인원으로 가른다. 「움직였다」 는 예측 열 어디서든 기준과 0.1% 넘게 다를 때이고, 까닭은 10자 이상 한 문장이다
- **전략 투자의 규모도 시나리오마다 달라야 한다.** 비관에 기준과 같은 투자를 밀어 넣으면
  **회수만 깎고 투자는 그대로인 비대칭**이 된다 — 그 비관은 「사업이 안 되는 세계」가 아니라
  「돈은 다 쓰고 못 버는 세계」다. 회사는 그렇게 행동하지 않는다.
  **비관은 어디까지가 확정인지로 잡는다** — 착공·계약이 끝난 단계까지만 넣고 그 뒤 단계는 뺀다.
  실측(SGC에너지): 데이터센터 8,700억(60MW)을 세 시나리오에 똑같이 넣었더니 비관 주당가치가
  음수로 갔다. 증권사가 확정으로 보는 것은 40MW 이므로 비관은 그만큼만 넣는 것이 맞다.
  **매출을 축으로 삼으면 그에 딸린 투자가 같이 움직여야 한다**(위 「축에 종속된 제약」과 같은 자리)
- **물량을 축으로 삼기 전에 가동률을 먼저 잰다.**
  이미 상한 가까이 돌고 있으면 물량을 올리는 낙관은 증설 없이 성립하지 않는다.
  매출 분해 규칙에서 확인한 생산능력과 생산실적이 그 재료이고, 증설을 얹으면 자본적지출 규칙의 재투자가 같이 움직인다
- **낙관 시나리오의 주당가치가 기준보다 낮게 나오면 이름이 잘못 붙은 것이다.**
  매출만 올리고 마진과 재투자를 안 맞춘 경우다
- **항목별 극단은 겹치되 결과 지표에 상한·하한을 건다.**
  매출 낙관과 원가율 낙관을 같이 적용하면 영업이익률이 회사가 한 번도 낸 적 없는 수준으로
  올라간다. 세 시나리오의 **영업이익률과 판관비율**이 지나온 기간의 최저·최고 범위를
  벗어나면 조정한다. 벗어난 채로 두려면 왜 그 수준이 가능한지를 적는다
  범위는 2단계에서 받아 둔 **앵커 표의 가장 최근 구조 블록**에서 읽는다. 최근 두 해와
  반기만으로는 하강 국면이 표본 밖에 있어 범위가 좁게 잡히고, 반대로 전 구간을 한 자로
  쓰면 구조가 달라진 회사에서 옛 구간이 범위를 무너뜨린다
  **회사 자신의 범위 옆에 같은 집단의 범위를 놓는다**(2026-10-21 — `기저율.py`). 같은 규모 · 같은 산업의 5년 평균 이익률 · 매출 CAGR 분위와
  평균 회귀(분위별 남는 몫)다. 자기 과거로는 범위 안이어도 같은 집단에 그런 창이 0건이면 신호 경보다(자체검사 51). 실측: 어느 메모리 회사의 시나리오
  5년 평균 이익률 60~77% 는 한국 비금융 · 비부동산 상장사 5년 창 9,185개에 0건이었다(최댓값 52.5%)
- **이 조문의 집행기는 자체검사 ⑱ 이다. 눈으로 지키려 하지 않는다.**
  이 규칙은 오래 있었는데 **지켜진 적이 없었다.** 시나리오는 다이얼로 만든다 — 원가율을
  ±1.5%p, 판관비를 ±0.4%p 미는 식이다. **그 다이얼이 만들어 낸 영업이익률이 얼마인지는
  아무도 다시 안 본다.** 고정비가 있으면 1.9%p 를 밀었는데 마진은 3.3%p 가 움직인다.
  검사 ⑱ 은 세 시나리오의 마지막 예측 해 마진을 실제로 계산해 관측 범위와 맞대 본다.
    · 비관 < 관측 최저 → 경보. **왜 과거 최악보다 나쁜지** 적거나 되돌린다
    · **낙관 < 관측 중앙값 → 경보.** 낙관이 평범한 해보다 못하면 이름이 잘못 붙은 것이다
    · 셋 다 관측 최저 아래 → 오류. 폭이 아니라 **위치**가 틀린 것이다
    · **기준 > 관측 최고 → 경보 · 낙관 > 관측 최고 → 경보**(외부 제약 · 해자 근거를 적으면 검토 의견 R-59 로 닫는다 — 「낙관은 관측 안에서 멈춘다」)
    · **셋 다 관측 최고 위 → 오류** — 매출 배선 오류(가중 빈칸 · 물량이 원가에 안 닿음 · 가동률 × 수율 > 1 · 기준 매출 0)가 만든
      공짜 마진이 가장 흔한 원인이다(2026-10-16, S2-14 — 종전엔 아래쪽만 봐 마진 80% 판이 「어긋나지 않습니다」였다).
      **다만 관측창이 정상 국면을 담지 못한 회사는 경보다**(2026-10-17, S2R1-05) — 메타.생애주기.단계 가 창업기 · 초기 성장기 · 고성장기이거나, 관측창의 절반
      이상이 적자(흑자 전환 직후)이거나, 운영 동종의 영업이익률 최고가 세 시나리오를 덮으면 경보로 가르고 단위경제(공헌이익 · 고객 획득 비용 회수) ·
      성숙 동종 마진의 근거를 검토 의견 R-59 에 적어 닫는다
  **단조(비관 ≤ 기준 ≤ 낙관)는 셋의 순서만 본다. 셋이 어디 놓였는지는 안 본다.**
  세 개가 통째로 이력 아래로 내려앉아도 단조는 통과한다
- **구조 블록은 자동으로 끊고, 끊은 자리를 알린다.**
  매출이 한 해에 3배를 넘게 움직이면 합병·분할·연결범위 변화로 보고 그 앞은 다른 회사로
  친다(검사 ⑱ 이 스스로 한다). 실측(SGC에너지): 앵커 열 해의 최저 마진 −8.06%(2018)는
  **합병 전 구 삼광글라스**의 해다. 현 구조 2021~2025 의 최저는 **3.53%** 다.
  전 구간으로 재면 비관 1.02% 가 「과거 최악보다 낫다」로 **통과한다** — 9%p 를 잘못 재고
  검사가 조용해진다. 사람이 아는 값이 있으면 `관측.구조블록시작연도` 로 덮는다
- **순부채가 큰 회사에서는 이 한 칸이 부호를 뒤집는다.**
  실측(SGC에너지): 비관 마진을 관측 밖 1.02% 로 밀었더니 영업가치 3,159억이 순부채
  1.06조에 못 미쳐 **주당가치 −51,640원**이 됐다. 확인해 보니 원인은 투자가 아니었다 —
  전략 투자를 아예 빼도 −58,487원, 유지투자까지 감가상각 수준으로 조여 FCFF 를 열다섯 해
  내내 양수로 만들어도 −53,890원이었다. **음수 주가는 CapEx 가 아니라 마진이 만든다.**
  값이 음수로 나오면 CapEx 를 만지기 전에 **먼저 검사 ⑱ 을 본다**
- **결과 지표 대조는 워크북이 아니라 값을 굳히는 자리에서 먼저 돌린다.** 워크북을 다 만든 뒤에 걸리면 되돌아가는 길이 길다
- **영구가치 비중의 참고 문턱은 예측기간 길이에 연동한다** — 5~6년이면 85%, 7년 이상이면 80%.
  다만 이것은 **상한이 아니라 신호다**. 넘으면 조정을 강제하지 말고 예측기간 규칙의 네 줄
  보고(FCFF 합 부호 → 원인 → 트리거 → 처방)를 돌린다. g를 낮춰 비중을 잡으려 하지 않는다 —
  분모가 같이 움직여 거의 안 준다. **세 시나리오 각각에 대해 확인한다.** 워크북 검증행은
  켜져 있는 시나리오 하나만 보므로 스위치를 세 번 돌려 세 번 다 본다
- **확률을 매겨 기대값을 내지 않는다.** 세 값을 나란히 둔다
- 세 값이 크게 벌어지면 어느 입력값 때문인지 지목한다
- 가정은 `12. 가정_시나리오` 시트에만 넣는다. **계산 시트의 수식을 고쳐 시나리오를
  바꾸지 않는다.** 적용값 구간에 어느 구간을 넣느냐로만 바꾼다
- **시나리오로 담을 수 없는 위험은 담지 않는다.** 규제·소송·자금 경색처럼
  이야기가 끊기는 사건은 매출을 깎아 표현하지 않고 별도로 적어 둔다
- **보조 시나리오는 세 시나리오 곁에 한 사건의 경로를 그린다(S9-09 · 가정 `보조시나리오`).** 바탕 시나리오 위에 그 사건이 미는 칸만 덧씌운다 —
  예: 경기순환 회사의 골 · 회복(저점 시기 · 깊이 · 회복 속도 — 가격 경로 · 재고일수 · CAPEX 지연), 수주 회사의 수주 공백, 증설 회사의 지연 · 램프 실패,
  신작 · 파이프라인 회사의 출시 지연. 규제 · 소송 · 임상 실패처럼 이야기가 끊기는 사건은 보조가 아니라 「시나리오 밖 위험」으로 적는다(위 줄).
  보조도 한 이야기다(덧이 민 이야기 묶음 셋 이하) · 영구가치 비중 · 종착 마진 · 관측 · 바탕 대비 방향(`방향`: 하방 · 상방)을 세 시나리오와 같은 잣대로 본다(㊾).
  덧의 빈칸(None)은 바탕의 칸을 지워 0 으로 돌린다 — 금지(스키마 오류). 0 이 뜻이면 0 을 적고, 바탕 값을 둘 칸은 덧에서 뺀다
- **3P 는 짓는 단계의 시험이다(S9-08).** 자체검사 ㊿ 이 초안을 낸다 — Possible(엔진이 셈하고 영구기간 영업이익률 100% 미만 · 주당 0 이상) ·
  Plausible(driver 값이 관측 범위 안이거나 외부 제약 근거가 있다) · Probable(기준). 사람이 `3P.시나리오` 에 적은 판정이 초안보다 높으면 경보다
- **가치를 가장 크게 가르는 칸에 근거가 제일 없기 쉽다.** Normalization 가정(원가 줄 가정의 영구기간 열)·영구성장률·
  영구 투하자본이익률·비지배 조정률 같은 시점 가정은 한 칸이 주당가치를 배 단위로
  움직이는데, 연도별 가정과 달리 눈에 덜 띄어 근거가 비는 일이 실제로 있었다 —
  어느 회차에서 영구 마진 한 칸이 근거 없이 들어가 값의 전부를 정했고 어느 검증도 울지 않았다.
  **시점 가정은 값이 들어간 칸마다 근거를 반드시 적고, 그 칸의 민감도를 함께 보고한다**
- **비워 두는 것도 가정이다.** 영구 투하자본이익률을 비우면 「영구기간 자본비용과 같다」,
  곧 **초과수익이 영원히 0**이라는 뜻이다. 해자가 있다고 본 회사에 그것을 자동으로
  적용하지 않는다. 비운 채로 가려면 그 사실을 근거 칸에 적는다

### 시나리오 폭은 실측 분포에 대 본다 (1.1.3)

- **비관 · 낙관 끝을 근거 범위 끝으로만 잡지 않는다.** `갭해석.py` 가 비관 · 낙관의 마지막 해 영업이익률 · 매출 연평균 증가율을 실측 분포(실적 열 + 원고
  `관측.실측분포` {영업이익률 · 매출성장률: {값 [...], 출처}} — 과거 사이클의 값을 여기에 적는다)의 10 ~ 90 분위(설정)와 견주고, 시나리오 폭이 더 좁으면 경보한다.
  사이클 회사는 최근 실적을 그대로 잇는 **현재 마진 외삽 판**(영구기간 영업이익률 = 최근 실적 열)을 함께 셈한다. 종가가 범위 밖이면 **시장 판** 하나 —
  종가 쪽 시나리오의 영구기간 영업이익률을 실측 분위 끝 · 현재 마진 가운데 그 쪽 끝으로 옮긴 판 — 을 보조로 셈한다(기준 · 비관 · 낙관 값은 그대로)
- **이름표가 값과 어긋나지 않게 한다.** 「○○년 수준」 이름표는 그 해 실적 영업이익률과 0.2%p(설정) 안이어야 하고, 이름표의 방향 말(「원가 개선」 · 「물량 회복」)과
  가정 값의 방향(기준 대비)이 같아야 한다(부정 「늘지 않고」 는 뒤집어 읽는다). 어긋나면 경보한다 — 이름표를 고치거나 값을 고친다

### 관측 밖으로 미는 근거는 외부 제약뿐이다 (2026-09-11 신설, 기아 회차)

시나리오 규칙의 첫 하한이 「가정은 관측 분포 안(지어낸 폭 금지)」이다. 그런데 **관측이 아직 안 담은
사건이 법으로 예정돼 있는 회사**가 있다. 관세·보조금·세액공제처럼 **끝나는 날이 조문에
적힌 돈**이 그렇다. 그 돈이 사라진 뒤의 원가율은 과거 어느 해에도 관측된 적이 없다.

**그때만 관측 밖으로 민다. 그리고 근거 칸에 조문 번호를 적는다.**

실측(기아 2026-06-30): 재료비율 관측이 67.24~68.96% 인데 비관을 **70.0%** 로 두었다.
근거는 D 갈래가 원문으로 확인한 둘이다 — 미국 국내 조립분 상계 3.75% 가 2030-04-30 에
끝나고(연방관보 2026-09782), 한국산 15% 관세는 일몰 조항이 없으나 무역합의 연동이라
고시 한 장으로 25% 복귀가 가능하다(연방관보 2025-21940).

**지키는 것 셋.** 자체검사 ㊿ 이 집행한다(S9-08) — driver 값이 관측 범위(거친 바퀴와 같은 자) 밖이면 그 줄에 닿는 `제약.원가[]` 항목(적용행 = 그 번호)이
있고 근거 칸이 그 항목의 이름 · 조문을 가리켜야 한다. 자유 글로 닫지 않는다.
**「관측」은 그 회사 실적과 C2 운영 동종의 범위를 합친 것이다**(2026-10-18 S10-11). 회사 실적 몇 해만 자로 쓰면 운영 동종이 이미 보여 준 자리(예: 동종
최저 원가율)도 「관측 밖」이 되어 모든 비관 · 낙관이 경보로 선다. 범위 끝에서 허용폭 안은 끝의 탐색이라 목록 한 줄이다. **허용폭은 한 함수다**
(`거친바퀴.범위끝허용` — 범위 폭의 5% 와 표시 유효숫자 4자리의 한 단위 가운데 큰 쪽. 2026-10-18 S10R1-N4. 표시 4자리 한 단위는 소수 눈금(비율 · 계수 · 증가율)에만 쓴다 — 연도 · 연수 · 개월 · 인원 같은 정수 눈금은 반올림해 적은 끝값이 없어 폭 5% 만 쓴다. 네 자리 연도에 한 단위(1년)를 주면 「범위 끝 + 1년」이 범위 안이 되어 결정 3 문항이 뒤집힌다(S10R2-N1). 눈금은 손잡이 · 칸이 적은 척도에서 읽고, 척도를 모르면 양 끝과 지금 값이 모두 정수인지로 가린다) — 거친 바퀴의 「범위 밖」 · 범위 확인 글 · ㊿ 의
끝 근처가 같은 자로 읽는다. 허용폭 밖이라도 **값 영향이 5% 미만**(원가율 줄은 끝 차 ÷ 영업이익률, 그 밖은 끝값으로 옮긴 주당가치 차 — `거친바퀴.값영향문턱`)이면
경보 · 3P 강등 대신 목록 「관측 끝 · 값 영향 x%」로 둔다(S10R2-N4 · 2026-10-18 결정 — 영업이익률의 57% 짜리 이탈이 0.1% 짜리와 섞여 묻히지 않게). 값 수준의 상대 5% 는 쓰지 않는다 — 원가율 0.8 이면 ±4%p 라 영업이익률 몇 % 회사의 이익률을 절반 넘게 바꾸는 낙관이
「끝의 탐색」으로 지나갔다. 원가율 줄은 끝에서의 차를 「영업이익률 x% 대비 몇 %p」로 함께 적는다. 영구기간 RONIC(213)은 이 자로
보지 않는다 — 종착 정합은 ⑥, 동종과의 거리는 ㊼ 이 본다. **이 넓힘은 사람이 확인할 거리다** — 이 절의 「관측」이 회사 실적만 뜻한다면 `_관측범위` 의
운영 동종 합을 끈다(`자체검사.동종넓힘 = False`).
- **1차 자료여야 한다.** 매체 기사로 관측 밖을 밀지 않는다. 법령 원문·관보·고시다
- **끝나는 날이나 바뀌는 경로가 조문에 있어야 한다.** 「나빠질 수 있다」는 근거가 아니다
- **낙관은 관측 안에서 멈춘다.** 관측 최저보다 좋은 값을 쓰려면 같은 급의 근거가 있어야 하고,
  없으면 관측 최저에서 멈춘다. 기아 회차의 낙관이 FY2024 관측 최저 67.24% 에서 멈춘 것이 그것이다.
  **비관만 관측 밖으로 나가는 것이 비대칭으로 보이지만, 근거의 비대칭을 그대로 옮긴 것이다**

## 기저율 · 이례 신호 규칙 — 같은 집단 · 자기 과거 · 말과 실현 (2026-10-21 신설)

**회사 자신의 과거와 외부 제약 말고 자를 하나 더 둔다 — 같은 처지에 있던 다른 회사들이 실제로 어떻게 됐나**(기저율 · reference class forecasting).
그리고 표가 못 보는 이례를 통계로 표시한다. 도구 여덟이 **값을 정하지 않고 「신호」만 낸다.** 신호는 자체검사 51(검토 R-167) · 모순 장부 M-10 ·
거친 바퀴의 「기저율 자리」가 같은 목록(`스크립트/신호파일.py`)으로 읽는다. 감사 데이터 분석의 원칙을 가져왔다 — 분석은 볼 대상을 좁히고, 판단은 사람이 한다.

- **기법은 값을 내지 않는다. 사람이 볼 줄을 만든다.**
  신호는 「이 가정이 같은 집단 · 자기 과거 · 말과 실현에서 어디에 서나」의 관측이다. 신호가 섰다고 값을 고치지 않는다 — 그 위치를 근거 칸에 적고,
  그래도 그 값을 쓰는 까닭을 적는다. 적었으면 `검토의견.R-167` · 장부 「해소」로 닫는다. **신호의 값을 가정 시트에 직접 넣지 않는다**(현장 관측치 규칙과 같다)
- **문턱은 결과를 보기 전에 정한다.**
  문턱 · 시드 · 분위는 도구 곁 설정(`기저율설정.json` · `이례표시설정.json` · `밴드사전.json` · `조항설정.json`)에 있고 도구는 그것을 바꾸지 않는다.
  결과를 보고 문턱을 옮기면 결과 조정이다. 바꾸려면 설정의 개정 이력에 날짜와 까닭을 적는다
- **강건 추정을 기본으로 하고, 설정을 바꿔 뒤집히는 결론은 쓰지 않는다.**
  중앙값 · MAD(Modified Z) · MCD(강건 공분산)로 오염된 값이 기준 자체를 끌어당기는 것을 막는다. 실측(2026-10-21 시제품): Huber 회귀는 y 쪽 이상치에는
  강했지만 이익률 −8,000% 같은 x 쪽 지렛점에 무너져 1년 계수가 0.73 에서 0.08 로 꺼졌다. 비교 집단(전체 · 같은 규모 · 같은 산업 3 · 2자리)과
  설정(겹치지 않는 창 · 표시 제외 · support · 시드)을 바꿔 돌리고, 한 설정에서만 걸린 것은 「설정에 따라 갈림」으로 적는다
- **χ² 문턱이 아니라 비교 표본 안의 경험 백분위로 판정한다.**
  재무 비율은 꼬리가 두껍다 — 실측에서 한국 상장사 5년 창의 17~26% 가 χ²(0.99) 를 넘었다. 정규 문턱으로 재면 경보가 넘친다
- **조합 이례(D²)는 방향을 모른다 — 변수별 z · 두 변수씩 D² · 같은 쪽 꼬리 수를 함께 적는다.**
  실측: 대상의 위쪽 이례를 쟀는데 표본 꼬리의 89~91% 가 적자 회사였다. 백분위만 보면 드묾을 덜 보게 되고, 무엇이 드문지(그때는 이익률 수준 하나)가 사라진다
- **표시는 「틀릴 수도 있다」이지 「틀렸다」가 아니다.**
  Modified Z(문턱 3.5)는 표시만 하고 지우지 않는다. 실측에서 한국 상장사 연도별 영업이익률의 12.1% 가 걸렸고 대부분 실제 극단이었다.
  표시를 넣은 결과와 뺀 결과를 둘 다 낸다. 관측이 적으면(시계열 6 · 유사기업 5 미만) 「표본 부족」이고, MAD 가 0 이면 「잴 수 없음」이다
- **사이클 경로는 CAGR 하나로 요약하지 않는다.**
  시작 해를 마지막 실적 해로 잡느냐 첫 예측 해로 잡느냐에 따라 같은 시나리오가 같은 집단의 82번째 백분위에서 8번째로 뒤집혔다(실측). 기저율은 두 창을 다 낸다
- **기저율 표본은 금융업(KSIC 64~66)과 부동산업(68)을 뺀다**(설정 `제외_산업`).
  실측: 5년 평균 영업이익률 60% 이상 창 여덟이 전부 리츠였다 — 영업회사의 기저율에 임대료 회사가 섞이면 상한이 뜬다
- **패널은 둘이고 표시통화가 고른다**(2026-10-22 — 국가 축). 원화 → 국내 상장사 패널(DART), 달러 → 미국 전 제출인 패널(SEC Financial
  Statement Data Sets 분기 ZIP — `sec_fsds_패널.py`가 연차 양식 · 비차원 · 연결 실체 · 당해 연도 값만 골라 같은 열 이름으로 짓는다).
  국가 블록(`기저율설정.json` 국가별)이 제외 산업(KR KSIC 64~66 · 68 / US SIC 60~67 금융 · 보험 · 부동산) · 매출 하한 · 규모 구간을
  달러로 옮겨 덮고, 분위 · 평균 회귀 · 창 둘 · 신호는 같은 코드다. **국내 패널은 외국 회사의 비교 집단이 아니고 그 반대도 같다** —
  표시통화가 둘 다 아니거나(엔 · 유로 …), 그 국가 패널을 아직 받지 않았거나, 패널에 없는 회사는 기저율 · 조합 이례의 패널 자리가 「해당 없음」이다.
  미국 패널 받기는 `python 스크립트/기저율.py --받기 --국가 US`(없는 분기 ZIP 만 · 키 없음 · User-Agent 연락처는 환경변수). 대상 식별은
  회차 `_raw/submissions.json`(cik · sic) 또는 `_raw/companyfacts.json`(cik — `sec_fetch.py` 산출)
- **NLP 추출은 원문 인용과 위치가 없으면 버린다.**
  표현 · 조항 · 문장을 LLM 이 뽑아도 도구가 그 인용이 원문(접수번호의 텍스트)에 글자 그대로 있는지 대조하고, 없으면 그 행을 버린다 — 근거 4칸의 출처가 없는
  값과 같다. **표현을 엉뚱한 제품 · 지표에 붙인 오류는 대조가 못 잡는다** — 대장의 인용 열이 사람의 대조 재료다
- **말로 준 변동률은 그 회사의 실현과 견준다.**
  밴드(`밴드사전.json`)는 사전이고, 표현-실현 대장이 그 밴드의 근거다. 실측(메모리 회사 2022~2026): 짝 30 중 20 이 실현 매출을 품었고 원화 기준으로
  읽으면 13 이었다(ASP 는 달러 기준으로 읽는다) · 국문 「소폭」을 회사 영문판이 Low · Mid · High-single 로 갈라 옮겼고 실현은 0.1~7.5% 였다 ·
  「약 N%」 는 ±1%p 밴드에서 11 중 5 가 벗어났다. **같은 분기의 영문판 밴드가 있으면 그 밴드를 먼저 쓴다**
- **공시 원문을 여러 회사에서 대량으로 받는 일은 사람의 허락이 먼저다.**
  서술유사도는 후보 원문이 공용 캐시에 없으면 받지 않고 몇 곳이 비었는지만 알린다(`--받기` 를 줄 때만 받는다). 받더라도 1차 후보만이다(「싼 조회로 전수,
  비싼 조회는 좁힌 뒤」). 대상회사 한 회사의 정기보고서는 이 제한 밖이다(표현실현 · 문장비교 · 조항추출)
- **표본은 결과와 무관한 기준으로만 가른다.** 사업 서술 유사도 · 산업분류 · 규모로 가르고, 베타 · 상관 · 수익률로 가르지 않는다

**도구와 자리** — 단계 번호는 집대성이다. 산출은 모두 가정 곁 `_raw/` 이고 꼴은 `가정_스키마.md` 「기저율 · 이례 신호 산출물」 절이 정본이다.

| 도구 | 단계 | 무엇을 보나 | 산출 |
|---|---|---|---|
| `기저율.py` | 0 · 3-1 · 4 · 7 | 전 상장사 11년 패널(공용 캐시 — 원화면 KR · 달러면 US · 2026-10-22)의 3 · 5년 매출 CAGR 분위(규모 · 산업) · 영업이익률 평균 회귀(분위 추적 · 계수) · 시나리오 경로의 자리(두 창) · 5년 평균 · 영구 이익률의 드묾 | `기저율.json` |
| `sec_fsds_패널.py` | 0 | 미국 패널 짓기 — SEC FSDS 분기 ZIP → 연차 양식(10-K · 20-F · 40-F) · 비차원 · 연결 실체 · ddate = period · filed 최신 → `주요계정_{회계연도}.csv` · `산업분류.csv`(SIC). `기저율.py --받기 --국가 US` 가 부른다 | 공용 캐시 `기저율/US/` |
| `조합이례도.py` | 3-1 · 4 | (5년 CAGR · 평균 이익률 · 이익률 폭) 조합의 D²(MCD) · 경험 백분위 · 자기 과거 최근접 해 | `조합이례도.json` |
| `짝기저율.py` | 4 · 7 | 변수 짝의 실증 기준 — 국내 상장사 표본에서 성장대별로 CAPEX ÷ 상각 · 자산 회전 · 증분 영업이익률 · 판관비율 · 운전자본이 실제로 어디에 있었나(분위)와 정합 규칙이 실제로 선 빈도. 정합 경로표가 읽는다. 값을 정하지 않는다 | `{공용}/기저율/짝기저율_KR.json` |
| `정합경로.py` | 4 · 7 | 회계연도별 정합 경로표(매출 · 판매량 · 인원 · 1인당 매출 · 비용률 · 증분 영업이익률 · CAPEX ÷ 상각 · 순운전자본 · ROIC)와 짝 판정(같은 방향 · 어긋남 · 재료 없음 — 투입단가 전가 · 환율 노출 · 줄 계단 · 산업 대표값 대조 포함) · 시나리오 대조. 자체검사 69 가 같은 함수를 쓰고 레터 부록(`레터경로.py`)이 산출을 읽는다 | `정합경로.json` |
| `이례표시.py` | 2(A3 뒤) · C2 뒤 | 앵커 · A3 회전일수 · 성격별 비용 비율 · 유사기업 βU · PER · PBR 의 Modified Z 표시 · 「반복되면 일회성 아님」 | `이례표시.json` |
| `문장비교.py` | 2 · 분기 점검 | 연도별 사업보고서 「사업의 내용」의 새 · 빠짐 · 바뀐 문장 · 숫자 바뀜 · 구조 변화 낱말 | `문장비교.json` |
| `표현실현.py` | 2-1(B2 CP3) | 공시가 말로 준 물량 · 단가 변동과 품목별 수익 주석이 허용하는 실현의 짝 · 넓은 표현 · 공시와 구두가 갈린 분기 | `표현실현.json` |
| `조항추출.py` | D | 주석 · 본문의 장기공급계약 · 재무약정 · 지급보증 · 우발부채 문단 후보 · 외부 제약 항목의 `원문인용` 대조 | `조항후보.json` |
| `서술유사도.py` | C1 | 대상과 후보의 「사업의 내용」 문자 n-gram 코사인(경로 ② 보강 · 선정 아님) | `peers/서술유사도.json` |
| `유사기업거리.py` | C2 뒤 | 재료 표의 규모 · 성장 · 수익성 · 부채비율로 잰 대상과의 강건 거리(선정 아님) | `peers/유사기업거리.json` |
| `주석태그.py`(2026-10-22) | 2(A3 뒤) | XBRL 원본의 주석 태그 값(성격별 비용 · 유형자산 변동 · 인건비)을 A3 텍스트 추출값과 같은 기간 · 단위로 대사 — 1% 넘게 다르면 경보(고르지 않는다 — 모순 장부) · 태그에만 있는 항목 참고 | `주석태그.json` |
| `kam추출.py`(2026-10-22) | 2(A1 원문 뒤) | 사업보고서 원문 묶음의 첨부 감사보고서에서 핵심감사사항(제목 · 이유 · 절차 원문 인용)을 뽑아 낱말 사전으로 동인 지도 노드에 「회계 추정 위험」 표시(참고). 값 · 근거 강도를 바꾸지 않는다 — 바꾸려면 사람이 정한다 | `핵심감사사항.json` |
| `도착점가드.py`(2026-10-25 Y3) | 젊은 회사 경로(도착점형) · 끝(396) | `도착점` 블록의 사업 단위마다 내재 성장률 · 경로 앞 해 성장률 · 목표 마진의 같은 규모대 패널 분위 · 내재 점유율(출처별) · 선례 수, 회사의 예측기간 한계 ROIC 대 안정 ROIC · 자본비용 | `도착점가드.json` |

- **기저율의 자는 두 변수에서 다섯 비율로 넓어졌다(2026-10-22 — 비율 자리).** 상세 패널(KR `dart_일괄패널.py` · US `sec_fsds_패널.py` 상세 열 — 매출원가 · 유형자산 · 매출채권 · 재고 ·
  매입채무 · 영업현금흐름 · CAPEX · 감가상각비)이 있으면 `기저율.py` 가 매출채권 · 재고 · 매입채무 회전일수(178 · 182 · 186) · 매출 대비 CAPEX(851) · 상각률(156)의
  같은 집단 분위(5년 창)와 기준 시나리오 첫 · 끝 열의 자리를 낸다 — 전체 집단 꼬리면 경보, 그 밖 집단만이면 참고. **정의가 엔진 자와 다르다**(패널 매출채권은 기타채권을 품고,
  CAPEX 는 성장 투자를 품고, 상각률 분모는 기말) — 설정의 `근사` 글이 신호에 붙는다. 상세 패널이 없으면 「재료 없음」 한 줄 · 종전과 같다.
  실측(2026-10-22): KR 2,600곳 · US 13,000곳 — US 매출채권 회전일수 중앙값 48일 · 재고 92일 · 매입채무 55일 · CAPEX/매출 2.8% · 상각률 26.6%

- **신호는 한 꼴이다** — `{"출처", "종류", "대상", "값", "문턱", "글", "등급": "경보" | "참고"}`. 자체검사 51 은 경보를 경보로, 참고를 목록으로 내고
  **오류를 내지 않는다.** 엔진 값을 읽는 신호(기저율 · 조합이례도)가 가정 파일보다 오래됐으면 「다시 돌리지 않았다」 경보다 —
  멈춤 때 잠정 가정으로 낸 신호가 확정 뒤에도 남지 않게 5단계에서 다시 돈다
- **멈춤 문항의 근거 칸에 기저율 자리를 병기한다.** 거친 바퀴가 신호 파일을 읽어 「기저율 자리」 블록을 한 표 아래에 붙인다 — 값 · 순위 · 범위는 바꾸지 않는다
- **도착점형 가정은 서사를 패널로 검사한다 — `도착점가드.py`(2026-10-25 Y3 · 값을 고치지 않는다).**
  `python 스크립트/도착점가드.py <가정.json> [--회사 <고유번호>] [--국가 KR|US] [--자리 <패널 폴더>]` → 가정 곁 `_raw/도착점가드.json`(「도착점가드/1」 — 가정_스키마).
  가정 파일에 `도착점` 블록이 없거나 `켜기` 가 false 면 「도착점 블록 없음 — 건너뜀」 으로 종료 0 이고 파일을 쓰지 않는다(기존 회차에 영향 없음).
  사업 단위마다 다섯을 잰다 — 문턱은 `스크립트/도착점가드문턱.json`(근거와 함께 · 결과 전에 정한 값 · 개정 이력):
    ① **내재 성장률** = (도착 매출 ÷ 기준 매출)^(1 ÷ 연수) − 1, 연수 = 도착연도 − 기준 매출 기간 id 의 해. 같은 규모대 상장사 패널의 같은 길이 창 CAGR(`기저율.py` 의
       `국가맞춤` · `패널읽기` · `자료제외` · `cagr창` · `집단들` — 국가 · 규모 구간 · 산업 집단 · 양 끝 같은 구분 · 대상 뺌이 기저율과 같다)에서 몇 분위인지.
       창이 패널보다 길면 패널이 허락하는 가장 긴 창(지금 10년)으로 줄이고 「창 축소」 로 적는다. 위 꼬리(백분위 ≥ 95%)가 비교 집단 둘 이상이면 경보, 하나면 참고.
       **덧 — 경로 앞부분**: 엔진 매출 구분 줄(4번 46 + 구분)의 기준 해 → 3년 뒤 CAGR 을 3년 창에 댄다(설계 2-3 「1~3년차 성장률의 기저율 분위」)
    ② **내재 점유율** = 도착 매출 ÷ 시장 규모 — **출처마다 따로**(평균 내지 않는다). 채택 출처가 100% 를 넘으면 경보 · 회사 제시(걸러냄)를 뺀 출처끼리
       최댓값 ÷ 최솟값 ≥ 3배면 「출처마다 크게 갈림」 경보 · 채택 출처가 「회사 제시」 면 경보. 통화가 다른 시장 규모는 **환율로 옮기지 않고** 「잴 수 없음」.
       시장 규모 연도 ≠ 도착연도면 표시
    ③ **목표 마진** — 같은 패널의 5년 매출가중 평균 영업이익률 창(`기저율.조합창` — 이익률 드묾과 같은 창)에서 그 값 이상인 비중. 규모는 **도착 매출의 구간**(성숙 크기).
       5% 이하(또는 0건)가 비교 집단 둘 이상이면 경보. 확장 옵션은 이 항목만 잰다
    ④ **한계 ROIC**(회사) = Δ세후영업이익(엔진 2번 19 — 첫 연간 예측 열 → 끝 열) ÷ 그 사이 순재투자 합(2번 21 CAPEX − 20 D&A + 22 순운전자본 증가 — 끝 열 앞까지 ·
       한 해 늦춤 · 엔진 증분 ROIC 와 같은 꼴). 연구개발비 자본화를 켠 판은 조정 세후영업이익(2번 116) · 조정 재투자(2번 117)로 잰다(산출 `잣대` 칸 —
       엔진 증분 ROIC 와 같은 잣대 · 2026-10-25 Y3-2). 안정 ROIC(블록 `안정.ROIC` → 없으면 엔진 영구 ROIC) · 자본비용(블록 `안정.자본비용` → 없으면 엔진 영구기간 WACC
       — 짓기 뒤에는 둘이 같다: 도착점짓기가 영구 βU 를 역산해 둔다)과 대조:
       안정 ROIC 의 3배 초과 경보 · 3분의 1 미만 참고 · 예측기간 WACC 미만 경보(자본비용보다 낮은 수익률로 산 성장) · 재투자 없이 이익이 늘면 경보 ·
       안정 ROIC 가 영구 자본비용의 3배를 넘는데 `안정.근거` 가 비면 경보(있으면 참고) · 안정 ROIC < 자본비용 참고. 연간 열이 일곱 이상이면 앞(1~5) · 뒤 구간도 낸다
    ⑤ **선례** — `경로.선례` 가운데 이름과 출처가 다 적힌 것이 둘 미만이면 근거 강도 「유추」(하나) · 「선례 없음」(0) 경보(선례 곡선 대장 P2). 출처 없는 선례는 세지 않고 이름을 적는다
  **패널이 없으면 ① · ③ 은 「재료 없음」**(값은 남긴다) · 표시통화가 KRW · USD 밖이면 「해당 없음 — KR · US 패널 밖」 이고 멈추지 않는다(② · ④ · ⑤ 는 선다).
  근거 범위 표(`근거범위표[]`)에 칸마다 값 · 같은 규모 집단의 10 ~ 90% 띠 · 중앙값 · 관측 최대 · 백분위 · 출처를 싣는다. 회전율(앞 · 뒤)은 패널 자산회전율(매출 ÷ 자산총계)
  띠를 **[유추]** 딱지로 싣는다 — 블록의 회전율은 매출 증분 ÷ 투하자본 증분이라 정의가 다르고, 이 줄은 경보를 내지 않는다.
  가정에 `도착점짓기` 기록이 없거나 엔진 예측 열 개수(연차 — 기중 기준일의 잔여 기간 열도 한 해로 센다 · 년 합 9.5 가 아니다 · 2026-10-25 Y3-2)가 블록 `예측연수` 와
  다르면 참고 — 경로 앞 해 · 한계 ROIC 는 지금 엔진 칸의 값이다(`도착점짓기.py` 를 먼저).
  신호는 신호파일 꼴(DCF 적합성과 같다) · 고지글은 사실만(권유어 없음 · 「값을 바꾸지 않았다」 로 끝난다). 종료 0 경보 없음 · 1 경보 · 2 입력오류.
  **패널의 생존 편향을 적는다** — 창의 양 끝 해가 다 있는 회사만 담기므로 성장 분위는 실제보다 덜 드물게 나온다(경보 글에 함께 싣는다).
  **연결(2026-10-25 본선)** — 신호 실행기 「끝」 단계 396(DCF 적합성 395 뒤 · 변수카드 앞)이 재료 「가정:도착점.켜기」 로 돌린다(블록이 켜진 가정에서만 · 아니면
  「해당 없음」 으로 건너뛰고 실패로 세지 않는다). 종료 1 은 실행기가 「돎(경보)」 으로 읽는다. `신호파일.엔진값파일` 에 들어 가정보다 오래되면 51 이 「다시 돌리지 않았다」
  경보를 낸다. 가드 고지를 워크북에 싣는 일(Y3 가드 조문 6절 제안)은 **다음 묶음**이다.
  남긴 것(Y3 가드 조문 7절) — 성숙 동종(C2 운영 동종) 분위 · 매출총이익률 근거 범위 · 상장사 생존 기저율 표 · 단계별 확률(rNPV) · 비관 · 낙관 판의 한계 ROIC.
  실측(2026-10-25 · 공용 KR 패널 2,681곳 · 2015 ~ 2025 · 키트 예시 가상 회사에 시험 블록): 기준 134,800 → 도착 300,000 백만원(10년 8.3%) 같은 규모(1천억 ~ 1조) 79백분위 ·
  기준 58,600 → 600,000(26.2%) 전체 99 · 같은 규모 97백분위 경보 · 목표 마진 25% 이상인 5년 창 1.4% 경보 · 한 번 도는 데 약 5초

**국가 축 — KR · US 밖(2026-10-24 W13).** 표시통화가 KRW · USD 밖이면(TWD 등) 기저율 · 조합이례도 · 지속성 · 계수사전 · 사후대조 보정은 **「같은 집단 띠 없음 — KR · US 패널 밖」(해당 없음)** 으로
내려앉는다(이미 그렇게 돈다 — `기저율.국가판정`). 그 나라 패널을 더하는 일은 따로(대만은 MOPS · TWSE OpenAPI 로 패널을 지을 수 있다 — 숙제).

**국내 상세 패널 변수(2026-10-24 PK).** 근거 표가 비던 칸(세율 · 영구 마진 · 원가율 · 회전일수 · 상각률 · 인원 · 급여 · 설비계수 · 내용연수)의
같은 정의 패널을 `{기저율}/KR/상세변수/<변수>.csv`(열: 고유번호 · 회계연도 · 값 · 분자 · 분모 · 단위 · 기준(연결/별도) · 원천 · 기간끝 · 딱지(같음/[유추]) · 비고)와
`목록.json`(변수마다 정의 · 모델 칸 · 해별 회사 수 · 커버리지(분모 = 기저율 패널과 같은 규칙) · 정의 가능 분모 대비 커버리지 · 원천 as-of · 이어받기 상태)에 둔다.
도구 셋이 짓고(`상세변수공통.py` 가 계약 한 벌), 기저율 · 지속성 · 사후대조 · 변수카드는 **있을 때만** 읽는다(PM 갈래가 잇는다).
- `dart_상세변수.py`(A — 새 호출 0) — 받아 둔 일괄 본표 · 주요계정에서 유효세율_1년 · 유효세율_3년 · 현금세율_3년 · 영업이익률_5년평균 · 매출원가율 · 판관비율 ·
  매입채무회전일수 · 재고회전일수_원가 · 상각률_기초순액. **2015~2018 항목코드 접두 `ifrs_` 를 `ifrs-full_` 로 읽는다**(안 그러면 그 네 해가 빈다 —
  같은 결함이 `dart_일괄패널.py` 항목코드 표에 있다 · 상세_2015~2018 매출원가 7곳). 순수 매입채무만(「및 기타채무」 코드라도 항목명이 「매입채무」 뿐이면 순수 — as filed).
  감가상각비는 현금흐름표 본표에 적은 회사만이라(약 400곳 · 구조 한계) 상각률은 C 단계 주석으로 2023~ 를 보강해 합친다(`_보강_주석/`).
- `dart_직원패널.py`(B) — OpenDART 직원 현황(empSttus) 전수 · 회사계 줄 → 성별 합계 줄 → 그냥 더하기 · 최근 해부터 · 하루 상한(기본 1만) · 사용 한도(020)에서 멈춤 ·
  받은 응답은 `_원천/직원현황/<연도>.jsonl` 에 쌓여 다음 실행이 이어받는다. 직원수 · 급여총액 · 1인평균급여 · 인원증가율 · 1인평균급여증가율 · 급여총액증가율.
  **회사 단독(별도) · 급여만** — 수준(1인평균급여)은 모델 503(연결 급여 ÷ 본사 인원)과 범위가 달라 범위 환산 배수(연결 급여 ÷ 별도 급여총액)를 곱해 견주고,
  증가율 띠가 본론이다.
- `dart_주석패널.py`(C) — XBRL 원본 주석(2023~ 자산 규모 단계 도입). `dart:ReportedAmountMember` 를 축 없음으로 읽는다. 설비계수(설비 집약 회사만 · 성격별 합계 ≈
  매출 − 영업이익 ±5% 검증) · 평균내용연수 · 기계장치내용연수 · 인건비율(별도 종업원급여 ≥ 직원현황 급여총액 × 0.8 검증) · 유지율_취득원가 · 평균유효세율_주석 +
  상각률 · 매입채무 보강. 창은 2023~2025 — 지금은 같은 해 같은 집단의 분포(기저율 띠)만 서고, 지속성 전이 · 정직 백테스트는 D(역보강)나 2026 사업보고서 뒤.
- **딱지는 근거 표에 그대로 보인다** — 「[유추]」 변수(세율 · 5년 평균 · 내용연수 · 1인평균급여 수준)는 표에 무엇이 다른지(비고)를 함께 싣는다. 모델 196(법정세율)의
  값 근거는 세율표(법령)이고 패널 유효세율은 대조다.

**국내 상세 패널 갱신 · 이어받기(PK).** 새 사업보고서(3~4월)가 나오면: `dart_일괄패널.py --받기`(본표 ZIP) → `dart_상세변수.py` → `dart_직원패널.py`(그 해 분모만 새로 부른다) → `dart_주석패널.py`(그 해 목록 · ZIP) →
`사후대조.py 패널 --국가 KR`(새 변수를 보정표에 — PM 이 변수 목록에 넣은 뒤).

**D 단계 — 2019~2022 원문 역보강(PK · 설계).**
- 목적: 주석 변수(설비계수 · 내용연수 · 인건비율)의 해를 2019~2022 로 늘려 지속성 전이 · 정직 백테스트를 세운다.
- 표본: 2023~2025 에 주석 값이 선 회사 가운데 산업 2자리 × 규모 구간으로 고른 약 600곳(설비 집약 우선).
- 원천: 사업보고서 원문(`document.xml` ZIP)의 「비용의 성격별 분류」 · 「유형자산 변동표」 표 — 키트 A3 원문 파서(`동인원천.py` 의 성격별 · 자산군 표 읽기)를 재사용.
- **먼저 정확도를 잰다**: 2023~2025 겹치는 해에서 원문 표 값 ↔ XBRL 주석 값을 맞대 회사 · 항목별 일치율(±1%)을 내고, 90% 미만 항목은 역보강에 쓰지 않는다.
- 비용: 원문 약 2,400건 · 수 GB · 하루. 산출은 같은 변수 CSV 에 원천 「원문 표」 · 딱지 그대로로 합친다(보강 꼴 — `_보강_원문/`).

**국내 상각률 · 매입채무의 2015~2022 는 세 층으로 메운다(2026-10-24 PN — D 단계 구현).** ① 일괄 본표(감가상각비를 CF 본표에 적은 회사) ② 주석 XBRL(2023~ ·
같은 ZIP 의 비교 기간으로 전년 한 해 — 호출 0) ③ 사업보고서 원문 역보강(`python 스크립트/dart_주석패널.py --원문역보강`). 차례는 ① → ② → ③(앞 층이 있으면 뒤 층을 쓰지 않는다).
원문 역보강은 **정확도를 먼저 잰다** — 표본(주석 XBRL 2023 · 2024 가 있는 회사 · 설비 집약 먼저 · 매출 큰 차례)의 첫 XBRL 해 전기(그 해 원문은 옛 꼴 표 — 역보강할 해들과
같은 꼴)에서 원문 값과 XBRL 값을 ±1% 로 맞대 항목마다 일치율을 내고(`_원천/원문/정확도.json`), **90% 이상 · n ≥ 30 인 항목만** `_보강_원문/` 에 「원문 역보강」 딱지로 남긴다
(목록 칸 `원문역보강_줄`). 원문 표는 연결 주석 「유형자산」 변동표의 합계를 세 꼴(줄 꼴 · 열 꼴 「증감내역」 · 두 해가 구획마다 이어 적힌 꼴)로 읽고, 합계가 나머지의 합
또는 이월과 맞을 때만 받는다. 첫 실측(600곳 · 원문 1,603편): 상각 90.4% · 취득 91.6% · 기말 92.3% · 기초 92.7% 통과 · 매입채무 88.9% 미달(쓰지 않음) —
KR 상각률_기초순액 커버리지 32.3% → 40.3%(정본 숫자는 `연구/패널변수_20261024/PN_결과.md`).

**미국 상세 변수(2026-10-24 PU — 연구/패널변수_20261024).** 미국 패널(FSDS)은 본표만 담아 세율 · 내용연수 · 설비계수 칸의 같은 집단 띠가 서지 않았다.
`python 스크립트/sec_상세변수.py 짓기` 가 SEC `companyfacts.zip`(회사마다 비차원 사실 전부 — 본표 · 주석)에서 모델 칸과 1:1 인 변수 일곱을 짓는다 —
유효세율 · 유효세율_3년(196 대조 · [유추] — 법정 한계세율 대 실현 세율) · 상각률_기초순액(156 — 감가상각비 ÷ (기초 순액 + 당기 취득 ÷ 2), 엔진과 같은 밑) ·
평균내용연수(80g 대조 · [유추]) · 설비계수(7k1 · [유추] — 매출원가 전체 ÷ 유형자산 전체) · 매입채무회전일수(186) · 영업이익률_5년평균(213 재료 · [유추]).
`python 스크립트/bls_임금패널.py 짓기` 가 BLS QCEW 전국 연간 파일로 산업평균연봉(503 참고) · 산업임금증가율(504 · [유추])을 회사 SIC → NAICS 4자리(고용 가중 ·
대응표에 없는 SEC 군 코드는 앞 3자리 → 앞 2자리 군)로 붙인다. 산출은 공용 캐시 `기저율/US/상세변수/<변수>.csv`(열: CIK · 회계연도 · 값 · 분자 · 분모 · 단위 · 기준 ·
원천 · 기간끝 · 딱지 · 비고) · `목록.json`(정의 · 모델칸 · 해별 커버리지 · 갱신 상태). **FSDS 패널과는 기간 끝날 ±7일로 잇고 그 fy 를 쓴다** — 회계연도 표기로 이으면 1~3월 결산이
한 해 어긋난다. 본표 항목은 FSDS 값이 먼저, 감가상각비 · 매입채무는 순수 태그가 먼저. **값을 정하지 않는다** — 근거 범위 · 같은 집단 자리의 재료다.
갱신은 `sec_상세변수.py 이어받기`(판 183일 안 — EDGAR 분기 색인으로 판 뒤 연차 제출 회사만 회사별 API · 같은 zip 의 앞선 추출을 다시 써 덮어쓴 회사만 다시 추출) ·
판이 183일을 넘으면 `받기`(통째 1.4GB) · QCEW 는 `bls_임금패널.py 받기`(해마다 한 파일 · 9월 무렵 전해 확정). 커버리지(2014~2025 · 매출 ≥ 1,000만): 상각률 87% · 평균내용연수 74% ·
산업 임금 93% · 설비계수 51% · 유효세율 54%(세전 > 0 안 93%) · 매입채무 60%(매출원가 공시 안 92%) · 영업이익률 5년 68%(다섯 해 이력 안 84%).
2026-10-24 PN 이 셋을 더했다 — `무형상각률`(164 · 같음) · `영업이익률_연차`(213 재료 · [유추] · 2009~) · `bls_임금패널.py` 의 `산업고용증가율`(501 · [유추]) — 그리고
대상 회사 한 곳의 직원 수는 `sec_상세변수.py 직원수 --종목 X --raw _raw`(→ `_raw/직원수_10K.json`)로 잰다(위 「칸 ↔ 변수 대응」).

**상세변수는 패널 행의 `상세` 로 읽는다(2026-10-24 PM).** `기저율.패널읽기` 가 `{기저율}/<국가>/상세변수/<변수>.csv`(또는 `{기저율}/상세변수/`)를
회사 · 연도 행에 `상세` dict 로 붙이고, `지속성.변수계열` 은 설정에 없는 이름을 그 dict 에서 그대로 읽는다. 정의는 짓는 도구의 `목록.json` 한 벌이다 —
지속성 · 사후대조 · 변수카드가 정의를 다시 적지 않는다. 상세변수에 없고 본표 열로 같은 정의가 서는 변수는 본표로 잰다
(`매출원가율` = 매출원가 ÷ 매출액 · `재고회전일수_원가` = 재고자산 ÷ 매출원가 × 365 · `상각매출비율` = 감가상각비 ÷ 매출액). 국가마다 있는 변수가 다르다.

**칸 ↔ 변수 대응은 후보 차례다.** `지속성.보정대응[칸] = [(변수, 환산, 칸 단위, 딱지), …]` — 패널에 띠가 서는 첫 후보를 쓴다.
칸 단위 = 그 띠를 칸 값과 같은 잣대로 견줄 수 있나(분자 · 분모 · 시점 · 범위가 같은가). 거짓이면 띠는 그 변수 단위의 참고로만 남고 근거 범위로 내지 않는다.
자산군 내용연수(80g)는 자산군 이름으로 가른다(기계 · 설비 · 장치 · 공구 → 기계장치 내용연수 · 자산군이 하나면 평균 내용연수 · 그 밖은 정의가 다름).
1인당 급여 수준(503)은 **범위 환산 배수**(모델 첫 값 ÷ 그 회사 패널 값)를 곱해 옮긴다 — 배수를 못 구하면 그 후보를 건너뛴다.
영구 마진(213)은 5 · 10년 뒤 띠다(`보정앞날대응 213 = (5, 10)` — 평균 회귀의 끝점 · 2026-10-24 PN 개정, 종전 5년 뒤만). 후보는 `영업이익률_연차` → `영업이익률` —
`영업이익률_연차` 는 미국 상세변수(영업이익 ÷ 매출 · 본표 항목은 FSDS 먼저 · FSDS 행이 없는 2009~2013 은 companyfacts)로 기저율 패널(2014~)보다 앞의 해까지 담는다.
사후대조 층 1 설정에 `"원천": "상세변수"` 를 단 변수는 계열을 상세변수 계약 CSV 에서 그대로 읽는다(본표 행이 없는 해까지 — 그 해는 규모 집단이 서지 않는다). 유지 CAPEX ÷ 매출(851)은 감가상각비 ÷ 매출(상각 = 유지 가정 · [유추] · 칸 단위)이 먼저다.
**무형자산상각률(164)은 같은 정의의 띠를 쓴다(2026-10-24 PN 개정 — 종전 「패널에 무형 상각 열이 없어 유형 상각률을 정의가 다름으로만」).** 상세변수 `무형상각률` =
무형자산상각비 ÷ (기초 무형자산 순액 + 당기 무형 취득 ÷ 2) — 엔진 164 의 밑(투자.py `x20` — 13번 원천 18 · 78 · 81 행)과 같다. 국내는 일괄 CF 「무형자산상각비」 ·
「무형자산의 취득」 줄(회사 고유 항목코드도 이름으로)과 BS 무형자산(영업권 포함 한 줄 → 영업권 제외 순)에서 짓고 주석 XBRL(2023~)이 메우며, 미국은 companyfacts
`AmortizationOfIntangibleAssets` · `IntangibleAssetsNetExcludingGoodwill` · `PaymentsToAcquireIntangibleAssets` 로 짓는다. 취득 줄이 없으면 0(엔진도 81 행이 비면 0) — 비고에 적는다.
칸 대응은 `[("무형상각률", 같음), ("상각률", 정의가 다름)]` — 유형 상각률은 무형상각률이 없는 나라 · 회사에서만 참고로 남는다(칸부류 「무형상각」).
**미국 인원 증가율(501)은 산업 고용 증가율로 띠를 세운다 [유추 — 산업 고용].** 미국 공시에는 직원 수가 체계적으로 없다(dei 2%). `bls_임금패널.py` 가
QCEW 전국 연간 `oty_annual_avg_emplvl_pct_chg`(민간 · NAICS 4자리 · 없으면 3자리)를 회사 SIC → NAICS 후보의 고용 가중으로 붙인 `산업고용증가율` 이
501 의 둘째 후보다(국내 `인원증가율` 이 먼저). **10-K 본문 직원 수는 대상 회사 한 곳의 실적 범위로만 쓴다** — `python 스크립트/sec_상세변수.py 직원수 --종목 X --raw _raw` 가
연차 보고서(10-K · 20-F · 40-F)의 dei 직원 수 → 없으면 Human Capital 절의 「수 + employees」 · 「headcount was 수」 꼴로 `_raw/직원수_10K.json`(해마다 수 · 증가율 ·
실적 범위)을 내고, 변수 카드가 501 카드에 `회사실적`(범위 · 해 · 원천)으로 싣는다. 같은 집단 띠와 섞지 않는다.

**띠가 안 서면 까닭을 남긴다(빈칸 금지).** 후보가 모두 실패한 칸은 `띠없음 = ["변수 — 이 나라 패널에 없음 | 같은 집단 표본 부족 | 범위 환산 배수를 못 구함"]`.

**패널 결함 둘 — 고침(2026-10-24 PM).**
- `dart_일괄패널.py` — 일괄다운로드 2015~2018 항목코드 접두 `ifrs_` 를 `ifrs-full_` 로 읽는다(`코드정규화`). 고치기 전 상세_2015 매출원가 7곳 → 1,697곳.
- `sec_fsds_패널.py` — FSDS 회계연도 꼬리표(fy)를 기간 끝(period)으로 다시 단다. 기간 끝 날짜가 7일 이하면 앞 달로 굴린 해(52 · 53주 회계연도),
  회사마다 (fy − 그 해)의 최빈값을 관례로 더한다. 같은 회계연도가 두 해로 갈라지거나 겹치던 행이 하나로 선다.

## 통계 기법 규칙 — 입력 복원 · 문턱 대체 · 근거범위 (2026-10-21 신설)

기저율 · 이례 신호 규칙 위에 통계 · 머신러닝 기법 여덟을 더 얹는다. **블랙박스 예측은 들이지 않는다.** 엔진 · 워크북 산식은 한 글자도 바꾸지 않고,
기법이 하는 일은 셋뿐이다 — ① 공시가 안 준 입력을 되살린다(P · Q 지수 · 코호트 잔존) ② 고정 배수 · 사분위 같은 휴리스틱 문턱을 통계 판정으로
바꿔 **나란히** 적는다 ③ 거친 바퀴 손잡이의 근거범위를 낸다. 산출은 모두 가정 곁 `_raw/<이름>.json` 이고 가정 파일은 읽기만 한다.

- **기법은 후보 · 확률 · 근거범위만 낸다. 고르는 것은 사람이다.**
  구조 블록 시작연도 · 정점 영구화 금지 · 잔여 기간 길 · 판단 칸 값은 도구가 정하지 않는다. 도구의 `제안[]` 은 그 자리에 옮길 후보이고,
  옮겼으면 근거 칸에 도구 이름 · 딱지 · 확률을 적는다. **제안을 가정에 붓는 도구는 없다** — 붓는 순간 블랙박스다
- **기법 산출을 읽고 쓸지 적는 눈은 S 갈래다.**
  `기법검토.py` 가 기법마다 상태, 까닭, 제안이 닿는 가정 칸, 주의 표지를 `_raw/기법검토_재료.json` 에 묶는다. S 갈래(`.claude/갈래/S_기법검토.md`)가 그것을 읽어
  기법마다 「쓴다, 참고만, 해당 없음, 재료 부족(되돌림)」, 제안마다 「반영 권고, 미반영 권고, 사람이 정함」 을 `_raw/기법검토.json` 에 적는다.
  `기법검토.py --대조` 가 지어낸 숫자와 빠진 판정을 막는다. S 도 값을 정하지 않는다. 반영 권고가 가정에 닿았는지, 되돌린 재료가 채워졌는지는 자체검사 72(R-185)가 본다
- **기존 규칙은 그대로 돈다. 기법은 그 옆에 선다.**
  고정 배수 단절(⑱ `_현구조`) · 사분위 국면 · 글자 일치 짝(㊷) · 반올림 충돌(M-09) · 단일 유출률이 그대로 판정하고, 기법은 「둘 다 · 통계만 · 휴리스틱만」을
  적는다. 기법 산출이 없으면 키트는 2026-10-20 판과 똑같이 돈다 — 회귀 기준선이 움직이지 않는 까닭이다
- **표본이 모자라면 계산하지 않고 물러선다(폴백).**
  도구마다 최소 표본(변화점 5해 · 국면 2국면 6점 · 수축 동종 3 · 상태공간 최소 기간 · 계절추세 최소 분기 · 코호트 13번 실적 해)을 설정에 두고, 밑이면
  `폴백` 칸에 「기존 규칙 그대로」를 적고 신호는 「표본 부족」(참고) 하나다. **모자란 표본으로 낸 확률은 확률이 아니다**
- **확률이라고 부르는 것의 뜻을 적는다.**
  변화점의 「확률」은 블록 부트스트랩 안정도(잡음을 다시 뽑아도 그 자리에 서는 비율)이고 베이즈 사후확률이 아니다(거짓 양성을 거르지 못한다. 산출 `확률뜻` 과 화면이 이를 밝힌다) · 국면 확률은 HMM 평활 사후확률이다 ·
  수축 · 코호트의 구간은 근사 신용구간이다. 근거 칸 · 요약 글에 옮길 때 그 뜻을 바꿔 쓰지 않는다
- **사이클 회사의 국면 전환은 구조 단절이 아니다.**
  변화점이 이익률 · 증가율 지배이고 사이클 판정(`정상화.사이클판정`)이 섰으면 「국면 전환 — 사이클의 일부」로 달고 구조 블록 후보에서 뺀다. 저점은 다른 회사가 아니다.
  거친 바퀴 `_구조해` ⑥ 이 보는 것도 「구조 변화 후보」 뿐이다
- **거친 바퀴는 변화점만으로 과거 해를 빼지 않는다(2026-12-01).**
  변화점 후보(「구조 변화 후보」, 확률이 문턱 이상)가 서도 매출 증가율 근거 범위, 순위, 멈춤 문항은 종전 규칙(`관측.구조블록시작연도`, 사업결합, A2 구조 단절 후보,
  모름 배수)대로 선다. 고정 배수 자(한해배수, 누적배수)가 같은 해를 짚은 후보만 종전처럼 앞 구간을 뺀다. 변화점만 짚은 후보는 한 표 그 줄의 비고에
  「변화점 후보 … 자르면 근거 범위는 지금 A, 자른 뒤 B」 로 나란히 싣는다. 과거 창을 자르는 자리는 `관측.구조블록시작연도` 하나이고 사람이 적는다.
  까닭: 연 6~15점의 합성 자료에서 변화가 없는 독립 잡음의 3~6할, 완만한 추세의 대부분에 거짓 변화점이 서고, 부트스트랩 확률은 이를 거르지 못한다
  (이미 맞춘 구간 평균 둘레에서 잔차를 다시 뽑아 자기 확인이 된다). 관측이 10해 미만이면 변화점 산출과 화면이 「짧은 자료」 표지를 싣는다(문턱 10 은 판단값이다)
- **동종 사전은 정의가 다른 지표의 분포다 — 근거강도는 「유추」다.**
  수축은 동종의 기능별 탄력성(매출원가 · 판관비 · 연구개발비)을 노드 탄력성의 사전으로 쓴다. 정의가 같지 않으므로 사후 평균을 [계산]으로 올리지 않는다.
  동인진단은 수축 결과를 읽지 않는다(사전이 자기 자신을 다시 먹는 순환)
- **시장 규모는 병합하지 않는다.**
  진실발견은 반올림 · 시점 차이(단봉)와 분모 · 정의 충돌(양봉)을 가르고 단봉이면 신뢰도 가중 병합 후보를 낸다. 시장 규모 칸(설정 `병합금지_칸`)은 단봉이어도
  병합값을 내지 않는다 — 출처별로 나란히 둔다. 모순 장부 M-09 는 단봉이면 중요도를 낮추고 양봉 · 자릿수 의심이면 그대로 둔다
- **복원한 지수는 변동의 경로다. 절대 수준이 아니다.**
  상태공간의 물량 · 단가 지수는 첫 기간 = 100 이다. 단위당 가격 · 물리 물량을 만들지 않는다. 「P·Q 복원 가능」 판정은 매출이 한 줄인 구분을
  물량 지수 역산 칸으로 올릴 **후보**라는 뜻이고, 판정 칸(`매출구분판정.json` 구분[].판정)은 본선이 채운다
- **평가기준일(T) 뒤의 값은 모형에 넣지 않는다. 재무 관측의 끝은 재무기준일(F)이다.**
  계절추세 · 상태공간의 분기 매출(재무 관측)과 국면의 영업이익률 · 회전일수는 F 까지다(기준 분기 = F 의 분기 · 잔여 기간은 그 뒤 회계연도 끝까지).
  시장 관측(가격 · 지수 — 계절추세의 선행지표)은 **T 까지 끝난 분기**의 실제 값을 예측 경로에 쓴다(T 뒤 값은 쓰지 않는다 · 적합은 기준 분기까지).
  산출의 `입력.평가기준일` · `입력.재무기준일`(없으면 평가기준일) 가운데 하나라도 가정과 다르면 그 산출은 낡은 것이다
  (잔여기간 길 ④ 는 금액을 내지 않고 「다시 돌린다」를 적는다 · A2 원천_조립의 `기준일` 도 F 와 대 본다 — 잔여기간 · 거친바퀴)
- **독자가 읽는 글에는 기법 이름을 쓰지 않는다.**
  「PELT」 「HMM」 「칼만」 「sBG」 「스파이크-앤-슬랩」은 근거 칸 · 장부 · 멈춤 문항까지만이다. 요약 글에는 그 기법이 본 사실을 쓴다 —
  「같은 처지의 회사들이 실제로 간 범위」 「분기 계절과 추세로 본 하반기 매출 범위」 「신규 가입자의 초기 이탈을 가른 유출률」. 내부 기호 금지 조문과 같다

**도구와 자리** — 단계 번호는 집대성이다. 설정은 도구 곁 `스크립트/*설정.json` 이고 결과를 보기 전에 정한 값이다(바꾸면 개정 이력에 날짜와 까닭).

| 기법 | 도구 | 단계 | 무엇을 바꾸나 | 기존 규칙(폴백) | 읽는 곳 |
|---|---|---|---|---|---|
| 1 PELT 변화점 | `변화점.py` | 2(A3 뒤) | 구조 블록 시작연도 후보 · 단절 후보 | 고정 배수 · 부호 전환 | 정상화 표 ⑦ · 거친 바퀴 `_구조해` ⑥(변화점만으로는 빼지 않고 한 표 비고에 나란히 싣는다) |
| 2 HMM 국면 | `국면.py` | 2(A3 뒤) | 평가기준일 국면 확률 · 정점 영구화 금지 후보 · 저점 국면 불리한 끝 | 사이클 신호 · 이익률 사분위 | 정상화 표 ⑦ · 통계범위(A-178 · 182 · 186) |
| 3 경험적 베이즈 수축 | `수축.py` | E 뒤 | 탄력성 · 회전일수 · 비율의 사후 구간 | E 의 성격 사전 · 실적 범위 | 통계범위(A-7k4 · 판단칸) |
| 4 진실 발견 | `진실발견.py` | 2-1(B1 · B2 뒤) | 충돌의 단봉 · 양봉 판정 · 병합 후보 | 충돌 전부 사람이 읽음 | 모순 장부 M-09 |
| 5 개체 연결 | `개체연결.py` | F 뒤 | 라인 · 프로젝트 · 기집행 짝 후보(헝가리안) | 글자 일치 | 자체검사 ㊷ 목록 |
| 6 상태공간 P · Q | `상태공간.py` | 합류(2-1) | 숨은 물량 · 단가 지수 · 복원 판정 | ⑥ 증가율 경로 | 매출구분초안 `상태공간복원` · 통계범위 |
| 7 베이지안 코호트 | `코호트.py` | 3-1 앞 | 연도별 유효 유출률 경로 · 근거범위 | 단일 유출률(A-57(5+s)) | 통계범위(A-57(5+s)) |
| 8 구조 시계열 | `계절추세.py` | 예측기간 규칙의 잔여 기간 | 잔여 기간 금액 후보 · 다음 두 해 증가율 구간 | 길 ①~③ | 잔여기간 길 ④ · 통계범위 |
| 10 정보가치(2026-10-22) | `정보가치.py` | 3-1(거친 바퀴 뒤 · 멈춤 앞) | 한 표의 칸마다 `범위출처`(판단 칸은 동인 지도의 칸 범위출처)를 `축소가능사전.json` 에 대 보아 좁힐 갈래 · 예상 축소율 · 종류(줄어듦 · 줄어들지 않음 · 섞임)를 붙이고, 정보가치 = 최대변화 × (1 − 축소율)로 **조사 배분표**(갈래 예산을 먼저 쓸 칸)와 **축 후보**(조사해도 폭이 남는 무거운 칸)를 가른다 | 결정 3(상위 3 ∩ ±5% — 기울기만) | 멈춤 통지(조사 배분표를 문항 옆에) · 워밍 창 갈래의 `우선` · 자체검사 51 |
| 11 계수 사전(2026-10-23) | `계수사전.py` · `계수사전설정.json` | 3-1 앞(패널만 있으면 언제든) · 수축.py 의 폴백 | 두 패널(KR · US)의 본표 열만으로 **산업 2자리 × 연동 계수 사전**을 낸다 — 비용 반응 β1 · 하방 경직성 β2(판관비 · 매출원가 — Anderson · Banker · Janakiraman 2003 Model I: Δln 비용 = β0 + β1 Δln 매출 + β2 · D · Δln 매출, D = 매출 감소) · 증분 Sales-to-Capital(3해 창 Δ매출 ÷ Δ유형자산 — ㊹ 과 같은 자) · Net CapEx/매출 · CapEx/상각 · 잔존연수(순액 ÷ 상각) · 회전일수 반응 δ · 수익성 평균 회귀 λ(Huber). 회사 추정(점추정 · 표준오차)을 **Vasicek 수축 w = τ² ÷ (τ² + se²)** 로 당겨 적용값 · 구간 · w(회사 자료가 말한 몫)를 제안하고, 가정 칸 859 · 156(역수)을 산업 분포에 대 본다(꼬리 밖 경보 · 사분위 밖 참고). 산업 β2 가 유의하게 음수면 「하방 경직성」 참고 — 키트 E 식(대칭)은 하락 시나리오에서 비용을 실제보다 많이 깎는다(동인진단.탄력성이 `비대칭` 을 덧붙인다 — b · 구간은 종전 그대로). 회전일수가 한 값인데 산업의 호황 · 불황 중앙값이 다르면 「국면값」 참고. 회사가 5곳 미만인 산업은 전체(국가)로 올라간다 | 값을 정하지 않는다 · 파일이 없으면 종전 그대로(수축.py 는 동종 사전 → 패널 사전 → 기존 규칙 차례) | 근거 칸 · 거친 바퀴 범위 후보 · 자체검사 51. 실측(2026-10-23): US 풀 β1 0.28 · β2 −0.08(유의 · 판관비 — 미국 1979~98 문헌 0.55 · −0.19 보다 낮다 — 전 제출인 · 근사 판관비) · KR β2 +0.04(경직성 없음) · 잔존연수 중앙값 KR 12.5해 · US 4.0해(US 감가상각 태그가 상각 포함 — 근사) · λ KR −0.25 · US −0.22(반감 2.4 · 2.8해) |
| 12 결합 민감도(2026-10-23) | `결합민감도.py` | 3-1 거친 바퀴 뒤 · 7 민감도와 나란히 | 거친 바퀴 한 표의 **근거 범위 안에서 손잡이 전부를 라틴 하이퍼큐브로 함께** 흔들어 엔진을 수백 판 돌린다(대리 함수 대신 엔진 자체 — 무디스 「Deep-learning the cash flow model」 2020 의 질문을 우리 식으로). 주당가치 분위(5 · 25 · 50 · 75 · 95) · 기준 위치 · 비대칭, 표준화 회귀로 주효과 R² 와 **상호작용 · 비선형 몫(1 − R²)**, 손잡이별 몫, 상위 손잡이끼리의 곱항으로 **쌍 상호작용** 순위, 「하나씩 잰 폭의 합 ↔ 함께 흔든 폭」 비. 균등 추출은 확률 주장이 아니다(범위 안 어디든 같은 무게라는 가정) — 독자 글에 확률로 쓰지 않는다. `--참고폭` 은 근거 범위 없는 손잡이를 ±10% 참고 폭으로 더한다(참고 표시) | 값을 정하지 않는다 · 토네이도(하나씩)는 그대로 | 상호작용 몫 ≥ 20% · 쌍 상호작용 ≥ 주효과의 20%(둘을 같이 선언 — 시나리오 규칙의 driver 묶음) · 결합 하단 0 이하(참고) · 엔진 실패 비율 > 10%(경보) · 자체검사 51. 실측(설비동인형 예시 · 참고폭 39 손잡이 · 300판 · 49초): 주효과 R² 0.98 · 상호작용 2% · 가동률 × 수율 곱항이 주효과의 19% |
| 9 지속성(2026-10-22) | `지속성.py` | 3-1 앞(패널만 있으면 언제든) | 변수마다 되돌아가는 속도 — 같은 집단(KR · US 패널)의 연도 간 순위상관(1 · 3 · 5년) · AR(1) 반감 햇수 · 중앙값 아래 · 위 비대칭 · 10분위 수렴 · 연속 중위 초과 → 경로 형태(수렴형 · 느린수렴형 · 지속형)와 가정 칸 대조(수렴형 변수를 다섯 열에 한 값으로 · 수준 변수를 크게 옮김) | 곧은 선(놓치기 쉬운 다섯 둘째) | 자체검사 51 · 근거 칸(거친 바퀴 한 표에는 안 실린다 — 범위가 아니라 형태) |

- **민감도는 기울기고 정보가치는 기울기 × 줄어드는 몫이다(2026-10-22).** 같은 ±8% 라도 주석을 안 읽어 넓은 유지율은 A3 를 더 돌리면 좁아지고(조사로 줄어드는
  불확실성 — 갈래 예산), 아무도 모르는 판매단가는 어떤 갈래도 못 좁힌다(줄어들지 않는 불확실성 — 시나리오 축). 결정 3 은 둘을 같은 줄에 올린다. 그래서 거친 바퀴
  뒤 · 멈춤 앞에 `python 스크립트/정보가치.py 가정.json` 을 돌려 **조사 배분표를 문항 옆에 싣는다** — 「문항」은 사람이 고르고 「조사」는 갈래가 좁힌다.
  **문항인데 축소율 0.5 이하(조사로 절반 넘게 준다)면 경보** — 묻기 전에 그 갈래를 먼저 돌리고 좁힌 범위로 다시 재어 문항 여부를 정한다(집대성 3-1 「세울 수 있으면
  재료로 세운 뒤 다시 돕니다」의 집행기). **줄어들지 않는 칸이 driver · 딸린행에 없으면 참고** — 축으로 담거나 고정한 까닭을 적는다. 축소율은 실측이 아니라 사전의
  정한 값이다(Hubbard 의 「첫 소량의 불확실성 감소가 가장 큰 효용」을 갈래 상한 · 범위출처 성격으로 옮겼다) — 회차가 쌓이면 조사 전 · 후 폭을 개정이력에 적고 고친다.
  사전에 없는 범위출처는 축소율 1.0(안 줄어듦)으로 두고 「사전에 없는 범위출처」 참고로 올린다 — 사전을 키울 자리다. 값 · 순위 · 문항을 바꾸지 않는다
- **지속성은 형태의 자다 — 값이 아니다(2026-10-22).** 실측(KR 2,681곳 · US 8,149곳 · 11년): 매출 성장률의 1년 순위상관 0.09(KR) · 0.20(US), 영업이익률 수준
  0.72 · 0.84, 자산회전율 0.89 · 0.88, 이익률 **변화**는 −0.11 · −0.08 — 수준은 남고 변화는 한 해에 사라진다(Nissim · Penman). 중앙값 아래 이익률이 위보다 빨리
  돌아온다(KR 0.65 대 0.87 · US 0.43 대 0.89 — Fama · French). 그래서 판매량 증가율 · 단가 변동률을 다섯 열에 한 값으로 두면 「같은 집단에서 올해 값이 내년을
  거의 못 알려 주는 변수를 고정한 것」이고(참고 — 패널 25~75% 띠 밖이면 경보), 원가 줄 비율을 첫 열에서 끝 열로 3%p 넘게 옮기면 「변화가 지속된다는 가정」(참고)이다.
  한 값이 0 이면 신호를 내지 않는다(「비워 둔 것이 아니라 고른 값」). 문턱은 `지속성설정.json`(결과 전에 정했다). 판매단가 변동률 · 회전일수는 패널에 같은 정의가 없어
  매출 성장률 · 자산회전율로 **근사**하고 딱지가 「유추」다

- **의존은 한 방향이다.** 기법 도구는 갈래 산출(A3 `동인원천` · E `동인진단` · F `투자능력` · B1 · B2 · 표현실현)을 읽고, 기존 도구는 기법 산출을
  **있을 때만** 읽는다. 기법 도구끼리는 표현실현 → 상태공간 · 계절추세 하나뿐이다(같은 분기 매출 · 대장 · 환율 캐시)
- **신호 · 제안은 한 꼴이다.** 신호는 기저율 절의 꼴 그대로(`신호파일.목록` 에 여덟이 다 있다 — 자체검사 51 · 모순 장부 M-10 이 읽는다).
  제안은 `{"자리", "값", "근거범위", "딱지", "확신", "글"}` — 거친 바퀴 `통계범위` 가 자리 글의 `A-<번호>` · `판단칸 <번호>` 를 읽어 한 표 ④-0 「통계 제안」으로 싣는다
- **결과는 5단계에서 다시 돈다.** 엔진 값을 읽는 기법(코호트 · 계절추세의 엔진 대조)은 확정 가정으로 다시 돌린다 — 멈춤 때 잠정 가정의 산출이 남지 않게

**같은 집단 80% 띠와 사후대조 보정(2026-10-23 밤 W8).** 근거 범위의 넓고 좁음을 백테스트로 맞춘다 — 값은 바꾸지 않는다.
- 띠는 한 함수다: `사후대조.띠짓기(넓은, 변수, k, 기설, 대상)` — 사후대조 층 1 이 포함률을 잰 것과 **같은 관측(관측짓기) · 같은 정의**로
  기저율 띠(같은 집단의 k년 뒤 값 분포)와 지속성 띠(같은 집단 · 같은 10분위의 k년 뒤 값 — 수준은 지금 값 + 변화량 분위)를 세운다.
  집단은 산업 2자리 → 규모 → 전체(관측 30 미만이면 물러선다) · 대상 자신의 관측은 뺀다 · 정의상 그 아래가 없는 변수(비율 0 · 성장 −1)는 아래 끝을 자른다.
- 보정은 **보정표가 있을 때만**: `사후대조.보정표읽기(국가, 패널자리)` 가 「있음 · 없음 · 낡음 · 깨짐」을 낸다. 낡음(보정표 패널 판 ≠ 지금 패널)이면 쓰지 않고
  「보정표 낡음」 참고 신호. `사후대조.보정띠` 가 **띠를 세운 집단부터 그보다 넓은 집단으로** 보정계수 q 를 찾고(물러섬비중 ≥ 0.5 줄은 건너뜀),
  가운데는 두고 양 끝만 `가운데 ± q × (끝 − 가운데)` 로 옮긴다. 보정 전 · 보정 뒤를 함께 남긴다.
- 지속성.py — 가정 칸 가운데 대응하는 칸(매출 증가율 30 · 38 · 46 · 54 · 62 · 70 · 판매단가 [유추] · 원가 줄 비율 [유추 — 영업이익률 단위] ·
  178 매출채권비율 × 365 · 182 재고비율 [유추] · 851 CAPEX비율 [유추 — 유지분만] · 156 · 164 상각률 [유추 — 기말 기준] — 164 는 2026-10-24 PN 부터 `무형상각률`(같음 · 위 「칸 ↔ 변수 대응」))에 `칸.띠[]`(1 · 2년 뒤)를 붙이고,
  칸 단위로 옮길 수 있는 칸(30 꼴 · 178 · 156 · 164)은 제안 `「A-n(같은 집단 80% 띠 — 변수)」` 에 `근거범위`({1년 뒤 · 2년 뒤} — 보정 뒤, 없으면 보정 전) ·
  `근거범위_보정전` · `보정` 을 싣는다. **지속성.json 은 거친 바퀴 근거 범위 차례(`통계제안파일`)에 들지 않는다** — 근거 범위 · 순위는 그대로다.
- 기저율.py — 비율 자리(178 · 182 · 851 · 156)의 집단별 `보정`(1 · 2년 뒤 q · 보정 전 · 보정 뒤 10~90% 띠)과, 꼬리 판정을 q 로 옮긴 분포에서
  (값 v → 중앙값 + (v − 중앙값) ÷ q 의 백분위 · 첫 열 1년 뒤 · 끝 열 2년 뒤) 잰다(`백분위_보정전` · `보정q` 를 남긴다). CAGR 분위표(3 · 5년 창)는 보정표의
  앞날(1 · 2년)과 달라 옮기지 않는다.
- 거친바퀴.py — 한 표 줄마다 `같은집단띠`(1년 뒤 · 지속성 띠 먼저) 와 비고 「같은 집단 80% 띠(… n …) a~b → 사후대조 보정 c~d(q … · 집단)」.
  칸 단위가 다른 칸은 「[유추] <변수> 단위」를 붙인다. 참고일 뿐 범위 · 순위 · 문항을 바꾸지 않는다.

**보정 방식과 정직 평가(2026-10-24 W9).** 보정표는 방식 넷의 계수를 함께 담는다 — 대칭(`보정계수_전체` — 가운데에서 두 끝까지 같은 배수) · 꼬리별
(`보정계수_꼬리`{아래 · 위} — 위 끝 · 아래 끝을 각각 꼬리 10% 에 맞춘 배수) × 전체 창 · 최근 창(`보정계수_최근` — 마지막 기준 해 5). 어느 방식을 다음 회차가
읽는지는 `사후대조설정.json` 의 `보정.채택`(보정표 머리 「채택」 에 옮겨 적힌다)이 정하고, `사후대조.보정찾기` 가 그 방식대로(2026-10-24 개정 — 정직 판정을 통과한 띠만, 아래 PM 문단) `{보정계수(대칭) · 아래 · 위 · 방식}` 을
낸다(최근 창 → 전체 창 · 꼬리 값 없는 옛 보정표는 대칭). `보정적용` 은 아래 끝에 q아래, 위 끝에 q위를 쓴다. **방식은 정직 평가로 고른다** — 기준 해 T 의 판을
결과가 T 까지 끝난 기준 해(T − k 이하)로만 맞춘 보정으로 잰다(rolling origin · 보정표 `정직평가` · 줄마다 `정직` · `정직q[T]`). 2026-10-24 채택은
**대칭 · 최근 창** — 미국 세 가족과 국내 산업 2자리 가족에서 목표와의 거리 · 꼬리 오차가 가장 작고, 꼬리별은 표본 밖에서 꼬리 비대칭이 옮겨 가 무너지는 자리가
있었다(연구/축적백테스트_20261023/24_W9_보정고도화.md). 채택을 바꾸면 설정의 개정이력에 수치 근거를 적는다. 거래 상위 종목만 모은 유니버스의 포함률은
선택 효과가 있어 띠 검증의 증거로 쓰지 않는다(위 꼬리가 방식 · 기준 해와 무관하게 15% 안팎).

**정직 평가를 통과한 띠만 보정한다(P1 성공 기준 ②).** 층 1 이 채택 방식(대칭 · 최근 창)의 rolling origin 정직 평가를 (변수 · 앞날 · 띠)마다
`정직판정` 으로 보정표에 적는다 — 가족 「전체」 포함률 77~83% · 위 · 아래 꼬리 각 7~13%(설정 `보정.받아들임`). `보정찾기` 는 통과하지 못했거나
정직 평가가 서지 않은 (변수 · k · 띠)에 보정을 돌려주지 않는다 — 띠는 보정 전 그대로 · 「보정 없음」. 앞날은 변수마다 덮을 수 있다(`앞날: [1, 2, 5]`).
**정직 평가는 평가할 수 있는 기준 해가 k 해 넘게 이어져야 선다**(2026-10-24 PN 개정 — 종전 「기준 해가 2k 해 넘게」). 기준 해 T 의 보정은 결과가 T 까지 끝난
기준 해 T − k 이하의 평가 줄로만 짓는다 — 첫 평가 해 = 첫 기준 해 + k, 첫 정직 해 = 첫 평가 해 + k. 그래서 k = 5 는 연속 관측 16해, k = 10 은 26해가 있어야 한 해라도 선다.
- 미국 213 — `영업이익률_연차`(2009~2025 · 17해)로 k = 5 정직 평가가 섰다(기준 해 2018~2021 · 지속성 띠 80.5% · 위 12.3% · 아래 7.3% — 받아들임 안 → 보정).
  기저율 띠는 87.7%(넓음 — 문턱 밖 · 보정 없음). k = 10 은 평가 해가 없다 → **보정 없음 — 패널 짧음**(띠는 선다 · 그 폭은 백테스트로 맞추지 않은 폭).
- 국내 213 — 패널 2015~2025(11해). k = 5 는 평가 해 2020 하나(참고)이고 정직 해는 0 → **보정 없음 — 패널 짧음**. 첫 정직 해는 기준 해 2025(결과 2030 사업보고서 — 2031년 봄).
  k = 10 은 기준 해 2015 한 해로 띠만 선다. 주석 변수(2023~)도 같은 까닭으로 아직 서지 않는다.
- 근거 표 문장: 정직 평가가 서지 않은 띠는 「보정 없음 — 패널 짧음」 으로 적는다(「보정 없음」 의 까닭을 이름으로).

워크북(W9) — 17번 시트가 「보정 뒤」 띠를 실을 때, 꼬리별을 켜면 위 · 아래 끝의 배수가 다를 수 있다 — 표시는 `사후대조.q글`(「q 아래 a · 위 b」). 지금 채택(대칭)에서는 하나다. / 독자 글에는 방식 이름을 쓰지 않는다 — 「지난 11년 백테스트로 넓고 좁음을 맞춘 띠」.

워크북이 읽을 키(W8):

| 자리 | 키 | 뜻 |
|---|---|---|
| `_raw/지속성.json` | `칸[번호].띠[k].지속성.보정전` · `.보정뒤` · `.보정.보정계수` · `.띠집단` · `.n` | 칸 단위(환산 뒤) 80% 띠 — 「같은 업종 상장사 가운데 1년 뒤 10~90% 자리」 · 백테스트로 맞춘 폭 |
| 같은 파일 | `제안[자리 「A-n(같은 집단 80% 띠 …)」].근거범위` · `근거범위_보정전` | 1 · 2년 뒤 범위(보정 뒤 · 없으면 보정 전) |
| `_raw/기저율.json` | `비율자리[번호].집단별[].보정["1년 뒤"]` · `자리[].백분위` · `백분위_보정전` · `보정q` | 비율 칸의 같은 집단 자리(보정 전 → 뒤) |
| `_raw/거친바퀴.json` | `표[].같은집단띠` | 한 표 줄의 참고 띠 |
| 공통 | `보정.상태` | 있음 · 없음 · 낡음 — 「보정 없음」 이면 보정 전 띠만 쓰고 그 사실을 적는다 |

독자 글에는 기법 이름을 쓰지 않는다 — 「같은 업종 상장사 가운데 자리 · 지난 11년 백테스트로 넓고 좁음을 맞춘 띠」.

**회차 결함 범용 수정(2026-10-24 W10).**
- **변화점 회전율 단위 맞춤** — 매출(관측 시계열)과 유형자산 순장부(A3)의 금액 단위가 다르면 회전율이 10^3 · 10^6 배로 찍혔다. 해들의 가운데 값이 [0.01, 100] 에 들도록
  1,000 단위로 맞추고, 맞춘 뒤에도 (0, 100] 밖인 해는 회전율에서 뺀다. 무엇을 맞추고 뺐는지는 출처 글에 남는다.
- **지속성 칸부류** — 회전일수 셋을 칸마다 가른다: 178 매출채권 회전일수 → 매출채권비율(부류 「회전수준」) · 182 재고자산 회전일수 → 재고비율(새 부류 「재고회전」 —
  엔진은 원가 기준이라 근사) · 186 매입채무 회전일수 → 대응 없음(2026-10-24 개정 — PM: 상세변수 `매입채무회전일수` 가 서면 그것으로)(패널에 같은 정의의 변수가 없다 — 다른 변수의 움직임을 그 칸에 찍지 않는다).
- **조항대조 — 법령 꼴 항목** — 재무약정 블록 항목이 출처가 법령 · 시행령 · 고시 · 보도자료 · 규제(원문접수 없음)면 「원문인용 없음」 경보가 아니라 「법령 꼴 항목이
  재무약정 블록에」 참고 — D 갈래가 법령 블록으로 옮긴다.
- **A3 유형 판정 폴백** — 유형 낱말 점수가 모두 0 이면(사업의 내용 구간을 못 찾았을 수 있다) 경보를 남기고(`유형판정().경보`) 재무 지문으로만 후보를 낸다:
  유형자산 ÷ 매출 ≥ 0.4 → 설비 집약 제조(후보). 「서비스(인력)」 폴백은 유형자산 ÷ 매출 < 0.4 일 때만(설비가 매출의 80% 인 회사의 인건비 비중은 이익 연동 성과급으로도 오른다).

**실행기 — 단계 표 한 곳(2026-10-23 밤).** 신호 · 통계 도구의 목록과 실행 차례는 `스크립트/신호단계.json` 한 파일이다.
`신호파일.목록`(자체검사 51 · 모순장부 M-10 · 거친바퀴 기저율 자리 · 닫힘검사)도 이 파일에서 나온다 — 새 도구는 이 파일에 한 줄(산출 · 도구글 · 명령 ·
단계 · 차례 · 재료)을 넣으면 목록과 실행기에 함께 든다. 돌리는 것은 `python 스크립트/신호돌리기.py 가정.json [--거친바퀴] [--받기]` 하나다 —
앞(관측 · 시계열 · 구조 · 패널) → [거친 바퀴] → 뒤(정보가치 · 결합민감도 · 닫힘검사) → 끝(변수카드). 재료(공용 패널 · `_raw` 파일)가
없으면 건너뛰고 까닭을 `_raw/신호돌리기.json` 에 적는다. 네트워크 도구(주석태그 · kam추출 · 관세청수출입)는 `--받기` 일 때만이고, 가정 밖 인자가
필요한 도구(관세청수출입 `--hs`)는 실행기가 인자를 짓지 않는다. **거친 바퀴는 앞 단계 산출이 있어야 통계범위 · 기저율 자리를 싣는다** — 회차 구동은
2-2(동인 지도 v0) 뒤 · 3-1(거친 바퀴) 앞에서 `--단계 앞`, 3-1 뒤에서 `--단계 뒤`, 7-1(워크북 요약) 앞에서 `--단계 끝` 을 부른다(또는 한 번에 `--거친바퀴`).
「끝」 단계에는 변수카드 앞에 **DCF 적합성**(`DCF적합성.py` · 차례 395 — 2026-10-25)이 돈다. 규칙은 「대안 평가 규칙」 절의 DCF 적합성 조문이다.
그 뒤 차례 396 · 397 에 **도착점가드** · **확률가중**(2026-10-25 Y3)이 돈다. 재료 꼴 「가정:<점 경로>」 가 이때 생겼다 — 가정 파일의 그 칸이 참일 때만 돌고(지금은 `도착점.켜기`),
아니면 「해당 없음」 으로 건너뛴다. 규칙은 「기저율 · 이례 신호 규칙」 절의 도착점가드 불릿과 주당가치 규칙의 확률 가중 불릿이다.

**기본값 개정(2026-10-23 밤 · 연구/레터워크북_최적화_20261023/03 4절).** 판정 꼴 · 표본 · 척도의 결함을 고친 것이지 결과를 맞춘 것이 아니다.
- 원형판정 — 특이도 가중(근거점수 = Σ ln 우도비 · 원형 안 0.95 · p = 같은 집단에서 그 범위의 흔함) · 지문 = 최근 3해(사이클 5해) 중앙값 ·
  매출원가 0 이면 원가 분모 변수 뺌 · 본 변수 셋 미만 제외 · 근거 강도 등급(강함 > 3 · 보통 > 1 · 약함 > 0 · 없음). 「맞는 원형 없음」 은 라이브러리 밖 유형이라는 뜻이다 — 원형을 억지로 고르지 않는다
- 계수사전 — τ² = (1.4826 · MAD)² − 중앙값 se² · 하한 0.1 × 강건분산 · 회사 se 하한 = 산업 se 10분위
- 결합민감도 — WACC · g 를 근거 범위로(대안 사양 · 물가 ~ 영구 Rf — **2026-10-24 개정: g 는 0~2%**, 아래 「영구성장률 근거 범위」 문단) · 참고폭 배율 ±10% · 가산 ±1%p · 참고폭 분포는 따로(`참고폭분포`) ·
  판 수 max(300, 25 × 손잡이) · 쌍 신호 = 주효과 대비 20% ∧ 곱항 분산 몫 1% ∧ 주효과 분산 몫 5%
- 정보가치 — 사전 패턴 여섯 · 세부 출처가 사전 밖이면 일반 출처로
- 기저율 · 조합이례도 — 경보는 두 창 모두 · 비교 집단 둘 이상(한 창 · 한 집단은 참고) · 같은 뿌리는 한 줄(시나리오 · 해를 묶는다)
- 계절추세 — 추세 기본 반국소(감쇠) · 국면 정점 확률 ≥ 정점문턱이면 Y+1 · Y+2 제안 생략

**영구성장률 근거 범위 = 0~2%(2026-10-24 결정).** 결합 민감도의 g 손잡이는 `결합민감도.g범위 = (0.0, 0.02)` 이고, 위 끝은 영구기간 무위험이자율(g ≤ Rf) ·
영구기간 WACC − 1%p(엔진이 g ≥ WACC 를 막는다) 아래로 내린다. 지금 g 가 범위 밖이면 범위는 그대로 두고 알림 — 가정은 바꾸지 않는다.
종전(10-23 밤 W2)의 [물가 · 지금 · 시나리오 g 의 최저, 영구 Rf] 는 폐기.

## 무위험이자율 입력 규칙

- **무위험이자율 = 표시통화 10년 국채 수익률 − 그 나라 국가 부도 스프레드.** (2026-10-17 S7-01 — 결정 154 · 참조 모형과 같게)
  국채 수익률에는 그 나라의 부도 위험이 들어 있다. 다모다란 성숙시장 ERP 자체가 「부도 스프레드를 뺀 달러 무위험이자율」 위에서
  계산된 값이고(ctryprem 상단 설명 — 미국 Aa1 도 뺀다), 국가위험은 MRP 의 둘째 줄(국가위험프리미엄)로 따로 든다(4절).
  **국채를 그대로 Rf 로 두고 국가 위험이 든 MRP 를 곱하면 국가 부도위험을 두 번 센다.** 실측(하이닉스 참조 모형): 국고채 4.07% 를
  그대로 두면 Ke · WACC 가 +0.39%p, 기준 주당가치 −1.85%. 부도 스프레드가 큰 통화일수록 크다(인도 1.75% · 베트남 2.40% — 같은 판).
    · 부도 스프레드는 **다모다란 ctryprem 같은 판 · 같은 국가 행의 「Rating-based Default Spread」** 다(Aaa 나라는 0).
      성숙시장 ERP · 국가위험프리미엄과 **같은 판**에서 읽는다 — 판이 섞이면 짝이 어긋난다
    · 가정에는 `구조.할인.무위험이자율 = 부도스프레드차감` 으로 두고 `WACC.<구간>.국채수익률` · `부도스프레드` 를 따로 넣는다
      (3번 101 · 102 → 7 = 101 − 102). **템플릿의 기본이 이 갈래다.** `market_data.py --가정제안` 이 넷(국채수익률 · 부도스프레드 ·
      성숙시장프리미엄 · 국가위험프리미엄)과 근거(101 ~ 104)를 낸다
    · 「직접」 갈래는 **차감한 값을 손으로 넣을 때만** 쓰고 근거(7)에 차감했다고 적는다. 국채 그대로 + 국가위험이 든 MRP 면
      자체검사 ⑲-⑥ 이 경보한다
    · **영구성장률의 상한(g ≤ Rf)도 이 차감 뒤 값**이다 — ⑲-⑧ 이 본다
- 만기: 10년물로 고정한다
- 시점: 평가기준일 당일 종가. 휴장일이면 직전 영업일 종가를 쓰고
        실제 어느 날짜 값인지 명시한다
        (평가기준일 = T — 분석일이다. 재무기준일(최근 공시 분기말)로 받지 않는다 · `market_data.py --가정 가정.json` 이 T 를 푼다)
- 통화: 대상회사 재무제표 표시통화를 따른다
    한국 기업(원화)  → 국고채 10년
    미국 기업(달러)  → 미국 국채 10년
    일본 기업(엔)    → 일본 국채 10년
    그 외            → 해당국 자국통화 표시 10년 국채
- 출처: 국내는 금융투자협회 채권정보센터 시가평가 수익률,
        미국은 미 재무부 Daily Treasury Par Yield Curve 의 10 Yr 열,
        그 외는 해당국 재무부·중앙은행 공표 수익률 곡선
- **원화 · 달러가 아닌 표시통화도 같은 도구로 간다(S7-12).** `market_data.py --country {ISO 두 글자 또는 다모다란 국가 이름}` —
  ERP · 부도 스프레드 · CRP 는 같은 ctryprem 국가 행에서 읽고, 국채는 ① `--국채수익률`(+ `--국채출처` — 그 나라 공표 값을 사람이
  출처와 함께 준다) 또는 ② `--기대물가 현지,미국`(다모다란 대체식: 미 국채 10년 × (1 + 현지 기대물가) ÷ (1 + 미국 기대물가) − 1 —
  확인상태 「참고」)로 낸다. 둘 다 없으면 「확인 불가」 — 비슷한 나라의 값으로 메우지 않는다. **대체식 값에서는 현지 부도 스프레드를 빼지 않는다** — 달러 무위험이자율을
  물가 차로 옮긴 값이라 그 자체가 현지 통화의 무위험이자율이다(현지 국채를 거치지 않아 현지 부도 위험이 들어 있지 않다. 빼면 두 번 뺀다).
  도구는 이때 Rf 차감 칸(부도스프레드)을 0 으로 제안하고, 국가 행의 부도 스프레드는 타인자본비용의 스프레드 칸에만 얹는다
- 네이버페이 증권 시장지표를 무위험이자율에 쓰지 않는다 —
  미국 국채 일별 시세표가 비어 있어 값이 안 온다.
  `/무위험이자율` 명령어와 이 절은 같은 출처를 가리켜야 한다
- **한 값에 출처를 둘 두지 않는다.** 탐색용과 확정용을 갈라 두면
  두 값이 모델 안에 같이 남는다. 국고채와 회사채를 같은 곳에서 받아야
  스프레드를 뺄 때 출처가 어긋나지 않는다
- 기록: 확정한 값을 워크북 `3. WACC_working` 시트
        무위험이자율 행에 값·출처·기준일·확인상태 네 칸을 채워 넣는다

**KR · US 밖 나라의 공표 10년 국채(2026-10-24 W13 · 대만).** `market_data.py --country <ISO> --국채수익률 값 --국채출처 "…" --국채기준일 날짜` —
그 나라 공식 기관의 평가기준일 값을 사람이 출처(기관 · 자료 이름 · 주소)와 함께 준다. 대만은 **證券櫃檯買賣中心(TPEx) 「公債殖利率曲線」 일별 파일의
「含息殖利率曲線」 10년 지표채 수익률**(等殖成交系統 거래량 가중평균 — `https://www.tpex.org.tw/storage/bond_zone/tradeinfo/govbond/<YYYY>/<YYYYMM>/Curve.<YYYYMMDD>-C.xls`,
목록 `zh-tw/bond/info/statistics-gb/day/yield.html`)이다. 그날 거래가 없으면 TPEx 가 앞 값을 이어 적는다(파일 주석) — 근거 칸에 그대로 적는다.
비슷한 나라 값 · 시장 정보 사이트 값으로 메우지 않는다(교차 확인만). 국가 부도스프레드 · 성숙시장 · CRP · 세율은 종전대로 다모다란 같은 판 같은 국가 행.

## 시장위험프리미엄 입력 규칙

- **시장위험프리미엄 = 성숙시장 ERP + 국가위험프리미엄(CRP) — 두 줄로 적는다**(결정 154 · 2026-10-17 S7-01).
  성숙시장 ERP 는 ctryprem 「ERPs by country」 상단(「Enter the current risk premium for a mature equity market」 — 부도 스프레드를 뺀
  달러 무위험이자율 위의 S&P 500 내재 ERP), CRP 는 같은 판 표시통화 국가 행의 「Country Risk Premium」(= 부도 스프레드 × 주식/채권
  변동성 배수). 3번 103 · 104 → 8 = 103 + 104. **국가 행의 「Total Equity Risk Premium」 은 그 합이라 대조용이다** — Total 을 MRP 로
  옛 키(`ERP`)에 넣었으면 Rf 는 반드시 국채 − 부도 스프레드여야 한다(3절). 국채 그대로면 ⑲-⑥ 경보
- **사업 지역 가중 CRP 는 대안 사양이다.** 다모다란은 국가위험을 본사 소재지가 아니라 매출 · 생산 노출로 잰다 — 해외 매출 비중이 큰
  회사는 3번 표 T6(`구조.할인.사업지역` · `WACC.지역가중[]`)에 지역별 비중 × 그 나라 Total ERP 를 적어 **병기**한다(값에 쓰지 않는다 —
  바꾸려면 사람의 지시). 비중의 출처(부문 주석 · 지역별 매출)를 근거에 적는다
- **사이클 회사의 할인율을 시나리오와 섞지 않는다**(다모다란 — 거시 중립). 베타 · ERP · Rf 는 세 시나리오에 같다 — 비관을
  할인율로 한 번 더 깎으면 현금흐름 쪽 비관과 이중이다. 엔진 구조가 그렇게 돼 있다(WACC 블록에 시나리오 차원이 없다)
- 추정 방법: 내재 ERP만 쓴다. 역사적 ERP는 모델에 넣지 않는다
- 출처: 다모다란 공표 파일. **주소를 박지 말고 자료 페이지에서 링크를 찾는다**
    자료 페이지  pages.stern.nyu.edu/~adamodar/New_Home_Page/datacurrent.html
    미국·국가별  그 페이지에서 ctryprem.xlsx 링크 — 미국 행을 쓰고,
                같은 시트 상단의 미국 ERP 명시값과 대조해 컬럼을 확정한다
  ERPbymonth.xlsx 는 쓰지 않는다 — 2018년 5월에서 갱신이 멈췄고
  자료 페이지에 링크도 없다. 죽은 파일이다
  파일 이름은 안정적이나 하위 경로는 파일마다 다르고 바뀐다.
  링크가 안 보이면 비슷한 파일로 대신하지 말고 멈춘다.
  날짜가 붙은 이름은 그 시점의 보관본이고 **날짜 없는 이름이 현행판**이다
- 판 선택: 날짜판(ctrypremJuly26 같은 것)이 평가기준일(T)에 더 맞으면 그 판을 쓰고
           어느 판을 왜 골랐는지 적는다
- 컬럼 선택: 여러 ERP 변형이 실려 있다. 임의로 고르지 말고
             다모다란이 공표한 값과 대조되는 컬럼을 확인한 뒤 채택하고,
             어느 컬럼을 왜 골랐는지 비고에 적는다
- 국가 기준: 대상회사 재무제표 표시통화를 따른다
    원화 → Korea 행, 달러 → United States 행, 그 밖 → 그 나라 행(`--country`)
- 국가위험프리미엄은 MRP 의 둘째 줄로 베타를 곱한다(Ke = Rf + βL × (성숙 + CRP)).
  자기자본비용 식에 β 밖으로 따로 더하지 않는다
- 국가별 표는 갱신 주기가 길다. 파일 갱신 기준일과 평가기준일이
  다르면 값을 쓰되 차이를 비고에 적는다
- 기록: 워크북 `3. WACC_working` 시트 성숙시장 위험프리미엄(103) · 국가위험프리미엄(104) 행에
        값·출처·기준일·확인상태를 채운다. 국채 수익률(101) · 국가 부도스프레드(102)도 같은 판 · 같은 행이라고 적는다

## 시장데이터 캐시 규칙

- **평가기준일과 국가가 정해지면 안 바뀌는 값은 한 번만 받는다.**
  무위험이자율, 시장위험프리미엄, 국가위험프리미엄, 등급별 부도 스프레드 전 등급이 그것이다.
  **국가 행은 넷을 따로 담는다**(2026-10-17 S7-01 — 캐시판 2026-10-17) — 국가 부도스프레드 · 성숙시장 위험프리미엄 · 국가위험프리미엄(CRP) ·
  Total ERP(대조) + 차감 무위험이자율 · 국가 한계세율(다모다란 Country Tax Rates). 옛 꼴 캐시는 받아 둔 판 파일에서 넷을 채운다
- 저장 자리: `_raw/시장데이터_{국가}_{평가기준일}.json` 한 파일.
  값마다 값·출처·기준일·확인상태 네 칸을 같이 담고, 기준일과 조회일이 다르면 둘 다 적는다
  평가기준일은 T 다 — 재무기준일과 다르면 캐시 이름도 T 로 선다(F 로 받은 옛 캐시를 T 회차가 쓰지 않는다)
- **파일이 있으면 다시 받지 않는다.** 다시 받는 것은 사람이 `--refresh` 를 지시했을 때뿐이다
- 한국은 금융투자협회 한 표에서 국고채와 회사채 전 등급을 한 번에 받고,
  미국은 미 재무부 수익률 곡선과 다모다란 등급별 스프레드 표를 받는다.
  등급 하나씩 따로 받지 않는다 — 등급마다 왕복이 생기고 조회일이 갈라진다
- 미국은 스프레드 표를 스프레드대로 저장한다 — `타인자본비용 = 무위험이자율 + 스프레드` 구조가 캐시에서도 유지된다.
  한국은 같은 표의 국고채·회사채 수익률을 그대로 저장한다 — 같은 조회일 한 표라 차감이 곧 스프레드다
- 유사기업 재료(시세·재무 원본)와 해외 종목코드 해석 결과도 같은 원리로 `_raw/peers/` 에 캐시한다
- 구현: `스크립트/market_data.py`. 같은 평가기준일이면 네트워크를 타지 않는다

### 공용 캐시 — 종목이 바뀌어도 다시 받지 않는다

- **「작업 폴더 밖을 만들지 않는다」 규칙의 예외를 여기 하나 둔다.**
  **평가기준일과 국가가 정해지면 안 바뀌는 값만 공용 캐시를 쓴다.
  종목 고유 값은 절대 공용으로 두지 않는다.** 무위험이자율·ERP·CRP·등급별 스프레드·
  국가 단위 거시지표가 공용에 두는 전부다. 회사의 재무수치·유사기업 표본·판정은 공용에 없다
- 자리: `~/.dcf캐시/시장데이터_{국가}_{평가기준일}.json`.
  환경변수 `DCF_공용캐시` 로 폴더를 덮을 수 있다
- **기저율 패널은 공용 캐시의 둘째 자리다**(2026-10-21) — 전 상장사 11년 주요계정 · 산업분류는 종목 고유 값이 아니라 시장 전체의 관측이라
  `~/.dcf캐시/기저율/` 에 한 번 받아 둔다(`python 스크립트/기저율.py --받기` · 받아 둔 폴더가 있으면 `--씨앗 <폴더>`).
  **미국 패널은 그 아래 `기저율/US/`**(2026-10-22 — `--받기 --국가 US`): SEC FSDS 분기 ZIP 이 `US/fsds/` 에, 분기마다 뽑은 추출본과
  회계연도별 `주요계정_{fy}.csv` · `산업분류.csv` 가 그 위에 선다. ZIP 은 분기 55~125MB 라 11년이면 수 GB 다 — 한 번 받고 새 분기만 더한다
  (12월 결산 회사만이면 `--분기 1,2` 로도 대부분 덮인다 · 다른 결산월은 나머지 분기 ZIP 에 있다).
  **국내 상세 패널은 `기저율/일괄/`**(2026-10-22 — `python 스크립트/dart_일괄패널.py --받기`): 재무정보 일괄다운로드의 사업보고서 BS · PL · CF ZIP(연 3개 · 15~30MB)이
  `일괄/{연도}_4Q_{표}.zip` 에, 연도별 `상세_{연도}.csv`(종목코드 · 본표 전 계정 가운데 아홉)가 그 위에 선다. `기저율.패널읽기` 가 주요계정에 종목코드로 붙인다. 실측: 2015~2025 · 11년 · 166MB · 받기와 짓기 3분
  대상회사의 자리 · 신호는 공용에 두지 않는다 — 회차 `_raw/기저율.json` 이다
- **찾는 순서: 작업 폴더 `_raw/` → 공용 캐시 → 네트워크.** 받으면 양쪽에 쓴다.
  공용에서 집어 오면 작업 폴더에도 한 벌 남겨 그 종목의 기록이 스스로 완결되게 한다
- **공용에서 가져다 썼으면 어디서 왔는지 화면과 각 값의 비고 칸에 적는다.**
  조용히 쓰면 출처가 사라진다 — 화면에 「공용 캐시에서 가져왔다」가 뜨고,
  값마다 비고에 「이 종목 폴더에서 새로 받은 것이 아니다」가 붙는다
- 실측: 첫 종목 9.6초(한국)·11.5초(미국), 같은 국가·평가기준일의 두 번째 폴더는 1.3초·왕복 0회
- **공용 캐시에는 꼴의 판(`_판`)을 적는다**(2026-10-16, S1 리뷰). 공용 캐시가 지금 판이 아니면(옛 꼴) **쓰지 않고 다시 받는다** —
  옛 꼴 캐시가 기준일 칸의 경보(발표일이 평가기준일 뒤 · 데이터 기준일 미기재)를 단 채 「확인완료」로 같은 기준일의 모든 종목에
  퍼졌다. 네트워크를 못 타는 실행(`--오프라인`)에서만 옛 판을 쓰되 확인상태를 「참고」로 낮춘다
- **경보가 붙은 값은 확인상태를 「참고」로 낮춘다** — 「확인완료(경보 …)」로 남기지 않는다. 4단계 문항이 「참고」를 보고 그 값을
  묻거나 근거 칸에 적는다(근거 4칸의 기준일 = 그 값이 언제 것인가)
- **다모다란 주소를 박아 두지 않는다** — `market_data.py` 와 `산업베타.py`(S7-18 — 산업 베타 · 매핑표 파일도 `market_data.다모다란주소`)는
  자료 페이지(`datacurrent.html`)의 링크에서 파일 주소를 고르고. 산업 베타 파일은 받은 날 · 파일 안 갱신일(「Date updated」) · 평가기준일과의
  차를 산출에 적는다(1년 넘게 이르거나 기준일 뒤면 경보 — 다음 해 평가기준일에 같은 판을 조용히 쓰지 않게). `market_data.py` 는
  (판 파일 July · 보관판은 그 링크의 디렉터리에서), 링크를 못 찾으면 받지 않고 「확인 불가」와 손으로 볼 주소를 적는다

**공시 원천은 공용 캐시의 셋째 자리다**(2026-10-23 밤 결정).
위 「종목 고유 값은 절대 공용으로 두지 않는다」는 **판단 값**(가정 · 표본 선정 · 판정 · 원고)을 말한다. 공개 공시(OpenDART 재무 API 응답 ·
사업 · 반기 · 분기보고서 원문 · SEC companyfacts · submissions · 10-K · 10-Q 원문)는 누가 받아도 같은 바이트라 출처(접수번호 · accession ·
조회일)를 붙인 채 `~/.dcf캐시/원천/<KR|US>/<종목코드|티커>/` 에 쌓는다(`python 스크립트/원천축적.py 넣기 · 받기 · 이어받기`).
회사마다 `목록.json` 에 as-of(마지막으로 반영한 정기 보고의 접수번호 · 접수일 · 기간) · 파일마다 sha256 · 받은 도구가 있다.
**A1 은 이렇게 시작한다** — `원천축적.py 씨앗 --국가 … --종목 … --raw _raw` → 캐시가 있으면 `원천축적.py 이어받기 …`(as-of 뒤 정기공시를
한 번 묻고 0건이면 받지 않는다 · 있으면 그 기준일로 dart_fetch · sec_fetch) → 캐시가 없으면 종전대로 `dart_fetch.py` · `sec_fetch.py` 를
돌린 뒤 `원천축적.py 넣기 … --raw _raw`. 씨앗으로 가져온 파일은 `_raw/원천축적_씨앗.json` 에 「공용 캐시에서 가져왔다 · 이 폴더에서 새로
받은 것이 아니다」와 as-of 가 남는다(위 「어디서 왔는지 적는다」의 같은 규칙).
회사의 시세 파일은 캐시의 `시세/` 에만 두고 배포 묶음(`원천축적.py 묶기`)에서 뺀다 — 재배포 조건이 시세 제공처마다 다르다.
유사기업 개념 추출(`sec_concept.py` 의 `cc_<티커>.json`)은 값이 평가기준일에 묶여 있어 `원천/종목풀/US/<평가기준일>/` 칸으로 나누고,
씨앗 `--종목풀 <평가기준일>` 은 **같은 기준일 칸만** 가져온다.
옛 회차의 `_raw` 를 넣어도 새 캐시를 덮지 않는다 — 들어오는 as-of 가 이르면 캐시에 없는 파일만 더한다.
날짜 둘 — 씨앗 · 받기 · 이어받기의 `--기준일` 은 재무기준일 F(`--가정` 이면 `기준일.재무기준일`), 씨앗 `--종목풀` 은 평가기준일 T. `이어받기 --평가기준일 <T>`
(또는 `--가정`)는 T 까지 제출된 정기공시만 보고(T 뒤 제출은 정보 집합 밖 · 백테스트 회차에서 뒤 공시가 섞이지 않는다) 미국은 그 마지막 기간 끝을 F 로 넘긴다.

**조사 산출은 공용 캐시의 넷째 자리다**(2026-10-24 결정).
수집 갈래의 산출 — B1 `매출스트림_웹조사.json`(+ `_B1` 원본) · B2 `매출스트림_심화.json` ·
A3 `동인원천.json` · C1 `peers/` 의 후보 · 표본 · 컷 기록과 키트 뿌리의 `유사기업_후보.md` · C2 `peers/βU_*` · `운영지표*` · `유사기업거리` ·
D `외부제약.json` · `조문_*.json` · F `투자능력.json` — 을 `python 스크립트/조사축적.py 넣기 --국가 … --종목 … --raw _raw` 로
`~/.dcf캐시/조사/<KR|US|TW>/<코드>/<갈래>/` 에 쌓는다. 목록에는 갈래마다 **조사일** · 평가기준일 · **출처 as-of**(그 갈래 산출 글 속 날짜 가운데
조사일 이하의 가장 늦은 값 — 달만 적힌 출처는 그달 1일 · 머리 칸은 세지 않는다) · 파일 sha256 · 키트 판이 남는다.
**판단은 쌓지 않는다** — 본선의 `축배선.json` · 동인 지도 · 동인 진단(E) · 가정 · 원고 · 신호 도구 산출은 가르기에서 빠진다(같은 「판단 값은 공용에 두지 않는다」).
유사기업 갈래가 받은 시세 · 재무 재료(`peers/day_*` · `wk_*` · `sise_*` · `shares_*` · `debt_*` · `sub_*` · `frame_*` · `베타회귀/` …)는 「재료」 로 쌓되
**배포 묶음에서 뺀다**. 다른 회사 개념 추출(`cc_<티커>.json`)은 `원천축적.py` 종목풀이 맡는다.
**회차는 이렇게 시작한다** — `원천축적.py 씨앗` 다음에 `조사축적.py 씨앗 --국가 … --종목 … --raw _raw`(`_raw/조사축적_씨앗.json` 에
「공용 캐시에서 가져왔다 · 조사일 · 출처 as-of」) → 조사일이 90일(`--낡음일`)을 넘은 갈래는 「낡음 — 이어 조사(출처 as-of 뒤만)」 알림 → 그 갈래만
그 날짜 뒤의 IR · 컨퍼런스콜 · 리포트 · 보도를 본다. 갈래를 다 돌린 뒤 `조사축적.py 넣기` 로 다시 쌓는다(같은 갈래가 더 늦은 조사면 통째로 바꾸고
옛 파일은 `이력/<갈래>/<조사일>/` · 더 이른 조사면 없는 파일만 더한다).
**리포트 원문 · 긴 인용은 산출에 두지 않는다**(저작권 — 증권사 리포트는 모델의 축만) — 넣기가 인용 · 원문 · 발화 · 표현 칸 300자 · 어느 칸 2,000자를
넘는 글을 경보한다(rc 1).

**평가기준일 뒤 정보는 표지만 달고 축 근거 범위에 섞지 않는다(2026-10-24 W18).** 판정은 `스크립트/기준일뒤.py` 하나다 — 출처 글의 **기간**이
기준일 뒤면 「뒤」(3Q26 · 「10-Q 2026-09-30」), 기간 표지가 없으면 **공표일**이 기준일 뒤 · 조사일 이하면 「뒤」. 회사 정기 공시 · 실적발표 · 콜의
**실적**은 기간이 정한다(기준일까지의 기간을 담은 반기보고서 · 2분기 실적은 기준일 뒤에 나와도 쓴다). **앞을 보는 발언(가이던스 · 전망 · 계획
발표)은 언제나 공표일로 가른다** — 평가기준일에 알 수 있던 것만 쓴다(2026-10-25 총괄). 도구의 기간 판정은 한 출처 안의 실적과 가이던스를 아직
가르지 못하므로, 기준일 뒤 콜에서 가져온 가이던스 줄은 갈래가 `기준일뒤: true` · `공표일` 을 직접 단다. 회계연도 분기(「Q2 FY27」)는 결산월을
모르면 「모름」. `스트림병합.py` 는 밴드 변환 전에 표지하고, 출처가 기준일 뒤뿐인 근거 범위는 `근거범위_기준일뒤` 로 옮겨 빈 축 경보로 넘기며
섞인 범위는 `근거범위_기준일뒤섞임` 으로 경보한다. `조사축적.py` 정리 · 넣기가 쌓인 조사에 같은 표지를 달고 갈래마다 `기준일뒤` 상태를 목록에
적는다(바꾼 파일의 옛것은 `이력/기준일표지_<날>/`). 실측(W18): 쌓인 조사 63곳에 표지 755개 · 기준일 뒤뿐이라 옮긴 축 71개 · 섞임 경보 40개 —
표지 가운데 637개는 기간 표지가 없어 공표일로 판정됐다(기준일 분기 실적을 담은 7월 콜까지 빠지지만 그 실적은 반기보고서가 첫 출처로 준다).

**날짜 둘 — 「사이」 표지(2026-10-25 K3).** 경계는 평가기준일 T 이고, 재무기준일 F 를 주면(`스트림병합.py --재무기준일` · 없으면 같은 `_raw/` 의
동인원천 · 투자능력 · 외부제약이 적은 `재무기준일` · `수시공시.py 짓기 --재무기준일` · 조사 산출의 `재무기준일` 칸) (F, T] 출처에 `기준일사이: true` ·
`기준일사이_사유` 를 단다 — **쓰는 쪽**이라 근거 범위에서 옮기지 않고 축에 `근거범위_기준일사이`(정보)만 적는다. 합본 머리에 `재무기준일` ·
`기준일뒤_셈` 에 사이표지 · 사이수 · 거둠 · 축되돌림 · 밴드되돌림 · 축사이가 선다(F 가 없으면 셈 열쇠 · 산출이 그대로).
**옛 경계로 단 자동 표지는 다시 본다** — F 가 T 보다 이르면 T 보다 이른 경계(옛 평가기준일 = 재무 분기말)로 단 자동 표지(`…(자동 표지 — 기준일뒤.py)`)와
그 표지로 옮긴 근거 범위 · 밴드 표현을 T 로 다시 판정해 「뒤」 가 아니면 거두고(`기준일뒤_거둠` · `근거범위_거둠`) 근거 범위 · 밴드를 되돌린다.
사람이 단 표지는 그대로다. 공용 캐시의 조사(평가기준일이 옛 뜻 — 재무 분기말)를 새 회차가 씨앗으로 받으면 병합이 이 길로 (F, T] 정보를 살린다.
(F, T] 기간의 정기보고서(10-Q · 분기보고서)는 재무기준일 정의상 T 뒤 제출이라 「뒤」 다 — 글에 T 이하 제출일이 보이면 「사이」 로 두고
「재무기준일을 옮길 후보」 를 사유에 적는다. `조사축적.py` 는 산출 · 갈래의 `재무기준일` 을 목록에 남기고(있을 때만) 표지에 넘긴다 ·
A3 출처 시점(`원문읽음날`)의 기간 대조는 F 다.

**갈래 산출의 형식은 병합이 검사한다(2026-10-25 FX-D).** `스트림병합.py` 는 ① 합본 평가기준일을 **회차 기준일**(`--기준일` · 없으면 같은 `_raw/` 의
동인원천 · 투자능력 · 외부제약이 적은 평가기준일)로 강제하고, B1 · B2 가 다른 날(회사 분기 말 등)을 적었으면 `평가기준일_갈림` 으로 경보한다 —
기준일 꼬리표도 회차 기준일로 돈다. ② 근거범위의 글 끝(「+40%」 · 「9.0%」 · 「약 20%」 · 「2배 초과」)을 숫자로 푼다(원문 · 근사 · 못 푼 끝은 범위 사전 안에).
③ 출처 목록의 항목마다 공표일 · 기간 표지가 있는지 보고 없으면 `공표일_빈[]` 으로 경보한다. ④ 항목의 `첫공표일 ≤ 기준일` 이면 `기준일뒤` 를 거둔다(기준일 전에
처음 발표된 계획을 기준일 뒤 콜이 다시 말한 것 — 평가기준일에 알 수 있던 정보) · 근거 범위는 되돌리지 않고 알린다. B2 가 없어도 같은 검사를 하고 B1 자리에 쓴다.
PDF 는 `pdf글.py` 하나로 읽는다(다른 도구는 리포트 글자를 깨뜨렸다).

**유니버스 교차(2026-10-25 FX-D).** `조사축적.py 넣기` 가 F 를 넣으면 캐시 안 다른 회사 F 와 견줘 **같은 시설 후보**(공동 투자로 두 회사가 같은 시설을
세거나, 지주가 상장 자회사의 투자계획 줄을 자기 프로젝트로 담은 것)를 두 쪽 F 의 `유니버스중복[]` 과 목록에 표시한다 — 총액 · 통화 · 이름 글자 닮음으로
가린다(회사 이름 규칙 없음). 값은 고치지 않는다 — 어느 쪽 몫인지는 본선 판단. 쌓인 것 전부는 `python 스크립트/조사축적.py 교차 --모두`(실측 2026-10-25:
63곳 같은 시설 후보 6짝 — 모두 연결 모회사가 상장 자회사 두 곳의 투자계획 줄을 자기 표에 담은 것 · 지분 몫 금액으로 따로 적힌 공동 시설은 총액이 달라 못 잡는다)

**교차 잣대를 다듬었다(2026-10-25 FX2-C — 위 실측의 「지분 몫 금액은 못 잡는다」를 바꾼다).** ① 같은 공시 접수번호(국내 14자리 · 미국 accession)가 두 회사 항목의
출처에 함께 있으면 같은 시설(지주가 상장 자회사의 수시공시를 제 프로젝트로 쓴 것) ② 공시 제목 꼴 이름(자율공시 · 공정공시 · 주요경영사항 · 장래사업 · 경영계획 ·
투자판단 · 신규시설투자등 · 유형자산 취득/처분 결정 · 정정 · 첨부 머리)과 합계 줄 이름(소계 · 합계 · 총계 · 계)은 이름으로 견주지 않는다 — 접수번호 · 총액으로만
③ 지분 몫 공동 시설은 `금액100%`, 없으면 총액 ÷ `지분율`(0 < 지분율 < 1)로 100% 환산해 견준다 ④ 포함 계수 — 짧은 이름(정규화 6글자 이상)이 긴 이름에 두 글자 짝
0.8 이상 들어 있으면 닮은 이름(금액이 같을 때) · 능력단위는 자카드만(「데이터센터 용량」 같은 일반 이름이 남의 이름에 들어가 회사 사이 거짓 짝을 냈다) ⑤ 같은 짝은 한 번.
실측(63곳): `유니버스중복` 표시 1,004 → 318 · 공시 제목 꼴 586 → 2(같은 접수번호 — 참 짝) · 회사 쌍 61 → 3(지주 ↔ 상장 자회사) · 지분 몫으로 따로 적힌 같은 조선소
투자가 잡혔다(한쪽이 지분 투자로 회계 처리해 프로젝트가 없는 공동 시설은 짝이 없다 — 맞는 결과).

**출처 시점은 기준일 보고서로 찍는다(2026-10-25 FX2-A · FX2-C).** A3 는 원문마다 `역할`(기준일분기 · 직전 · 연차 · 뒤 · 이전)과 제출일을 적고 `출처시점` 에
대표값(기준일 보고서 원본의 기간 끝 · 제출일 — 없으면 기준일 이전 가장 늦은 원문)을 낸다. 「뒤」(기준일 뒤 첫 공시를 대조용으로 받은 것)는 대표가 되지 않는다.
`조사축적.py 넣기` 의 `출처asof` 는 이 값이고(국내는 접수번호 앞 8자리 — 기준일 기간을 담은 정정판으로 값을 냈으면 그 정정판 제출일), 글 속 다른 날짜는 쓰지 않는다.
실측: 62곳 다시 넣기에서 A3 출처 시점 51곳이 바뀌었다(국내 대부분 반기보고서 제출일 · 기준일 뒤 10-Q 제출일로 찍혔던 미국 회사가 기준일 분기 보고로).

**미국 공시는 기준일까지 제출된 것으로(2026-10-24 W18).** 사업발췌 · 후보표 · 주식수 · 표지 도구(`sec_peer_사슬` · `sec_shares_us` ·
`peer_βU_us._주식수` · `sec_peer_screen` · `sec_표지주식수`)는 `filed ≤ 평가기준일` 로 고른다. 기준일까지 낸 것이 없을 때만 기간이 기준일 이하인
뒤 제출 문서를 쓰고 `기준일뒤: true` · 제출일을 단다. 표지 주식수도 T 이하에 제출된 서류 가운데 보고 기간 끝이 가장 늦은 것의 표지다(2026-11-01 —
T 뒤에 낸 서류는 T 이하 제출이 없을 때만 · 표지를 단다). **날짜 둘 — 미국 동종의 차입 · 현금 · 장부 값은 재무기준일 F 이하의 마지막 값이다**
(`peer_차입금` · `sec_peer_사슬` · `peer_조립_us` · `peer_βU_us` 의 `--재무기준일` · 시가총액 · 회귀 창 · 주식수는 T).

**국내 수시공시를 원천으로 받는다(2026-10-25 FX-C).** `python 스크립트/수시공시.py 받기 --회사 <고유번호> --기준일 <평가기준일>` 다음 `짓기` → `_raw/수시공시.json`
(「수시공시/1」). 주요사항보고(B) · 거래소 공시(I) · 발행공시(C)를 기준일 앞 5년부터 조회일까지 · **상장 종속회사**(정기보고서 「연결대상 종속회사 현황(상세)」 표의
한 칸이 상장 명부 이름과 같은 회사)까지 본다. 비상장 종속은 본사의 「(종속회사의 주요경영사항)」 공시로만 들어온다(J7 · `--해수` · `--종속없이` 로 바꾼다).
신규시설투자 · 유형자산 취득 / 처분 · 타법인주식 · 증자 · 사채의 금액 · 기간 · 목적 · 대상 · 투자범위와 **정정 사슬**(원래 공시 아래로 · 기준일까지의 정정만 현재 값 ·
기준일 뒤 정정은 지연 신호로 적기만), 자금 사용(증자 · 사채 결정의 자금조달 목적 · 증권신고서 · 정기보고서 공모 · 사모자금 사용내역의 집행 · 전용)을 읽는다.
**수주 · 공급계약은 투자로 올리지 않는다.** `dart_fetch.py --수시공시` 로 통째로 받기에 붙일 수 있다(날짜 둘 — 창 끝 = 평가기준일 · 짓기에 재무기준일을
넘겨 (F, T] 결정 · 정정에 `기준일사이` 가 선다. 따로 지으면 `수시공시.py 짓기 --기준일 <평가기준일> --재무기준일 <재무기준일>`). 원문은 document.xml 만 쓴다. 일일 한도(020)면 그 자리에서
멈추고 `_raw/수시공시_남은받기.json` 을 남긴다(다음 날 같은 명령으로 잇는다 — 받은 원문은 다시 받지 않는다).

**수시공시 원문은 시설투자부터 받는다(2026-10-25 FX2-C).** 받기 차례는 시설투자 → 유형자산 취득 · 처분 → 기타(본문으로 시설투자를 가를 공시) → 증자 · 사채
(자금사용) → 지분(CAPEX 아님)이고, 같은 차례 안에서는 **늦은 공시 먼저**다(옛 꼴은 이른 것 먼저였다). 상한은 회사(주체)마다 전체 `--원문상한`(기본 120 · 0 = 없음)과
종류별 `--종류상한`(기본: 시설투자 · 유형자산 없음 · 기타 120 · 증자 40 · 사채 30 · 지분 각 30). `--목록재사용` 은 같은 기준일 목록이 있으면 목록을 다시 부르지 않고
남은 원문만 받는다(다 받으면 남은 받기 파일을 지운다). 결정마다 `이름`(본문 투자대상 · 시설명 → 목적 → 「<주체> <종류> <공시일>」 — 공시 제목은 이름이 아니다)을 단다.
실측: 상한 40 으로 못 받았던 940편은 시설투자가 아니었다(기타 · 증자 · 사채 · 지분) — 다 받아도 시설투자 결정은 늘지 않았고 협약 · 의향서 일곱이 시설투자에서 기타로 옮겨졌다.

**씨앗은 기준일과 대 본다(2026-10-25 FX-C).** `원천축적.py 씨앗 … --기준일 <재무기준일>`(또는 `--가정 가정.json`) — 캐시에서 옮긴 원천에 기준일을 담은 분기 보고가 없거나 기준일 뒤 보고만
있으면 경보와 받는 명령을 `_raw/원천축적_씨앗.json` 「기준일대조」에 적고 rc 1(기준일 뒤 파일은 지우지 않고 표지만 — 실측: 유니버스 미국 다섯 곳의 씨앗에 기준일 뒤
10-Q 만 있었다). `원천축적.py 받기 · 이어받기 --국가 US --기준일 …` 은 그 기준일을 sec_fetch 에 넘긴다. 원천축적이 새 원천을 줍는다 — 국내 `dart_수시공시목록.json` ·
`수시공시원문/` · 미국 `sec_공시고르기.json` · `6K_*.htm` · `tags_ifrs_full.txt` · `부문매출.json` · `xbrl/<접수번호>.xml` · `_lab.xml`(`sec_부문.py` 산출 —
2026-10-25 Y3-2 · `sec_xbrl보충.py` 가 받아 둔 같은 폴더의 인스턴스도 함께 담긴다).

**국내 싼 층(`dart_peer_screen.py`)도 공용 캐시를 먼저 본다(2026-10-24 W15).** `~/.dcf캐시/C1/상장사_주요계정_<해>[_반기].csv` 가 있으면 corpCode · OpenDART 를
부르지 않고 그 파일을 가져온다(대상이 파일에 없으면 그 회사만 받아 덧붙인다 · 다시 받으려면 `--새로`). 전수를 새로 받으면 공용 캐시에도 둔다.
배치마다 받은 것을 `_dartcache/진행_<해>_<보고서>_<CFS|OFS>_<전수|일부>.json` 에 적어 끊겨도 다음 실행이 이어받는다(다 받으면 지운다).

**유사기업 재료는 그 회차 표본 것만 쌓는다(2026-10-24 W17).** 회사 하나의 재료 파일(day_ · wk_ · sise_ · shares_ · sub_ · cf_ · 표지_ · item1_ ·
peers/fs · company · shares 의 고유번호 파일)은 그 회차 `peers/핵심표본.json` 의 회사(핵심 · 예비 · 운영동종전용 · 컷통과)와 대상 것만 줍는다.
키트 사본에 남은 다른 회사 캐시를 그 회사 C2 로 쓸어 담던 결함(한화솔루션 C2 316 파일)이다. 지수 시세 · frames 단면 · 종가 · 환율은 공용이라 줍는다.
하위 폴더 재무 · cf · 표지 · 종가는 C2 재료, item1 은 C1 재료(배포 제외)로 가른다. 키트 뿌리의 유사기업 표(`유사기업_재료_*.csv` · `전체재무_추출.csv` ·
`주식수.csv` · `산업분류.csv` · `상장사_주요계정_*.csv`)도 재료로 줍는다. 이미 쌓인 것은 `조사축적.py 정리 (--국가 --종목 | --모두)` 가 같은
규칙으로 다시 짓고 옛 파일은 `이력/표본밖_<날>/` 로 옮긴다(지우지 않는다). 같은 줄에 공시 접수번호(`원문접수` · accession)가 붙은 원문 인용은
1,200자까지(D 갈래와 같은 문턱), 웹 인용은 300자.

**조항추출은 가정 없이도 돈다** — `조항추출.py --raw <회차>/_raw [--대조]`(조사 단계 · D 갈래). `조항설정.json` 은 종류마다 `제외` 글귀(영문 면책 · 「약정 없음」 문장)를 두어 그런 문장을 약정으로 잡지 않는다(2026-10-24 W18).

### 외부 제약 — 법령·산업 상한을 현금흐름의 울타리로 배선한다 (D 갈래)

거시지표(아래)와 함께 **공시 밖 출처를 값에 닿게 하는 둘째 자리**다. 받는 것은 재무 수치가
아니라 **법이 정한 돈의 규칙과 끝**, **산업 통계의 분모**, **규제 가격의 기전**, **재무 약정의
한도**다. D 갈래(`.claude/갈래/D_외부제약.md`)가 `_raw/외부제약.json` 으로 내고, 본선이 가정
JSON 의 `제약` 블록(가정_스키마 참조)으로 붓는다.

- **`적용행` 은 그 제약이 닿는 가정 번호다(12번 행 번호 = v13 가정 번호).** 키 이름은 코드(장부 M-08 · 자체검사 ㉟ · ⑰)가
  읽으므로 그대로 두고, 적는 번호를 v13 자리로 고른다 — 한시적 현금흐름이면 그 흐름의 금액 가정(395 · 404 · 413 —
  `구조.한시적현금흐름[]` 의 흐름 1 · 2 · 3), 세액공제면 200(투자세액공제율) · 940(그 밖의 세액공제) · 942 · 943(연구개발 — `공제구분 = 가름`),
  원가면 그 원가 줄 k 의 가정(매출액비율이면 비율 80 · 84 · 88 · 92 · 112 · 116 · 120, 설비계수면 7k1, 물량단위원가면 7k2),
  판매단가면 그 매출 구분의 판매단가 변동률(증가율 경로 34 꼴 · 수준 경로 6s3).
- **법령이 끝을 정한 돈은 영구가치에 영구화하지 않는다.** `제약.법령[].영구화금지: true` 인
  항목의 `적용행`은 예측 열은 `경로`(연도→잔존비율)대로, **영구기간 열은 0** 이어야 한다.
  그런 돈은 `구조.한시적현금흐름[]` 으로 떼어 내면 영구기간 열이 0 이고, 예측기간 밖 잔여액(표 399 · 408 · 417)의 현가를
  영구가치 밖에서 따로 더한다(2번 55 — 아스트라 LGES 모델 11_DCF 25~30행이 2031~33 공제 회수를 별도 현가로 둔 것과 같다).
  자체검사 ㉟(M-08)가 영구기간 열을 잰다.
  **`손익반영` 의 뜻**(2026-10-16, S2-12) — `손익반영 = 없음`(기본)이면 그 돈은 매출 밖에 있고 FCFF 에 직접 더한다(세후 = 예 그대로).
  `손익반영 = s`(매출 구분 번호)면 **그 돈이 구분 s 의 매출 안에 이미 들어 있다**는 뜻이다 — 엔진은 매출에서 떼지 않고(사람이 구분 s 의
  매출 경로 — 단가 · 매출 조정 계수 — 에 그 돈을 넣는다), 금액 줄(A-395 꼴)은 영구 EBIT 에서 뺄 몫(마지막 예측 열의 연환산)만 알려 준다.
  그래서 법이 끝나는 열부터 구분 s 의 매출 경로에서 그 돈을 걷어야 한다 — 매출 경로에 남기면 금액 줄은 0 이라 영구에서 뺄 것도 0, 끝난 돈이
  영구화된다. ㉟ 가 (가) 금액 ≤ 구분 s 매출 (나) 흐름이 0 이 된 열에 구분 매출이 그만큼 줄었는지를 잰다
  실측(v12 판): LG에너지솔루션 45X 는 2030 75%·2031 50%·2032 25%·2033 0 으로 법이 끝을 정했는데
  우리 종착 마진(213)에 병합 매출째로 영구화돼 있었다.
- **산업 상한은 우리 물량 행과 같은 분모여야 상한이다.** IEA 「EV 배터리 1.2TWh」는 등록차량
  탑재량이다 — 우리 4번 물량 행이 출하 GWh 면 그 둘을 나눠 점유율을 만들면 안 된다.
  `제약.산업상한[].분모정의` 와 `대조행` 을 함께 적는다. 검사 ⑨ 는 **사람이 분모가 같다고 판정한 항목만** 잰다 —
  `구분`(매출 구분 번호 — 없으면 대조행의 「매출 구분 s」) · `기준`(판매량 · 매출액) · `분모같음: true` 를 적으면 예측 연도의 우리
  판매량(4번 1s1) · 연환산 매출이 그해 상한(`전망` · `연도` 의 `값`)을 넘을 때 경보, 분모같음이 없으면 「분모 미판정 — 사람이 본다」 목록이다(S2-05).
  **수요 쪽 닻 둘이 더 있다** — 점유율 대조 줄(4번 070 꼴 — 우리 판매량 ÷ 시장 × 점유율)이 0.5~2.0배 밖이면 ⑨ 가 경보하고, `관측.시장[]`
  (구분 · 기준(매출액 · 판매량) · 값{연도: 시장 크기} · 점유율범위{최저, 최고} · 분모정의 · 출처)을 적으면 **금액 기준 내재 점유율**(증가율 경로
  구분도)을 재 관측 범위 밖이면 경보한다 — 공급 쪽(능력 × 가동률)으로 세운 매출을 시장이 흡수할 수 있는지 묻는 자리다(Big market delusion).
- **규제 가격은 P 행의 근거이자 상한이다.** 연동제가 작동하는지(한국전력: 16분기 동결),
  다음 결정 시점이 언제인지가 판매단가 가정(34 꼴 · 6s3)과 영구기간 열을 정하는 원가 줄 가정의 근거 칸에 들어간다.
- **재무 약정·한도는 비관 시나리오의 재료다.** 사채 한도 일몰(한국전력 2027 말 5배→2배),
  총차입금/EBITDA covenant(LGES EIB waiver 진행 중)는 값에 직접 실리지 않아도 **비관 서사와
  Kd 근거 칸에 적는다.**
- **원가 쪽 울타리가 다섯째 범주다 — `제약.원가[]`.** (2026-10-16 신설) 법령 · 고시가 원가의 경로를 정하는 자리다 —
  전기요금(제조 동력비) · 배출권 · 최저임금 · 근로시간 · 환경 설비 의무 투자 · 세법상 상각 한도. 항목마다 이름 · 조문 · 규칙 ·
  `경로`(연도 → 비율 또는 금액) · `닿는_원가줄`(원가 줄 k · 인건비 · 투자 · 법인세) · `영구화금지` · 출처 · 기준일 · 확인상태 · 태그를 적고,
  본선은 그 경로를 `닿는_원가줄` 의 가정(가격지수 98 · 102 · 106, 단위원가 변동률 7k2, 임금상승률 504, 프로젝트 CAPEX 86p …)의
  근거로 쓴다. 관측 밖으로 미는 근거는 이 1차 자료뿐이다(시나리오 규칙 「관측 밖으로 미는 근거는 외부 제약뿐이다」).
  꼴의 정본은 `.claude/갈래/D_외부제약.md` 이고, E(비용동인)가 동인 지도의 원가 노드에 이 범주를 근거로 붙인다 —
  도구 판(`동인진단.py`)도 `_raw/외부제약.json` 의 원가 항목을 닿는 노드의 `근거`(근거강도 「명문」)로 붙인다(2026-10-16).
  **`영구화금지` 는 법령과 같이 필수다** — 기한이 정해진 의무 투자 · 한시 감면이면 true 와 끝나는 해(경로)와 `적용행` 을 적고,
  자체검사 ㉟ · 모순 장부 M-08 이 법령과 같은 방식으로 영구기간 열을 잰다(적용행이 없으면 ㉟ 가 경보)
- **계약이 끝을 정한 돈은 F 가 받는다 — `계약시한[]`**(2026-10-17 S6-13). 법령이 아니라 계약(기술이전 마일스톤 · 장기공급계약 선수금 · 라이선스 만료 ·
  보조금 협약의 환수 조건)이 끝을 정한 돈은 D 의 몫이 아니다. A3 가 사업보고서 「경영상의 주요계약」 절에서 끝나는 날이 적힌 계약 줄을 `계약시한후보` 로 뽑고,
  F 가 `계약시한[]`(이름 · 상대 · 끝나는날 · 금액경로 · 출처)으로 옮기면 본선이 원문 조건으로 금액 경로를 채워 `구조.한시적현금흐름[]` 에 같은 규칙(영구 열 0 ·
  잔여액 표)으로 붓는다. 미국은 10-K commitments 주석 · Exhibit 10 이 자리다
- **적용행이 변동률 행이면 영구 열 0 은 「한시 부담의 끝」이 아니다**(S6-13) — 단위원가 변동률 7k2 · 가격지수 98 · 102 · 106 · 판매단가 변동률 6s3 · 인원 501 ·
  임금 504 의 영구 열 0 은 「변동 없음」이다. 한시 할증 · 감면을 변동률로 실었으면 **경로 끝 해 뒤의 누적 수준이 경로 시작 전 수준(1)으로 돌아와야** 한다 —
  자체검사 ㉟ 가 그 누적 수준을 재고, 되돌림이 없으면(근거에 「되돌림」이 없으면) 경보한다. 금액 행(395 · 200 · 940 · 86p …)만 영구 열 0 규칙이다.
  D 가 찾은 법령 · 원가 울타리 가운데 이름이 가정 `제약` 에 없는 것은 모순 장부 M-07(일부 미배선)이 올린다 — `_raw/외부제약.json` 을 회차에 두고 붓기 전에 본다.
  E 는 「투자」에 닿는 울타리를 유지 CAPEX 와 성장 CAPEX 노드에 함께 붙인다
- 못 찾으면 「해당 없음 — 무엇을 찾아봤는지」를 적는다. 제약이 정말 없는 회사도 있다.
- 확인상태는 법령 원문·공식 통계면 「확인완료(법령 원문)」, 2차 매체면 「참고(웹 검색)」.

- **조항은 원문에서 뽑아 인용째 넣는다**(2026-10-21) — `python 스크립트/조항추출.py <가정>` 이 주석 · 본문의 장기공급계약 · 재무약정 · 지급보증 ·
  우발부채 문단 후보를 `_raw/조항후보.json` 에 낸다. D 는 그 후보를 읽고 `외부제약작성.py` 로 넣되 항목에 `원문인용` · `원문접수` 를 단다.
  `조항추출.py --대조` 가 인용을 원문과 글자 대조하고(없으면 rc 1), 재무약정 항목에 인용이 없으면 경보다

### 거시지표 — 공시 밖 출처를 쓰는 유일한 자리 (→ 외부 제약과 함께 둘이 됐다)

- 받는 것: **소비자물가 상승률(CPI)·평균임금 상승률**, 그리고 받히면 생산자물가·전기요금.
  같은 캐시 파일의 `거시지표` 블록에 담긴다
- **회사의 매출·이익·자산은 여전히 공시(DART·SEC)에서만 받는다.**
  거시지표만 예외다 — 국가 단위 지표라 공시에 없다. 그 사실을 값의 근거 칸에 적는다
- **확인상태를 한 등급 낮춰 적는다.** 열쇠 없는 공개 통계 API에서 받은 값은
  「참고(공개 통계 API)」, 웹 검색으로 얻은 값은 **「참고(웹 검색)」**.
  「확인완료」로 올리지 않는다 — **검증이 잘 되지 않는다는 한계가 값과 함께 다녀야 한다**
- **추정기간 내내 같은 값이 유지된다고 가정한다.** 연도별로 다르게 만들지 않고 단일 값으로 낸다.
  그 가정을 비고 칸에 적는다. EIU 같은 유료 전망 자료가 없는 상황에서 할 수 있는 최선이다
- **직전 실적 한 값으로 끝내지 않는다. 공개 전망과 맞댄다(`python 스크립트/거시전망.py --가정 <가정> --country <KR · US>`).** 키 없이 열리는 전망
  (IMF 세계경제전망의 물가 · 실질 성장 다섯 해, OECD Economic Outlook 의 물가 · 1인당 보상 · 노동생산성 · 잠재성장률 두 해, 미 재무부의 명목 · 물가연동 10년)을
  `_raw/거시전망_{국가}_{평가기준일}.json` 에 담고 대조표를 낸다. 값을 가정에 넣는 도구가 아니다. 묶인 가정이 같은 세계를 말하는지 보는 재료다
  - **물가(106)** — 예측 열은 직전 실적 값을 두되 전망 경로와 다르면 까닭을 근거에 적는다. 영구 열은 그 통화의 장기 기대 물가다.
    무위험이자율에 담긴 기대 물가(명목 − 물가연동)와 견준다. 현금흐름의 물가와 할인율의 물가는 같은 값이다(명목 대 명목)
  - **임금(504)** — 물가 + 실질임금으로 갈라 근거에 적는다. 실질임금 몫은 노동생산성 증가율과 견준다. 영구 열에서 임금이 물가보다 빨리 오르면
    그만큼의 인당 생산성 향상(인원 증가 < 물량 증가)이 가정에 있어야 한다. 없으면 인건비율이 한 방향으로만 간다
  - **영구성장률(212)** — 물가(106 영구 열) + 실질 성장으로 갈라 근거에 적는다. 내재 실질 성장을 경제의 장기 실질 성장 · 잠재성장률과 견준다.
    음수면 영구히 줄어드는 회사라는 뜻이다 — Narrative 가 그렇게 말하고 있어야 한다
  - **판매단가 · 원재료 단가의 영구 열** — 일반 물가와 다르게 두면 그 상대가격이 영구히 벌어진다는 뜻이다. 산업의 장기 가격 하락 같은 근거가 있을 때만 둔다
  - **전망을 못 구했을 때 — 과거 평균이 유지된다고 본다.** 전망을 받지 못했거나 판이 평가기준일 뒤면 평가기준일 앞 해까지의 5년 평균을 쓰고
    10년 평균을 곁에 둔다(도구의 `대체` 칸 — 확인상태 「참고(과거 평균 유지 가정)」). 근거에 「과거 n년 평균 유지」 라고 적는다. 5년과 10년이 크게
    벌어지면 급등락한 해가 평균을 끈 것이다(2021~2023년 물가) — 그 해를 넣을지 뺄지와 까닭을 적고 고른다. 물가 · 임금 · 생산성에 쓰고,
    회사 고유의 값(성장률 · 마진)에는 쓰지 않는다 — 그 값은 기저율과 동종에 견준다
  - **판** — 판의 갱신일이 평가기준일 뒤면 「기준일 뒤 판」 이다. 근거로 쓰지 않고 방향만 본다(기준일뒤 규칙). 정의를 섞지 않는다
    (소비자물가와 GDP 디플레이터 · PCE, 1인당 보상과 시간당 임금은 다른 자다)
- **못 받으면 「확인 불가」로 적고 지어내지 않는다.** 네트워크가 막혀도 죽지 않고 확인 불가로 떨어진다
- **산업 전체의 대표값은 따로 받는다(`python 스크립트/산업분포.py --대상 <거래소:티커> --가정 <가정>` · 줄을 아는 경우 `--산업 <줄> --지역 <US · EM · JAPAN · GLOBAL>`).**
  다모다란 누리집의 산업별 파일에서 영업이익률 · 투하자본수익률 · 매출 ÷ 투하자본 · 재투자율 · 운전자본 · 유효세율 · 자본비용을 대상 지역과 세계 두 줄로 받아
  `_raw/산업분포_{지역}_{자료의 해}.json` 에 담고, 영구 영업이익률 · 영구 ROIC · 영구 WACC · 영구 열 세율과 나란히 놓는다. **값이 아니라 자리다 — 가정에 넣지 않는다**
  - 견주는 차례의 넷째다: 회사 실적 → 좁힌 동종(C2 운영 동종) → 같은 집단의 분포(기저율) → 산업 대표값 → 과거 평균. 앞의 셋이 서면 이 표는 곁에 두는 대조다.
    동종이 셋에 못 미치고 기저율 패널도 없을 때는 이 표가 유일한 닻이다 — 그때도 값을 옮겨 적지 않고 「산업 대표값의 어느 쪽에 왜 두었는지」 를 근거에 적는다
  - 집계값(합 ÷ 합)이라 큰 회사 쪽으로 쏠린다. 산업 줄은 매핑표의 넓은 업종이라 **운영 동종의 자가 아니다**(산업 βU 의 대용표지와 같은 까닭).
    리스 · 연구개발을 조정한 열은 읽지 않는다. 자본비용은 달러 기준이고 그 판의 무위험이자율 위다 — 통화 · 시점이 다른 WACC 와 그대로 견주지 않는다
  - 판은 평가기준일까지 닫힌 자료의 해로 고른다(12월 31일이면 그 해, 아니면 앞 해). 보관판이 없으면 「확인 불가」 — 다른 해 판으로 내려가지 않는다
- 웹 검색 기록은 `market_data.py` 의 `웹검색_거시` 표에 출처 주소·기준일·적은 날과 함께 손으로 적는다.
  **적어 둔 기준일이 평가기준일에서 2년 넘게 떨어지면 쓰지 않는다** — 그 시점 값을 새로 찾는다
- 회원가입·로그인·결제가 필요한 자료는 받지 않는다(ECOS·KOSIS 인증키가 그래서 빠져 있다)
- 12번 시트 배선: `--가정제안` 이 **98(지수1)·102(지수2)·106(일반물가)·504(임금상승률)행** *(v13 — v12: 98·102·106·130 · v11: 90·94·98·122 · v10: 74·78·82·106)* 의 **기본 제안값**을 JSON으로 낸다.
  **값을 강제로 덮지 않는다 — 사람이 정하는 자리다.** 뒷단계는 `market_data.가정행제안()` 으로 끌어 쓴다.
  504 는 예측 열만 채우고 영구 열은 비운다 — 영구 열 1인당 상승률은 g(S4-04)라 회차가 212 를 보고 넣는다. 기준 수준 A-503 은 회사 실적
  (E 동인진단의 503 판단 칸 — 엔진 7번 12 와 같은 자의 1인당 급여)에서 온다. 130 은 옛 수준 경로(`인원경로 = 수준`)에서만 읽히는 옛 줄이다
- **상승률을 수준 칸에 넣지 않는다.** 12번 C열 단위 칸이 갈라 준다 —
  `%` 면 비율 행(98·102·106 변동률 · 504 임금상승률)이라 상승률을 그대로 넣고,
  금액·`명`·`일` 이면 수준 행(130 · 503 인당 급여)이라 **그대로 넣으면 안 된다.**
  엔진은 수준 행을 **곱한다**(급여 = 평균 인원 × 1인당 급여). 평균임금 상승률 3.40%를
  수준 행(v10 판 122행)에 넣으면 인당 인건비가 34,000원이 되어 인건비가 통째로 사라진다 —
  **실제로 그렇게 배선되어 있었고, 값이 움직이는 것을 보고 「흐른다」로 읽었다.**
  움직이는 것과 옳게 흐르는 것은 다르다
- **수준 행의 기저는 국가 거시가 아니라 그 회사 실적에서 온다**(인당 인건비면 총인건비÷평균인원).
  캐시가 지어낼 수 없으므로 상승률만 건네고, `market_data.수준행배열(기저, 상승률, 예측열수)`
  로 기저에 복리를 먹여 열을 채운다. 기저가 없으면 비운 채로 낸다
- **자체검사 ⑫가 이 종류 어긋남을 잡는다.** 수준 칸에 0과 1 사이 값만 들어오면 경보다 —
  **근거를 적어도 강등되지 않는다.** 근거를 그럴듯하게 적어 두고 종류를 틀린 것이 이 사고였다

**세계은행 표에 없는 나라의 물가(2026-10-24 W13).** `--물가 값 --물가출처 "…" --물가기준일 날짜` — 그 나라 통계청 공표 소비자물가 상승률을 사람이 준다
(확인상태 「확인완료(사람 입력 — 공표 통계)」). 대만은 行政院主計總處 소비자물가지수(2021=100) 연평균의 전년 대비(`stat.gov.tw/CPI2.aspx?n=4583` — 선택지 값에
지수가 실려 있다). 주지 않으면 「확인 불가 — `--물가` 로 준다」. 평균임금 · 생산자물가 · 전기요금은 KR · US 밖에서 계속 사람이 채운다.

## 베타 입력 규칙

- 회귀베타를 그대로 쓰지 않는다. 유사기업 무차입 베타에서 쌓아 올린다
- **무차입 베타는 세 가지를 나란히 낸다.**
    (a) 평균 βL ÷ [1 + (1−t) × 평균 D/E] — 다모다란식. 전체를 한 회사처럼 묶어 벗긴다
    (b) 개별 βU 의 중앙값 — 회사마다 벗긴 뒤 가운데 값
    (c) 개별 βU 의 평균 — 회사마다 벗긴 뒤 평균
- **기본값은 (b) 개별 βU 의 중앙값이다. 방식을 사람에게 묻지 않는다.**
  묻는 자리는 규칙이 답을 못 주는 자리여야 하는데 이 자리는 규칙이 답을 준다 —
  사람이 고를 재료가 표본의 성질뿐이고, 그 성질은 모델이 이미 계산해 알고 있으며,
  그 성질을 보면 답이 하나로 정해진다. (a)는 규모 차이가 크면 큰 회사가 끌고 가고
  (c)는 극단값에 끌린다. (b)가 둘 다에 가장 덜 휘둘린다. 유사기업 표본이 규모가 고르고
  극단값이 없는 일은 드물다. **기본값은 값을 보기 전에 정해져 있으므로 사람이 값을 보고
  고르는 것보다 편향에서 자유롭다**
- **현금보정도 개별 회사에서 한다.** 각 회사의 βU 를 그 회사의 현금비중으로 보정한
  뒤 중앙값을 취한다 — 중앙값 βU 를 현금비중 중앙값으로 보정하는 방식과 값이 크게
  갈릴 수 있고(현금 많은 저베타 소형주 표본에서 실측 25%), 기본값 (b)의 논리(개별로
  벗긴 뒤 가운데)와 같은 쪽이 정본이다. 다른 방식을 참고로 병기하는 것은 좋다
- **본값 표본 — 재료가 확정되지 않은 회사는 중앙값에 넣지 않는다**(2026-10-17 S7-03 · 07 · 17 — `스크립트/βU본값.py` 가 정본,
  국내 · 미국 · 병합 조립기가 같은 규칙). 값을 보기 전에 정한 문턱이다.
    ① 차입금 미확정(★주석 큐 · `차입금_확인필요`) ② 차입 미포착 · 캡티브 의심(D ÷ 부채총계 < 5% 인데 부채 ÷ 자산 > 50%)
    ③ 시가총액 없음 ④ 현금비중 ≥ 50%(보정이 두 배 넘게 부풀린다 — 종전 경보 문턱 90%) ⑤ 결정계수가 두 지수(넓은 · 상장시장)
    모두 0.05 미만(회귀 잡음 — S7R1-N1: 종전 「< 0.10」 은 β = 상관 × 변동성비라 같은 변동성에서 낮은 β 회사를 먼저 빼 본값을 위로 끌었다)
    ⑥ 실제 표본 < 156주
  **빼도 표에서 지우지 않는다** — 「포함 시 값」을 나란히 내고, 주석으로 확정(`차입금_확정.json`)되면 들어간다.
  실측(Tesla 표본): GM 의 D 가 리스 13억 달러뿐(차입 태그 미포착) · 현금비중 35.9% 로 βU 1.25 → 1.95, 이 한 곳으로 핵심 중앙값이
  1.02 → 1.48(+45%)이었다. 본값 표본이 셋 미만이면 도구가 경보하고 포함 값 · 산업 βU 를 함께 싣는다.
  **3단계 기본값은 `본값.핵심.기본값.값` 이고 출처 칸이 붙는다**(S7R1-N1) — 본값 ≥ 3곳이면 본값 (b), 아니면 포함 (b)(≥ 3곳), 그것도 셋 미만이면
  산업 βU 선택지 ★(도구는 값을 넣지 않는다). **한 회사 β 를 기본값으로 넘기지 않는다**(실측: 본값 1곳 Tesla 2.39 대 산업 1.15 ~ 1.31)
- **무차입화 사양**(S7-06 — 참조 모형과 같은 사양을 도구가 낸다)
    · 회사별 세율 — 국내는 직전 사업연도 영업이익을 과세표준 근사로 법령 세율표 구간 세율, 미국은 `--세율`(연방 + 주),
      그 밖 소재국은 `--세율표`(다모다란 Country Tax Rates — `market_data.py` 의 「국가 한계세율(다모다란)」)
    · **무차입 세율은 한 곳에서(2026-10-24 W18)** — 출처는 `스크립트/무차입세율.py` 하나가 정한다. 국내는 법령 세율표(`한계세율.py` · 2026 판
      최고 구간 27.5%), 그 밖의 나라는 시장데이터 캐시 「국가 한계세율(다모다란)」. `peer_조립.py` · `peer_βU_us.py` 는 `--세율` 을 빼면 이 출처를
      쓰고 산출 머리에 `세율출처` 를 적는다. 사람이 준 `--세율` 이 출처와 0.5%p 넘게 다르면 `[세율 경보]` 를 내고 `세율경보` 에 남긴다(값은 사람 것).
      국내 회사별 구간 세율과 미국 `--세율표`(소재국 세율) 행은 그대로이고, 미국 조립기도 βU 를 그 행 세율로 벗긴다(종전에는 공통 세율로 벗겼다).
      다모다란 국내 값(26.4%)은 개정을 늦게 반영한다 — 국내는 법령을 쓰고 차이를 참고 문장으로 둔다. 이미 쌓인 산출은
      `python 스크립트/조사축적.py 세율다시 (--국가 KR --종목 … | --모두) [--보기]` 가 표본 그대로 다시 센다(옛 파일 `이력/세율다시_<날>/`).
      **다시 셈은 세율만이 아니라 그날의 βU 규칙 전체를 적용한다**(2026-10-25 총괄 — 캐시는 현행 규칙의 값이어야 한다). 실측: 세율 효과가 0.005 이상인
      파일은 103개 중 6개(최대 +0.028)였지만, 현행 규칙까지 들어가 기본값이 크게 움직인 곳(028260 0.366 → 0.240)이 있다 — 그런 곳은 그 회사 모델링 회차에서 다시 본다
    · **D/E · 현금은 회귀 창 기말 점들의 평균이 1차**(베타는 5년 창의 평균 레버리지를 담는다). 기준일 한 점은 병기한다.
      국내는 `dart_peer_사슬.py` 가 창 안 사업보고서(11011)를 함께 받고, 미국은 companyfacts 의 그 날 차입 · 현금 · 주식수와
      주봉 종가로 E 를 다시 세운다(`E_t = 시가총액 × P_t ÷ P_0 × S_t ÷ S_0`). 미국 창 점은 재무기준일 F 이하이고, `차입금_확정.json` 이 있으면
      그 날 점의 D 는 확정값이다 — 그 날 자동 D 가 확정과 20% 넘게 갈리면 자동 점은 「평균밖」(창 평균은 확정 점만 · `창점_경보`)
    · **D/E ≥ 2 면 벗길 때도 부채베타** — βD = 스프레드 ÷ ERP(스프레드는 합성등급 — 이자보상배율, 못 구하면 `--부채스프레드`,
      그것도 없으면 하마다로 두고 적는다). 고레버리지 동종(유통 · 항공 · 해운 · 유틸리티 — 예)을 하마다로 벗기면 βU 가 체계적으로 낮다
    · **불확실성을 같은 산출에 싣는다** — βL 표준오차(√((1 − R²) ÷ (R²(n − 2))) × |β|), 중앙값의 부트스트랩 95% 구간(회사 복원
      재표집 × βL 정규 흔들기 5,000번), 3년 창 대안 · 상장시장 지수 대안. 3단계는 이 구간을 민감도의 WACC 축 폭과 근거 칸에 넘긴다
- **다모다란 산업 βU 를 늘 함께 싣는다**(S7-07 — 종전에는 서열이 깨진 뒤에만 불렀다). 조립기가 대상회사 매핑 줄(`산업베타.py` —
  indname 매핑표의 그 회사 줄 · Broad Group 지역)의 현금보정 βU(GLOBAL · 지역 · US)를 βU 산출 `본값.산업대조` 에 싣는다.
  **핵심 본값 중앙값이 GLOBAL · 지역 둘 다에서 ±30% 밖이면 ★** — 확정 신뢰도를 문항으로 올린다.
  실측: NAVER 국내 표본 0.29 · 펄어비스 0.85 · BGF리테일 0.32 가 같은 줄 산업 βU 의 4분의 1~3분의 2 였다
  **대조 줄이 사업과 다르면 사람이 줄을 정한다(2026-10-24 W18).** 다모다란이 회사를 사업과 다른 업종 줄에 두었으면 조립기 · 병합에
  `--산업줄 "<Industry Group>"` 을 준다. 도구는 핵심 동종 다수가 속한 줄이 대상 줄과 다르면 `본값.산업대조` 에 `대안줄` · `분류경보` 를 단다(★ 는
  바꾸지 않는다). 업종 전체가 다른 줄에 있으면(국내 조선사 전부가 한 줄) 도구가 못 가린다 — 실측 HD현대중공업 「Construction Supplies」 ★ →
  `--산업줄 "Shipbuilding & Marine"` 로 79%. 미국 ADR 티커가 매핑표에 없으면 사명(S.A. · N.V. 같은 법인 꼬리를 고른 열쇠)으로 본국 상장 줄을 찾고
  `매핑경로` 에 적는다
- **기본값은 정밀도 가중 축소다(1.1.3 — 아래 「순서」 의 이진 전환을 대신한다).** 「본값 표본 5곳 · 결정계수 문턱 미달이면 업종 βU 로 통째 교체」 와
  「대상 자체 결정계수가 두 지수 모두 0.05 미만이면 뺀다」 는 문턱 한 점이 값을 크게 움직였다(결정계수 0.04992 대 0.05 로 기본값이 2.6배). 이제
  **회귀 βU**(동종 중앙값 — 부트스트랩 95% 구간 ÷ 3.92 를 표준오차로 · 대상 자체 회귀 — OLS 표준오차를 βU 로 옮겨, 둘을 역분산으로 가중)와 **업종 βU**(다모다란
  현금보정 · 대상 지역 줄, 없으면 GLOBAL — 사전값)를 회귀의 정밀도로 가중한다: **w = τ² ÷ (τ² + SE²) · 사후 = w × 회귀 + (1 − w) × 업종**
  (τ = 업종 안 회사 βU 의 흩어짐 — 설정 `갭해석설정.json` 「베타축소.사전표준편차」 0.25). 결정계수가 낮은 대상 자체는 빼지 않고 표준오차가 커서 가볍게 들어간다.
  지주형 · 연결 지주 · 캡티브 · 차입 미확정 같은 **구조 사유**는 그대로 뺀다. `βU본값.축소규칙` 이 국내 · 미국 · 병합 조립기와 다시 셈의 기본값(`--기본값규칙 축소` —
  옛 규칙은 `본값` · `세겹`)이고, 회귀와 업종이 30%(설정) 넘게 갈리면 ★ — **되묻는 자리는 그대로이되 판단 칸에 가중 결과를 기본값으로 보인다**. βU 재료에
  회귀 βU(구성) · 업종 βU · 가중 몫 · 사후 · 채택값이 남는다(재료 `유사기업βU` 의 「본값.축소」)
- **회귀 βU · 산업 βU 를 대하는 순서는 하나다**(S7-07 — 종전 세 자리가 갈렸다: 대상회사 회귀 R² < 0.10 이면 매핑표 · C2 열화 경로는
  「매핑표로 때우지 않는다」 · 유사기업 표는 R² 무관 중앙값). **값을 보기 전에 정한 순서:** 본값 표본 ≥ 5곳이고 그 결정계수 중앙값
  ≥ 0.15 면 회귀 βU(개별 중앙값)가 기본값이다. 아니면 **산업 βU 를 선택지로 올린다** — 바꾸는 것은 「다른 방식」 이라
  사람의 지시가 필요하고, 도구는 둘을 나란히 내고 ★ 를 단다. 대상회사 자체 회귀(열화 경로)도 같은 문턱(R² ≥ 0.15 회귀 · < 0.10 산업 ·
  사이는 둘 병기)이다. 「매핑표로 때우지 않는다」 는 **SLA 를 맞추려 회귀를 건너뛰지 말라**는 뜻이지 산업 βU 를 대조에서 빼라는 뜻이 아니다
- **기본값을 쓰더라도 세 방식을 전부 계산해 나란히 보고한다.** (a)·(c)와의 벌어짐이
  이 회사 베타의 불확실성이다. 벌어짐을 만드는 회사를 위·아래 각 둘씩 지목하고,
  세 값이 0.01 안에 모이면 그 사실을 적는다. **세 값이 크게 벌어지면 그 폭을 민감도로
  따로 낸다** — 워크북에는 기본값 하나가 들어가더라도 폭은 보고에서 사라지면 안 된다
  위 · 아래 각 둘의 지목과 극단 표시는 `이례표시.py --자리 유사기업` 이 βU · 현금보정 βU · PER · PBR 의 Modified Z 로 낸다(2026-10-21).
  표시된 회사를 표본에서 빼지 않는다
- **Ke 가 세전 Kd 를 넉넉히 넘는지 먼저 본다 — 안 넘으면 표본을 의심한다.**
  *(2026-09-09 신설. 한화오션 3차 · 분석적 검토 지적. 자체검사 ⑲ 가 이미 오류로 잡는다. 2026-10-17 S7-08 — Ke − 세전 Kd < 1%p 는
  ⑲-⑦ 경보, 1~2%p 는 목록이다. 산업 βU 대조값(βU 산출의 `본값.산업대조`)을 근거에 함께 싣는다)*
  주식은 후순위다. **Ke ≤ 세전 Kd 는 재무론적으로 성립하지 않고, 스프레드가 1%p 를
  밑돌면 경기민감 산업에서는 거의 언제나 표본 문제다.** 실측(한화오션 2차):
  Ke 7.13% · 세전 Kd 7.10% 로 스프레드가 **0.03%p** 였다.
    · **가장 흔한 원인은 회귀 창이 짧은 것이다.** 옛 출처(네이버 주봉, 2026-11-29 에 뺐다)는 캔들 110개
      상한이라 회귀가 2.1년에 그쳤다. 상장 이력이 짧은 회사는 지금도 그렇다. 그 구간이 해당 업종의 **저변동 상승 국면**이면
      사이클 위험이 통째로 빠진다. 표본 수가 적으면 더 심하다
    · **처방은 셋이다** — ① 다모다란 산업 무차입베타(`스크립트/산업베타.py`, 지역 EM/GLOBAL)로
      바꾼다. 표본이 크고 창이 길어 사이클을 담는다 ② 부채베타를 반영해 리레버한다
      ③ Kd 쪽을 의심한다(합성등급이 실제 등급과 크게 갈리는 회사)
    · **바꿨으면 세 값을 나란히 적는다** — 회귀 βU · 산업 βU · 그 둘이 만드는 WACC 폭.
      실측(한화오션 3차): 0.5666 → **0.8428**(EM 조선 252곳 현금보정), WACC 6.86% → 8.14%,
      Ke − Kd 스프레드 +0.03%p → **+1.85%p**
    · 이것은 **베타 입력 규칙이 말하는 「다른 방식」에 해당하므로 사람의 지시가 필요하다.**
      다만 **서열 위반은 취향이 아니라 오류**이므로, 지시를 기다리는 동안에도
      **위반 사실과 처방 후보를 값과 함께 올린다**
- 다른 방식을 쓰려면 사람이 명시적으로 지시해야 하고 왜 바꾸는지를 기록에 남긴다.
  바꾸는 이유가 「값이 마음에 안 들어서」이면 그것은 결과 조정이다
- 회귀 사양: 평가기준일 T(창 끝) 기준 **과거 5년, 주간 로그수익률(약 260주)**. (2026-10-16 결정 8 — 종전 3년)
  상장 뒤 5년이 안 되는 유사기업은 **있는 기간 전부**를 쓰되 최소 156주(3년)이고, 그보다 짧으면 표본에서 뺀 사실을 적는다.
  유사기업 수집 규칙의 잔차상관 창도 같은 5년이다.
  3년 창으로 잰 값은 **대안 사양으로 병기한다**(가정 `자본비용.대안[]` — 기준을 바꾸면 바꿨다고 적고 두 값을 다 낸다).
  근거: `모델링/0_총괄결정.md` 「최종 확정 2 (2026-10-02 아침)」 — 사례에서 창을 3년에서 5년으로 바꾸고 두 창의 값을 함께 적었다.
  창을 못 채운 유사기업이 있으면(상장 기간 · 도구 상한) **실제 표본 주 수를 근거 칸에 적는다.**
  **시장지수는 그 나라의 넓은 시장 지수다**(2026-10-17 S7-05 — 종전 「상장 시장을 따른다」). 베타는 ERP 를 곱하는 시장 포트폴리오
  대비여야 하는데 KOSDAQ 은 성장 · 기술주에 쏠린 좁은 지수라 눈금이 다르다 — 실측 펄어비스 핵심 여섯: KOSDAQ 회귀 βU 0.846 ·
  KOSPI 회귀 0.645(같은 창 · 같은 재무). 한국 KOSPI / 미국 S&P 500 / 일본 TOPIX(또는 닛케이 225) / 대만 TAIEX — 해외 동종은 그 나라
  넓은 지수다. **상장시장 지수(KOSDAQ)로 잰 값은 대안 사양으로 병기한다**(조립기 `베타_상장지수` · `대안_상장지수`, 대상회사 회귀
  `베타회귀.py --지수 넓은` 의 「대안」 줄). 상장시장을 확인하는 일은 그대로다 — 대안 사양의 지수를 정한다.
  수익률은 **로그 · 가격 수익률**로 통일한다(주가 · 지수 모두 배당 미포함 — 2026-10-17 S9 이월: `sec_주봉.py` 도 종목을 가격(`close`)으로 받는다.
  총수익으로 맞추려면 `--총수익` 과 총수익 지수를 함께 쓰고 근거에 적는다 · 그 전 캐시는 adjclose 라 `--새로` 로 다시 받는다, S7-16)
  결정계수와 관측치 수를 반드시 함께 출력한다
- **주가의 출처와 창은 도구마다 다르다. 실제로 받은 주 수를 적는다.**
  · 시세는 모두 공식 창구(`시세창구.py`)에서 받는다. 종전 창구(네이버 차트 API 110개 상한 · 네이버 siseJson · Yahoo chart API)는
    robots.txt 가 자동 접근을 금지해 2026-11-29 에 뺐고 남은 폴백도 2026-12-05 에 끊었다(이력)
  · **국내 종목 · 지수는 `naver_price.py --domestic --부터/--까지`**(이름은 옛 것. 공공데이터포털 주식시세 · 한국은행 KOSPI · KOSDAQ, 기간 지정 · 상한 없음)로
    **5년 창을 그대로 받는다**
  · 미국 종목은 `sec_주봉.py`(Alpha Vantage 주봉 · 분할 조정. 지수 ^GSPC 는 SPY 로 대신)가 받고 **기본 창은 5년 주간**이다(`--창년`,
    2026-10-16 코드 반영). 상장 5년 미만이면 있는 기간 전부를 받고 **실제 표본 주 수를 근거 칸에 적는다**. 실패해도 다른 출처로 물러서지 않는다
  다른 출처로 창을 채우려면 전 종목을 같은 출처로 바꾸고 어느 출처인지 적는다. 한 회차 안에서 두 창구를 섞지 않는다
- **공식 창구가 커버하지 않는 시장이 있다**(일본 · 대만 · 유럽 같은 미국 밖 상장 종목과 해외 지수. 무료 공식 창구가 없다).
  그 회사는 시세 확인 불가로 적고 표본에서 뺀 사실을 기록한다. 사람이 시세 파일을 넣으면 출처를 근거 칸에 적는다.
  일부만 다른 출처로 받아 섞지 않는다
- **국내 종목은 창구가 다르다 — `스크립트/peer_기준일종가_국내.py` 를 쓴다.**
  `peer_기준일종가.py` 는 미국 종목 창구(Alpha Vantage)만 쓰기 때문에 **국내 6자리 코드가
  전부 실패로 떨어진다**(옛 판 실측 CJ프레시웨이 회차: 21곳 중 21곳).
  국내는 공식 창구(공공데이터포털 주식시세)의 기간 지정 시세를 쓴다.
  **국내 회차에서 종가가 통째로 안 잡히면 이 파일을 안 쓴 것이다** — 시가총액이 비고,
  그러면 D/E 가 0 이 되어 **할인율이 조용히 무너진다**(검사 ⑲ 의 ⑤ 가 그 자리를 본다).
- **미국 종목도 일봉 창구가 열려 있다.** 공식 창구(Alpha Vantage `TIME_SERIES_DAILY`)가 무료 키로
  최근 100거래일(약 다섯 달)을 준다. `스크립트/peer_기준일종가.py` 가 그 창구다. 평가기준일이 그보다 앞이면 「못 닿음」 으로 적는다.
  **「해외는 주봉이 최소 단위」가 아니다** — 이 오해가 실측으로 비용을 냈다(IREN 회차):
  **CP1(시가총액 규모대 재판정)** 에 종가 1점이면 되는데 **주봉을 33곳에 먼저 받아**
  CP2 상한(핵심+예비 7~12곳)을 세 배 넘겼다. **싼 대안을 확인하기 전에 비싼 것을 돌리지 않는다** —
  CP1 과 CP2 를 섞으면 이렇게 된다.
  그리고 값도 갈렸다 — 주봉 직전 캔들(6/26) 47.21 vs 실제 기준일(6/30) **45.73**, 3.2% 차.
  그 차가 시가총액을 17.95 → 17.39bn 으로 바꿔 **유사기업 한 곳이 규모대 밴드 밖으로 나갔다.**
- **넓은 표본(CP3)은 「CP1 통과분 중 이미 받아 둔 재료 범위 안」이다.** 규모대에서 이미 자른 회사의
  companyfacts 를 새로 받지 않는다 — 참고 밴드에 넣어도 중앙값을 크게 안 움직이는데
  건당 수 MB 라 시간에 그대로 얹힌다(실측: AMZN·MSFT·GOOGL·ORCL 을 받았다)
- **평가기준일 종가는 일봉으로, 회귀 수익률은 주봉으로 받는다.** 주봉만 쓰면 주중
  평가기준일(T — 분석일)의 종가가 없다. 출처 입도를 근거 칸에 갈라 적는다
- **해외 종목코드의 접미사를 추측하지 않는다.** `.O`·`.K`·무접미사는 거래소별 규칙이 아니다.
  미국 종목은 티커 그대로 공식 창구에 넣는다. 종전 reutersCode 해석(네이버 종목 기본 정보 · `_raw/peers/reuters_codes.json`)은
  2026-12-05 에 뺐다
- 베타를 기억으로 적지 않는다. 주가를 받아 직접 계산한 값만 쓴다
- E는 시가총액. 장부가 자기자본을 쓰지 않는다

- **캡티브 금융을 연결한 동종은 「산업부문 D」로 벗긴다 — 절차 (2026-09-11 신설, 기아 회차 실측).**
  베타 입력 규칙이 이미 「캡티브 동종의 βU 는 오염된다 · 세 값 병기 · 자르지 말 것」을 조문으로 두었는데
  **어떻게 가르는지가 없었다.** 절차는 셋이다.
    ① **분기보고서(10-Q)의 부문 재무상태표**를 연다. 연차보고서 주석이 아니라 분기보고서다 —
       부문별 차입금을 표로 주는 회사가 여기에 더 많다
    ② 금융 부문 차입금을 걷어내고 **산업 부문 D 로 다시 무차입화**한다
    ③ **확정과 추정을 갈라 적는다.** 부문표를 못 연 회사는 추정이라고 밝힌다
  실측(기아 회차 · 2025 사업연도): GM 0.416 → **0.848** · F 0.351 → **0.829** ·
  PCAR 0.657 → **0.771** (셋 다 10-Q 부문표로 확정). STLA·HMC·TM 은 20-F 부문 주석을 못 열어
  추정이다. **핵심 여섯의 중앙값이 0.417 에서 0.800 으로 두 배 가까이 올라갔다.**
- **네 경로가 겹치는지를 본다 — 하나만 떨어져 있으면 그 하나가 오염된 쪽이다.**
  ① 유사기업 개별 βU(연결 D) ② 다모다란 산업 βU ③ **대상회사 자체 회귀를 언레버한 값**
  ④ 유사기업 개별 βU(**산업부문 D**). 기아 실측: ④ 0.771~0.848 · ③ 0.748~0.858 · ② 1.036 ·
  ① 0.417. **③과 ④가 겹치고 ②가 그 조금 위이며 ①만 아래로 떨어졌다** — 떨어진 하나가 오염값이다.
  대상회사가 캡티브를 **연결하지 않는** 회사면 오염이 한쪽에만 있으므로 이 대조가 특히 잘 듣는다

## 이자부부채(D) 판정 규칙

D는 부채총계가 아니라 이자부부채다. 아래 기준으로 계정을 가른다.
유사기업 전체에 같은 기준을 적용한다.

**판정 원칙** 셋을 다 만족하면 포함
1. 이자나 그에 준하는 금융원가가 붙는가
2. 만기가 정해져 있거나 주식으로 전환해 줘야 하는가
3. 영업에서 저절로 생긴 것이 아니라 자금 조달로 생겼는가

**포함** (계정명 부분일치로 훑되 아래 예시에 한정하지 않는다)
- 차입: 단기차입금, 유동성장기차입금, 장기차입금, 그 밖에 `차입` 포함 계정
- 사채: 회사채, 사채, 유동성사채
- 리스: 리스부채(유동), 리스부채(비유동)
- 주식전환형: 전환사채(CB), 신주인수권부사채(BW), 교환사채(EB)
- 우선주: 상환전환우선주(RCPS), 상환우선주 중 **부채로 분류된 것만**
- 이자가 붙는 장기미지급금
- **어느 원천 줄에 넣나**(2026-10-17 S7-10 — 종전에는 원천 D 줄이 여섯으로 고정돼 CB · RCPS 자리가 없었고, 당기손익-공정가치 지정 금융부채가
  52(기타금융부채 — D 밖)로 가서 D/E 와 브리지가 같이 과소였다): 비유동 CB · BW · EB · 부채 분류 RCPS · **지정 FVPL 금융부채** → **110**
  「전환형 · 상환형 금융부채」, 유동분(유동성 전환사채 · 유동 지정 FVPL) → **38**(유동성장기부채), 이자부 장기미지급금 · 기타금융부채에서
  주석으로 가른 이자부 몫 → **111** 「기타 이자부부채」(옮긴 금액은 52 · 51 에서 뺀다). `dart_원천.py` 가 계정명 · 태그로 채운다. 엔진 D =
  37 · 38 · 45 · 46 · 110 · 111 + 리스 39 · 47. **전환을 가정해 주식으로 볼 증권은 D 에 두지 말고 희석(956)으로** — 같은 증권을 두 자리에 두지 않는다

**제외**
- 매입채무, 미지급금, 미지급비용, 예수금, 선수금
- 충당부채 전부, 이연법인세부채, 당기법인세부채
- 순확정급여부채 (이 모델은 제외로 통일한다)
- 파생상품부채, 통화선도부채
- **기타금융부채는 기본 제외.** 단 금액이 자기자본의 1%를 넘으면
  주석에서 구성을 확인하고 이자부 항목만 분리해 포함한다.
  분리한 내역을 반드시 표기한다

**자산이므로 절대 포함하지 않는다**: 사용권자산, 리스채권, 대여금

**처리 방법**
- 위 어느 쪽에도 안 걸리는 계정은 버리지 말고 "분류 못 함"으로
  모아 목록으로 보고한다. 임의로 포함하거나 제외하지 않는다
- 어느 계정을 얼마로 어디에 넣었는지 원자료 목록을 남긴다
- 금융리스가 차입금에 이미 포함된 회사가 있다. 중복을 확인한다 —
  미국도 같다(금융리스 태그가 없고 차입금 계정에 실려 오는 회사가 있다)
- **미국 기업은 운용리스부채가 재무상태표 표면에 없는 회사가 많다.** 「기타 유동부채」와
  「기타 비유동부채」 안에 묶여 리스 주석에서만 갈라진다 — 표면에 별도 표시하는
  회사(WBTN류)도 있으니, 표면에 없으면 반드시 주석을 열어 꺼낸다
- **US GAAP 운용리스는 이중 차감하지 않는다(1.1.3).** US GAAP 운용리스는 리스료(정액 리스 비용)가 영업비용 안에 남는다. 그 회사에 스위치 「포함」(리스를
  금융으로 — 39 · 47 을 브리지에서 빼고 19 를 상각 밑값에)을 두면 리스료를 영업이익에서 한 번, 리스부채를 브리지에서 또 한 번 뺀다. **둘 중 하나만 한다** —
  `python 스크립트/리스판정.py <가정> [--고치기]` 가 회계기준(메타.회계기준 · 원천 조립 「리스구분」 · 원천근거 태그)과 리스 구분으로 판정하고, 고치기는 금융리스부채를
  차입 줄(38 · 45) · 금융 사용권을 유형자산(17)으로 옮긴 뒤 스위치를 「제외」 로 둔다(운용리스는 영업으로). 영업비용에서 리스료를 뺀 재조정 판이면 그 근거를
  `스위치사유.리스부채포함` 에 적는다. 자체검사 53(검토 R-168)이 남은 이중 차감을 값 영향(고친 판 · 그 가운데 브리지 몫)과 함께 경보한다.
  미국 원천 조립(`sec_원천.py`)은 운용 · 금융 부채 · 사용권을 잔액일마다 「리스구분」 칸에 따로 적는다(행 값은 바꾸지 않는다)
- **리스부채를 이자부부채에 넣었으면 사용권자산이 영업자산에 있어야 짝이 맞는다.**
  사용권자산을 영업자산·감가상각 기반에서 빠뜨리면 자산 항등식이 그 금액만큼 안 맞고,
  리스료만 부채로 잡혀 가치가 한쪽으로 깎인다
- **미국 10-K 현금흐름표의 감가상각·상각(D&A)에는 운용리스 사용권자산 상각이 들어 있는 회사가 많다.** (2026-09-13, 세일즈포스)
  리스를 금융으로 보는 판(리스부채를 이자부부채에 넣는 판)에서는 **이것이 짝이 맞는 근거**다 — 비용 비율에서 리스료를 빼고
  D&A 에 사용권 상각을 가산해야 두 번 빼거나 안 빼는 일이 없다. 현금흐름표 D&A 가 유형자산 상각 주석보다 크면 그 차이가
  사용권 상각인지 주석에서 확인하고 근거 칸에 적는다. 열마다 D&A 범위가 다르면(유형자산분만 vs 현금흐름표 전체) 한 범위로 맞춘다.
- **리스부채가 「차입금」 계정 밖에 있는 회사가 있다.** 재무상태표에서 기타채무·
  기타금융부채로 묶이고 주석에서만 갈라지는 경우(포스코류) — 표면 계정만 보면
  이자부부채가 몇 % 조용히 빠진다. 리스 주석을 반드시 연다
- 합계 후 `이자비용 ÷ 이자부부채`를 계산해 함께 보고한다.
  2~15% 밖이면 값을 쓰기 전에 원인을 먼저 보고한다.
  **크게 위(수십~수백%)로 벗어나면 이자부부채가 과소계상된 것이다** — 금융자회사
  (캡티브 파이낸스)를 둔 회사는 그 부채가 XBRL 부문 축(dimension)에만 태깅돼
  기본 조회로 안 잡힌다. 부문 축까지 파거나, 못 파면 그 회사를 표본에서 뺀 사실을 적는다
- **무차입 회사는 이 검산이 성립하지 않는다.** 차입금이 0이고 이자부부채가 리스뿐이면
  이자비용이 손익계산서에 단독으로 없다. 검산 대신 합성등급 — 이자보상배율의 분모가
  0이면 최상위 등급 — 과 리스 주석의 가중평균 할인율을 대조값으로 적는다.
  **순차입금이 음수(현금이 이자부부채보다 많음)이고 EBIT 이 0 이하면 이자비용이 미미하게 있어도 같다** —
  문면대로 커버리지를 계산하면 적자 회사가 최하 등급으로 발산한다. 무차입 취급으로 최상위 구간을 쓰고 그 판정을 적는다.
  **흑자인 순현금 회사는 이자보상배율로 잰다**(S7R1-N4 — 차입과 현금이 다른 법인 · 통화에 있는 회사의 Kd 를 순현금 하나로 최상위에 붙이지 않는다)

- 세율: 유사기업을 벗길 때는 그 회사 소재국 한계세율(과세표준 구간이 갈리는 나라는 그 회사의 구간 — 조립기가 회사별로 싣는다, S7-06),
  대상회사에 입힐 때는 대상회사 소재국 한계세율.
  단 같은 회사를 벗기고 입힐 때는 같은 세율을 쓴다.
  어느 회사에 몇 %를 썼는지 표에 적는다
- **무차입화는 개별로 먼저 하고 그다음에 모은다.** 회사마다 부채비율과 세율이 달라
  평균을 먼저 내면 그 차이가 뭉개진다
- **무차입 베타의 세 방식·기본값(개별 βU 중앙값)·병기 규칙은 「베타 입력 규칙」 절이 정본이다.**
  방식을 사람에게 묻지 않는다 — 그 절의 이유를 따른다
- 현금 보정을 적용한다. βU(보정) = βU ÷ (1 − 현금·단기투자/기업가치).
  **보정도 개별 회사에서 한 뒤 중앙값을 취한다**. **현금비중 50% 이상이면 본값에서 빼고 보정 전 · 후를 병기한다**(S7-03 —
  더블유게임즈 80% 0.32 → 1.65 · 파이오링크 74% → 2.79 가 종전 문턱 90% 아래라 그대로 들었다).
  현금은 위험이 없는 자산이라 그만큼 사업위험이 희석돼 있다.
  현금 비중을 못 구한 회사는 보정에서 빼고 그 사실을 적는다
- **보정을 마친 βU 를 가정에 옮길 때는 `현금비중` 을 0 으로 둔다(자체검사 71 · R-184).** βU 도구의 기본값(`본값.핵심.기본값.값`)은
  회사마다 현금 보정을 마친 값이다. 가정 `WACC.<구간>.현금비중` 은 보정 전 βU 에만 쓰는 칸이고 엔진이 `베타u ÷ (1 − 현금비중)` 을 한다.
  둘을 함께 채우면 같은 보정이 두 번 걸린다. `WACC근거.10` 비고에 「현금 보정 마침」 또는 「현금 보정 전」 을 적는다.
  어느 값을 어느 칸에 넣는지는 `가정_스키마.md` 의 「`WACC` 명명 키」 절 표가 정한다
- 금융자회사를 둔 회사는 부채에 할부금융이 섞이므로 표에 표시한다
- **표시로는 모자란다 — 캡티브 금융을 둔 동종은 βU 가 통째로 오염된다.**
  *(2026-09-11 신설. 현대자동차 회차 실측.)*
  캡티브 파이낸스의 차입은 **갚을 빚이 아니라 할부금융의 원재료**다. 그 부채를 D 에 넣고
  무차입화하면 `βU = βL ÷ [1 + (1−t)(D/E)]` 의 분모가 부풀어 **사업위험이 통째로 지워진다.**
  실측(해외 완성차 8곳): D/E 가 포드 2.96 · 스텔란티스 3.32 · 혼다 2.38 · GM 1.91 · 도요타 1.26 이라
  개별 βU 중앙값이 **0.431** 로 내려앉았다 — 캡티브가 없는 페라리는 0.98, PACCAR 은 0.66 이다.
    · **이 값을 그대로 쓰면 안 되는 자리가 분명하다** — 대상회사를 **부문 분리(SOTP)** 로
      세워 **산업 부문 레버리지**로 다시 입히는 판이다. 오염된 βU 를 깨끗한 D/E 에 입히면
      양쪽에서 위험이 빠진다. 실측: βU 0.431 → WACC 6.05% · 주당 730,253원,
      다모다란 산업 βU 1.1454 → WACC 9.43% · 주당 537,397원. **한 칸이 값의 36%다**
    · **처방은 베타 입력 규칙이 이미 연 문이다** — 「회귀 창이 짧을 때」의 처방 ①(다모다란 산업
      무차입베타)을 **「동종의 부채가 사업 부채가 아닐 때」에도 쓴다.** 같은 문이다
    · **바꿨으면 세 값을 나란히 적는다** — 유사기업 개별 βU · 산업 βU · **대상 자체 회귀
      βL 을 산업 부문 D/E 로 벗긴 값**. 실측에서 뒤의 둘이 1.15 와 1.157 로 만났고,
      그 겹침이 채택의 근거가 됐다. 첫째와의 벌어짐(0.43~1.22)은 **민감도로 따로 낸다**
    · **유사기업 갈래에 「캡티브를 가졌다고 자르지 마라」고 일러 둔다** — 자르면 대형 OEM 이
      통째로 빠진다. 자르는 것이 아니라 **무차입화의 재료를 의심하는 것**이 맞는 처방이다
    · **도구가 먼저 의심한다**(S7-03) — D ÷ 부채총계 < 5% 인데 부채 ÷ 자산 > 50% 면 「차입 미포착 · 캡티브 의심」 으로 본값에서 빼고
      포함 값을 병기한다. 산업부문 D(10-Q 부문표 · 20-F 부문 주석)를 확정해 `차입금_확정.json` 에 적으면 들어간다 —
      companyfacts 는 부문 축(dimension)을 주지 않아 도구가 부문 D 를 스스로 풀지 못한다(확인 불가 · 사람 몫)
    · 이 오염은 **대상회사가 캡티브를 가졌는지와 무관하게** 생긴다. 동종이 가졌으면 걸린다
- 태그를 가정하지 않는다. 회사가 실제로 쓰는 태그를 먼저 탐색한다.
  못 찾으면 비슷한 태그로 대체하지 말고 확인 불가로 남긴다
- **세 값이 벌어지면 하나로 좁히지 말고 범위로 들고 간다.**
  0.01 안에 모이면 대표값을 골라 어느 통계인지와 고른 이유를 적는다
- **베타와 현금 비중에 서로 다른 통계를 쓸 수 있다.** 그때는 각각 무엇인지 적는다
- **반올림한 표시값이 아니라 계산에 쓴 원값을 다음 단계에 넘긴다.**
  표에 실린 값으로 다시 계산하면 뒤에서 자릿수가 어긋난다
- 기록: 워크북 `3. WACC_working` 시트의 무차입 베타, 현금보정
        무차입 베타, 한계세율, 대상회사 D/E 행을 채운다

## 유사기업 수집 규칙

- **넓게 모으고 좁게 쓴다.** 네 경로로 넓게 모으는 것은 **빠뜨리지 않기 위해서**지
  **모은 것을 전부 쓰기 위해서가 아니다.** 실측: 테슬라 후보 64곳 → 재료 완비 25 → 검산 통과 13인데
  실무가 쓰는 것은 5~6곳이다. 넓은 표본을 그대로 쓰면 **아래끝이 한 곳에 끌려 내려가
  범위가 아무것도 걸러내지 못한다** — 오이솔루션에서 성숙 동종 관측에 영업이익률 0.49%인
  회사가 섞여 종착 마진 4.5%가 「범위 안」으로 통과했다
- **확정하되 고르지 않는다 — 배분표가 채운다(2026-09-11 변경).** 종전에는 후보만 내고
  최종 목록을 사람에게 넘겼는데, **그것이 멈춤을 상한 없는 갈래에 묶어 놓는 배선이었고**
  동시에 사람에게 βU 표를 보여 주고 표본을 고르게 하는 셈이라 **「값을 보고 자르면 결과
  조정이다」에 스스로 걸렸다.** 지금은 값을 보기 전에 선언한 **슬롯 배분표**가 핵심 표본을
  확정한다. 그래도 원칙은 그대로다 — **이름을 보고 담지 않고, 배분표와 순서를 먼저 적고,
  그것이 만든 명단을 그대로 받는다.** 표 끝에 「이 중에서는 ~가 적절해 보입니다」를 안 붙인다.
- **슬롯 배분표** — 핵심 표본 목표 6곳(5~8)의 자리를 사업에 먼저 나눈다.
    현재사업   직전 연간 **부문별 매출 비중에 비례**. 비중 10% 미만 부문은 슬롯 0.
               단일 사업이면 전부 한 슬롯. 비중을 못 구하면 나누지 말고 「단일 슬롯 ·
               부문 비중 확인 불가」로 선언한다 — 비중을 추측해 나누지 않는다
    미래사업   **0~2곳. 근거가 있을 때만 연다.** 근거는 ⓐ 공시에 있는 증설·신규사업
               ⓑ 매출스트림-조사의 `제품_로드맵`·`투자_소식`·`능력` 중 **자본적지출이 이미
               집행 중인** 항목. **말만 있고 돈이 안 움직인 사업에는 슬롯을 열지 않는다.**
               근거 문장을 슬롯 옆에 인용한다. **핵심 표본의 3분의 1을 넘지 않는다** —
               아직 매출이 없는 사업의 회사가 βU 를 지배하면 지금 있는 사업의 위험이 안 보인다
    슬롯 순서  ① 사업 접점 유>미확인>무 → ② 매출 근접도(대상 매출과의 로그거리) → ③ 상장 경과 → ④ 자산.
               **전부 값과 무관한 기준이다**(시가총액은 안 쓴다 — C1 · 스킬 `유사기업-선정` 과 같은 순서)
    못 채우면  매출 규모대 한 단 → 중분류 → 접점 미확인 올림 → **그래도 안 되면 다른 슬롯에서
               당겨오지 말고 핵심 표본을 줄인다.** 줄었다고 적는다
- **슬롯마다 목적 칸 둘을 적는다 — 위험 동종과 운영 동종.** (2026-10-16 결정 5)
    위험 동종  무차입 베타(βU) · 잔차상관의 표본
    운영 동종  원가 구조 · 마진 · 재투자의 비교 표본 — 매출총이익률 · 판관비율 · 매출 대비 CAPEX · 운전자본 회전일수 · 정상 영업이익률
  **현재사업 슬롯은 기본 둘 다, 미래사업 슬롯은 위험 동종만**이다 — 아직 매출이 없거나 적은 사업의 회사는 운영 동종의
  마진 밴드를 흐린다. 위험이 닮은 회사와 원가 구조가 닮은 회사는 다를 수 있으므로, 베타 표본에 넣지 않는
  **운영 동종 전용** 회사(0~3곳)를 따로 선언할 수 있다 — 핵심 표본 5~8곳의 셈에는 넣지 않는다.
  유사기업 비율 `운영지표` 는 **C2 가 모아** `_raw/peers/운영지표_{표본}.json` 을 내고 가정의 `관측.운영동종` 에 둔다. 소비처는 연결 검사 ㊼(운영 동종 띠)과
  E(비용동인)의 대조다. 대상회사 자신의 사업 지표(매장 수 · 사용자 수 · 거래액 · 수주잔고 · 좌석 · 객실 · ARPU · 테이크레이트)는
  이것과 다른 키다 — A3 의 `_raw/동인원천.json` 의 `사업지표`. 회사마다 `목적: ["위험동종", "운영동종"]` 을 `핵심표본.json` 에 적는다(`.claude/갈래/C1_유사기업후보.md`).
  **지표가 정의되지 않는 회사는 그 지표만 건너뛴다** — 매출총이익률이 없는 단일 표시 회사(영업수익 · 영업비용)는 영업비용의 성격별
  비율로 대신하고, CAPEX 가 미미한 회사(자산 경량)는 매출 대비 CAPEX 를 건너뛴다. 재고가 없는 업종은 재고일수를 건너뛴다
- **C1 은 B1 을 기다리지 않는다.** (2026-10-16 결정 12) 경로 ④(B1 의 `mentioned_peers`)와 미래사업 슬롯 근거 ⓑ 는
  B1 산출이 아직 없으면 빈 채로 확정하고, B1 이 도착하면 **「보강 통지」**로 붙인다 — 핵심 표본을 바꾸는 사실이면 통지 정정,
  예비 · 참고만 늘면 통지 보강(「모델링 요청을 받으면」)
- **잔차상관으로 핵심 표본을 자르지 않는다.** 종전의 「값 보기 전에 적어 두었으면 잔차상관
  상위 N 으로 수를 맞출 수 있다」는 예외를 폐지했다. 그 한 줄이 **비싼 층(주간 시세)을 표본
  확정 앞으로 끌어와 갈래 전체를 멈춤의 임계 경로에 올려 놓았고**, 그렇게 얻는 순위는 대개
  잡음이다 — 표본 n 주에서 상관의 표준오차는 대략 1/√n 이고 그 두 배를 밑도는 값은 0과
  구별되지 않는다. 실측(시가총액 612억, 후보 21곳): **결정계수가 20곳이나 0.16 미만**이라
  문턱을 넘는 곳이 6곳뿐이었고 핵심 표본 7·8위가 0과 구별되지 않는 값으로 뽑혔다.
  **0과 구별되지 않는 값을 얻자고 멈춤 앞 임계 경로를 수십 분 늘리고 있었다.**
  수 맞추기는 **슬롯 순서**로 한다. 잔차상관은 **C2 의 사후 점검**으로 남는다 —
  문턱과 문턱 초과 후보 수를 세어 보고하고, 초과 후보가 충분한데 확정 표본과 상위 절반이
  안 겹치면 그 사실을 알린다
- **사람이 「알아서 하라」고 위임해도 규칙이 막다른 길이 되지 않는다.** 배분표가 이미
  기계적으로 답을 주므로 위임 자체가 기본 경로다. 표본이 셋 미만이면 베타 입력 규칙의 무차입베타
  세 값 대조가 성립하지 않으므로 **그 사실을 통지 맨 앞에 적고 진행한다**
  실측: 시가총액 612억 종목의 국내 후보 21곳에서 **결정계수가 20곳이나 0.16 미만**이라
  문턱(160주 → 0.158)을 넘는 곳이 6곳뿐이었고, 핵심 표본 7·8위는 0과 구별되지 않는
  값으로 뽑혔다. **작은 회사일수록 이 자리가 먼저 무너진다.**
  `peer_조립.py` 가 이 문턱과 넘는 곳 수를 표 아래에 자동으로 낸다
  **다른 기준이었으면 얼마였는지를 같이 적어 언제든 뒤집을 수 있게 하고**, 위임받았다는 사실과 날짜를 남긴다
- 모집단은 네 경로로 모은다(+ 조건부 다섯째)
    1. 대상회사와 산업분류가 같은 상장사 전체
    2. 회사가 공시한 사업부문 각각에 대응하는 상장사
       — 사업 서술이 닮은 회사로 보강하려면 `서술유사도.py`(「사업의 내용」 문자 n-gram 코사인 — 결과와 무관한 기준, 선정 아님)를 쓴다(2026-10-21).
         후보 원문 수집(`--받기`)은 사람 허락이 먼저다. 재료 표가 선 뒤에는 `유사기업거리.py` 가 대상과의 강건 거리 열을 붙인다(고르지 않는다)
    3. 아직 매출이 없는 사업영역에 대응하는 상장사
    4. 시장에서 대상회사와 함께 거론되는 상장사
    5. **해외 상장 동종**(2026-10-17 S7-02) — **국내 컷 통과가 핵심 목표의 절반 미만이거나 대상회사 매출의 절반 이상이 수출이면 연다.**
       **완화를 두 단 이상 했거나 핵심 표본의 사업 접점 미확인이 과반이어도 연다**(S7R1-N3 — S9 이월: 「규모는 맞고 사업은 다른」 국내 회사로 핵심이 채워지는
       유형 — 예: 플랫폼 · 게임 · 유통 · 소비재). **도구의 해외 경로는 미국 SEC 신고인(10-K · companyfacts)뿐이다** — 20-F 신고인(시가총액이 안 서는 외국 상장사)과
       미국 밖 상장 동종(일본 · 대만 · 유럽)은 도구 길이 없다. 그 동종이 대표 동종이면 사람이 구해 넣은 주봉(출처를 적는다) + 그 나라 넓은 지수 + 다모다란 매핑표의 재무로
       사람이 재고, 근거에 「도구 밖 — 손 측정」을 적는다
       후보는 다모다란 매핑표에서 대상회사와 **같은 산업 줄**의 미국 상장 회사(`산업베타.py --대상 … --해외후보` · 국내 C1 도구가
       `해외경로` 에 싣는다) · B1 `mentioned_peers` 의 해외 회사 · SEC SIC 스크린이다. 규모대 · 사업 접점 · 슬롯 순서는 같은 규칙으로
       미국 사슬의 C1 단계(`sec_peer_사슬.py --단계 싼층/후보표`)에서 건다(밴드는 대상 매출을 기준일 환율로 환산 — 환율을 적는다).
       C2 가 국내 · 미국 두 사슬을 나란히 돌리고 **`peer_병합.py` 가 한 βU 표로 합친다**(회사마다 그 시장의 지수 · 통화 · 소재국 세율 ·
       창 평균 D/E 를 그대로 싣는다). 실측: 하이닉스 국내 경로는 컷 통과 1곳(삼성전자 ★) · NAVER 는 광고대행 · 오프라인 유통으로 βU 0.29
       (다모다란 같은 줄 1.2~1.5)였다. 참조 모형(하이닉스 βU 1.4869)이 키트 밖 수작업으로 해외 넷을 섞은 방법을 이 경로가 키트에 들인다
  각 후보가 1~5 중 어느 경로로 들어왔는지 표시한다
- **핵심 표본 5~8곳 + 예비 2~4곳.** 넓게 모은 후보에서 이만큼으로 좁힌 뒤 쓴다
    핵심 표본이 셋 미만이면 베타 입력 규칙의 무차입 베타 세 값 대조가 성립하지 않는다 — 그 사실을 알린다
    예비는 핵심 표본 중 재료가 안 갖춰지는 곳을 채우는 자리다.
    올릴 때는 **선언한 기준의 다음 순위를 그대로** 올린다. 골라서 올리지 않고, 들고 난 것을 적는다
    예비가 다 소진되면 후보 전원으로 되돌아가지 말고 **선언한 규모대를 한 단 넓혀** 다음 순위를 받고 그 사실을 적는다
- **좁히는 기준은 값을 보기 전에 선언한다.** 후보 명단이 확정되기 전에 아래를 적어 둔다
    목적       베타용인가 배수용인가 — 배수용이면 적자 회사가 더 빠진다.
               슬롯마다 위험 동종 · 운영 동종 목적 칸을 적는다(위 「슬롯마다 목적 칸 둘」)
    지분 관계   지주·모·자·관계·합작 상대는 하드 제외
    규모대     대상회사 **매출**의 1/5 ~ 5배(자산도 함께 본다). 시가총액 기준 재판정은 C2 의 CP1 이 한다.
               **위험 동종 목적의 시가총액 재판정은 1/10 ~ 10배로 넓게 본다**(S7-02) — 베타는 사업이 닮은 큰 회사가 규모가 비슷한
               다른 사업보다 낫다. 운영 동종(마진 · 재투자) 목적은 종전 1/5 ~ 5배다
               **위험 동종의 규모대는 컷이 아니라 순서 · 표시다**(2026-10-25 C1 규모) — 원문(사업보고서 주요 제품 매출)으로 사업 접점
               「유」 를 확인한 후보는 매출 규모대(C1) · 시총 띠(C2 CP1) 밖이어도 남기고 `규모차이`(매출배 · 시총배)를 적는다. 규모대 컷은
               접점 「미확인 · 무」 후보에만 걸린다(옛 동작 `peer_후보조립_국내.py --규모컷전원`). 실측: 대상이 국내 1위 대형사이면 같은 사업
               국내 상장사가 전부 띠 밑으로 떨어지고 그 자리를 업종이 다른 회사가 채웠다(유니버스 회사 하나 — 같은 사업 셋을 지우고 패널 회사가
               핵심에 들었다). 경로 ② 사업 낱말로 잡혔는데 규모로 떨어진 같은 업종 후보는 `접점확인대상` 과 흔들린 자리(★)에 오른다 —
               사업보고서로 확인해 「유」 면 `--접점` 으로 다시 돌린다. 접점은 슬롯마다 줄 수 있다(`--접점 '{"코드": {"슬롯": "유", "*": "무"}}'`)
    사업 순도   **위험 동종은 해당 사업 매출 비중이 절반 이상인 회사**(S7-02 — 부문 주석으로 확인 · 못 열면 「접점 미확인」).
               사업이 섞인 대형사(그 사업이 매출의 일부)는 예비로 둔다
    사업 접점   **산업분류만으로 들어온 후보를 남길 것인가.** 산업분류는 회사가 등록한
              값이지 지금 무엇을 파는지가 아니다 — 실측: 페라이트 코어 회사가
              「영상·음향기기 제조업(265)」에 등록돼 있어 같은 코드 다섯 곳이 전부
              노래방기기·CCTV 회사였고, **산업분류 시각과 사업부문 시각이 한 곳도
              겹치지 않았다.** 이 항목을 선언에 안 넣으면 사업 접점이 없는 회사가
              잔차상관 순위만으로 핵심 표본에 남는다.
              **다만 이 항목으로 자르려면 그 회사의 사업 서술을 원문으로 확인한 뒤라야
              한다.** 산업분류를 못 믿겠다고 도입한 기준인데, 그 판정을 또 기억이나
              인상으로 하면 못 믿을 것을 못 믿을 것으로 바꾼 것뿐이다.
              실측(CJ프레시웨이 회차): 갈래가 원문 없이 사업 접점으로 사조대림을 빼고
              대상을 넣었는데, **뒤에 온 자식 갈래가 사업보고서 원문을 대조해 그 판정을
              뒤집었다.** 원문을 못 연 후보는 **자르지 말고 「접점 미확인」으로 남긴 뒤
              다른 기준으로 처리한다** — 확인 못 한 것을 「없다」로 읽지 않는다
    사업 단계   매출 발생 여부 · 상장 경과 연수(3년 미만이면 베타 표본이 모자란다)
    슬롯 배분   현재사업 — 부문별 매출 비중에 비례한 자리 수 · 미래사업 — 0~2곳과 그 근거 문장
    슬롯 순서   사업 접점 → 매출 근접도 → 상장 경과 → 자산 (**전부 값과 무관**)
    못 채우면   매출 규모대 한 단 → 중분류 → 접점 미확인 올림 → 그래도 안 되면 표본을 줄임
  **값을 보고 나서 기준을 바꾸었으면 바꾸었다고 적고, 바꾼 기준과 원래 기준의 값을 둘 다 낸다**
- **βU 본값은 유동성 · 대상 자체 · 부문 가중을 본다(2026-10-25 C1 규모).** 주간 수익률이 정확히 0 인 주 > 10% 이거나 1년 일봉 거래량 0 인 날 > 5% 면
  본값에서 뺀다(⑦ — 포함 값 병기 · 얇은 거래는 β 를 아래로 쏠리게 한다 · 문턱은 `βU본값.문턱`). 상장 대상이면 조립기가 **대상 자체 βU(점검값)** 를 늘 싣는다
  (`본값.대상자체` — 5년 주간 회귀 βL 을 창 평균 D/E · 현금으로 벗김 · 본값 중앙값에 넣지 않음 · 사슬에 `--대상 종목,고유번호,이름`). **부문 가중 βU**(`본값.부문가중` —
  C1 슬롯 비중 × 슬롯 중앙값 · 한 곳뿐인 슬롯 · 빈 슬롯 ★)와 **세 겹**(`본값.세겹` — 부문 가중(없으면 전체 중앙값)이 대상 자체와 ±0.20 안이면 그 값, 밖이면
  둘의 가운데 + ★)을 함께 낸다. 3단계 기본값은 기본으로 본값 규칙 그대로이고, 다부문 대형 상장 대상에서 부문마다 동종이 얇을 때 사람이
  `peer_조립.py --기본값규칙 세겹` 을 고르면 세 겹 제안이 `본값.핵심.기본값` 이 된다(옛 값은 `본값.핵심.기본값_본값규칙`). 키트 경로 밖(일본 · 대만 등) 해외 동종은
  숫자를 짓지 않고 「사람 확인 — 블룸버그 등」 자리로 남긴다(C2_상태 `해외동종`)
- **사업 순도는 대상의 슬롯 합으로 잰다 — 원문 확인 도구 `주요제품확인.py`(2026-10-25 FX3-a · 결정 ④).** 위험 동종의 사업 순도 = 후보 매출 가운데 대상이 가진
  사업(슬롯들)에 들어가는 몫의 합 ≥ 절반(`--문턱` 0.5) · 넣는 슬롯은 몫이 가장 큰 하나(위 「사업 순도」 줄의 보완 — 한 슬롯씩 따로 재면 두 사업을 함께 하는 직접
  경쟁사가 어느 슬롯에서도 절반이 안 돼 빠진다). 원문 확인: 기준일까지 접수된 정기 사업보고서 가운데 가장 늦은 것(`[첨부정정]` · `[첨부추가]` 뺌) → 「II. 사업의 내용 —
  주요 제품 및 서비스」 매출 표(XML 격자 · **제품 칸만** — 용도 · 상표 · 고객 칸의 낱말은 제품이 아니다) → `_raw/peers/접점_확인.json`(`--접점` 입력) · `접점_확인_근거.json`
  (접수번호 · 큰 제품 · 몫) · 공용 캐시 `~/.dcf캐시/C1/사업확인/`(다른 회차가 DART 0 콜로 쓴다 — 슬롯 판정은 대상마다 달라 넣지 않는다). 판정 셋 — 「유」 · 「무」(표가
  매출의 60% 이상을 덮고 슬롯 낱말이 맞는 줄이 있는데 합 < 문턱) · 「미확인」(표 못 읽음 · 슬롯 낱말이 한 줄도 안 맞음 — 약어만 쓰는 회사는 `--슬롯낱말`). 사람이 고친
  값은 `--덮어쓰기` 없이 바꾸지 않는다. **확인 모드** — `--접점` 에 「유」가 하나라도 있으면 핵심은 「유」로만, 예비는 남은 「유」 다음 같은 업종 대분류 「미확인」 만,
  컷을 지난 「미확인」은 `접점확인대상`, 넓히지 않는다(옛 동작 `--미확인채움`). 원문 「유」는 경로 ① · ② · ④ 밖이어도 경로 「확인」으로 모이고, 업종 코드가 다른 같은
  사업은 `--추가업종`. 예비에 업종 대분류가 다른 미확인은 올리지 않는다(`내린후보`) · `--예비 0` 이면 비운다. 고정 핵심 · 예비의 슬롯은 접점 「유」 슬롯 → KIND 주요제품
  낱말 → 비중 큰 슬롯(`슬롯추정`). 차례: 1차 조립 → `주요제품확인.py --후보 _raw/peers/핵심표본_초안.json` → 조립 `--접점 _raw/peers/접점_확인.json`.
  실측: 카메라모듈 대상에서 카메라 34% + 기판 20% = 54% 인 직접 경쟁사가 「유」가 됐다(한 슬롯씩 재던 판에서는 빠졌다)
- **사업 확인 「유」는 제품 줄의 머리가 슬롯 사업일 때만(2026-10-25 FX4-P — C2 다시 셈 1조 · 2조 · 3-5 · 4-1 · 위 줄을 지우지 않고 보완한다).**
  ① **머리 맞춤** — 제품 줄 이름의 마지막 명사(머리)가 슬롯 낱말일 때만 맞는다. 슬롯 낱말이 수식어 자리에만 있으면 맞지 않는다(「선박용 크레인」 · 「경승용차 밋션」 ·
  「카메라모듈에 탑재되는 부품」). 두 글자 낱말이 네 글자 이상 합성어 끝에 붙은 경우는 종전대로 맞춘다(「반도체패키지기판」 → 기판). **넓은 낱말**(광학 · 건축 · 선박 ·
  자동차 · 전자 · 화학 · 의료 · 디스플레이 등)은 머리일 때만 맞는다(「광학필름」 ≠ 카메라)
  ② **제외 몫** — 머리가 부품꼴(부품 · 부분품 · 구성품 · 기자재 · 소재 · 원료 · 자재 · 내외장재 · 장비 · 금형 등)인 줄, 유형 칸이 「부품 · 소재 · 원재료 · 상품」인 줄,
  사업모형 낱말(대행 · 미디어렙 · 위탁생산 · CDMO · OEM · ODM · 유통 · 도매 등)이 붙은 줄은 순도에서 빼고 「제외 몫」으로 센다. 슬롯 자체가 부품 사업이면(슬롯 낱말에
  「부품」) 부품꼴은 제외가 아니다. 「순도 합 + 제외 몫」이 문턱을 넘으면 「무」로 자르지 않고 「미확인(사업 모형)」으로 남긴다. 같은 사업을 공급사 자리에서 하는지
  완제품 자리에서 하는지는 사람이 가린다. 매체 · 소매 모형(신문 · T커머스 · 미디어커머스)도 낱말로 못 가르므로 근거 줄을 보고 사람이 가린다
  ③ **슬롯 낱말 더함은 설정 파일** `스크립트/유사기업_사업확인설정.json` 에 둔다(카메라 → CM · CCM · 카메라 모듈 / 건설 → 도급 · 분양 · 공사 · 시공 / 커패시터 → MLCC /
  기판 → PCB). 회사 이름은 넣지 않는다
  ④ **합계 줄 겹침** — 덮은 몫이 110%(`합계겹침문턱`)를 넘으면 몫을 합으로 나누고 까닭에 「겹침」을 적는다(합계 · 소계 줄이 이중으로 잡힌 표)
  ⑤ **「유」의 근거 줄** — 근거 줄을 셋까지 화면 · `근거` 칸 · `접점_확인_근거.json` 의 `유근거줄` 에 싣고, 제외 몫은 `제외몫` 칸에 싣는다. 사람이 바로 보게 하려는 것이다
  ⑥ **판단대장의 「뺌」도 다시 본다** — 까닭이 순도 · 접점 · 사업인 회사는 `--후보` 확인 대상에 넣는다. 한 슬롯씩 잰 옛 순도로 빠진 직접 경쟁사가 슬롯 합 순도로 돌아올 수 있다
  ⑦ **사람 값 보존 · 출처 곁 파일** — `접점_확인.json` 꼴은 그대로다. 값마다 출처를 `접점_확인_출처.json` 에 적는다(`도구` · `사람`). 「미확인」 · 빈 값은 사람 판단이
  아니므로 도구가 덮는다. 지난 도구값과 다른 「유」 · 「무」는 사람 값으로 보고 `--덮어쓰기` 없이 바꾸지 않는다
- **확인 모드 조립은 사람 판단을 뒤집지 않고 컷은 지킨다(2026-10-25 FX4-P — `peer_후보조립_국내.py` · 위 「확인 모드」 줄의 보완).**
  ① **몫을 넘는 「유」**(2조 · 3-9 · 4-5) — 원문 「유」가 슬롯 핵심 몫보다 많으면 기본은 핵심을 늘리고 늘어난 행에 `몫넘침` 표지를 단다. `--몫넘는유 예비` 면 예비로,
  `--몫넘는유 버림` 이면 `몫밖_유[]` 에 남긴다. 어느 쪽이든 「유」를 말없이 버리지 않는다(`--예비 0` 이어도 넘친 「유」는 남는다)
  ② **슬롯 없는 「유」는 집 슬롯에만**(2조) — 슬롯 없이 문자열 「유」로 준 회사는 집 슬롯(KIND 주요제품 낱말이 가장 많이 맞는 슬롯)에만 넣는다. 다른 슬롯에서는
  「사업 접점 — 다른 슬롯」으로 탈락시키고, 빈 슬롯을 채우려고 옮기지 않는다. `--대조판 옛핵심표본.json` 을 주면 사람 판단 판과 핵심 · 예비가 다를 때 경보를 낸다
  ③ **상장 경과 컷은 확인 모드에서도 지킨다**(4-3) — 「유」는 규모대만 넘는다. 상장명부에 없는 「유」는 공시 패널 첫해로 경과를 재고, 패널에도 없으면
  「확인 불가 — 상장일 모름」으로 탈락시킨다
  ④ **대상의 상장 종속회사는 뺀다**(4-4) — `_raw/dart_수시공시목록.json` 의 「상장종속」 회사는 「목적·지분 — 대상의 상장 종속회사」로 탈락시키고 `대상상장종속` 에 적는다.
  `--지분` 으로 「제외」를 거짓으로 주면 사람이 되살린다
  ⑤ **모자 관계 의심**(3-8) — 한 「유」 회사 이름이 다른 「유」 회사 이름의 앞머리면(두 글자 이상) `중복의심` 에 적고 ★ 를 단다. 빼지는 않는다. 지분 관계표로 모회사를
  자동으로 빼는 일은 남은 일이다(이름 앞머리는 신호일 뿐이다)
- **사업 모형 일치(2026-10-25 FX5-P — 총괄 결정 「스스로 판단」 ②).** 같은 제품을 팔아도 생산 모형이 다르면 위험이 다르다(팹리스와 IDM — 영업 레버리지 ·
  투자 주기). 대상의 생산 모형(A3 유형: 위탁 생산 → 위탁 · 설비 집약 제조 · 조립 · 경공업 · 합작 생산 → 설비)과 후보의 생산 모형이 다르면 **핵심에서 예비(대조)로
  내린다**(`peer_후보조립_국내.py` `모형반영` — 판단 반영 뒤). 제조 생산 모형이 아닌 대상은 대조하지 않는다. 합작은 설비 위험을 나눠 지므로 설비 쪽이다(`모형묶음기본`).
  후보의 생산 모형은 `주요제품확인.py` 가 C1 확인으로 받은 사업보고서 원문으로 가른다(`_raw/peers/생산모형.json`).
    위탁     회사를 주어로 한 「팹리스 업체로서」 · 「생산설비가 없」 · 「전량 외주 생산」 문장(업계 · 고객 설명 문장과 사업부 하나의 문장은 세지 않는다)
             + 요약재무 유형자산 ÷ 매출 < 0.40, 또는 문장 없이 < 0.08 · 생산능력 표 없음(약함)
    설비     유형자산 ÷ 매출 ≥ 0.40, 또는 생산능력 · 가동률 표 + ≥ 0.20(약함)
    미확인   그 밖(표시만)
  문턱은 `유사기업_사업확인설정.json` 「생산모형」(없으면 도구 기본값). 사람 판단이 먼저다 — `--고정핵심` 은 모형이 달라도 두고 ★, 사람 값은 `--생산모형` 또는
  `생산모형.json` 의 「출처」: 「사람」, 대상 모형은 `--대상모형 위탁|설비|끔`. 실측: 위탁 생산 대상의 후보 가운데 설비 회사(IDM · 후공정)는 예비로 내려가고 위탁 회사 둘이
  남았다. 업계 설명 문장(「팹리스 고객사」 · 「IDM 업체에서 팹리스 업체까지 고객군」)은 세지 않았다
- **넓은 표본은 버리지 않는다 — 참고 밴드로 남긴다.** 좁힌 표본의 βU 와 넓은 표본(재료 완비 전원)의 βU 를
  **표본 수 · 중앙값 · 범위로 나란히** 보고하고, **그 차이가 표본 선택의 불확실성이다**라고 적는다.
  어느 쪽이 옳다고 말하지 않는다
- **성숙 동종 관측 영업이익률은 핵심 표본 가운데 운영 동종으로 잰다**(미래사업 슬롯 회사는 빼고 · 종착값 · 자체검사 ⑥ · ㊼ 의 재료).
  범위와 함께 **표본 수와 중앙값**을 적어 「몇 곳으로 잰 범위인가」가 보이게 한다.
  넘길 때 관측 칸마다 `핵심: true/false` 를 적으면 자체검사가 그 선언대로 범위를 잰다.
  넓은 표본으로 잰 범위는 참고 밴드로만 붙인다
- 자른 회사와 사유는 유사기업-선정 스킬의 `references/탈락사유_분류.md` 넷 중 하나로 적는다.
  **규모대·목적으로 자른 것은 대개 「4. 목적 불일치」다** — 사업이 안 닮아서가 아니다
- 자동 분류 목록만 쓰지 않는다. 시가총액 상위에 치우친다
- **국내 상장사 전수는 한 곳씩 부르지 않는다.** 100곳씩 묶어 받는 창구가 따로 있다.
    python 스크립트/dart_peer_screen.py --year 2025
  한 곳씩 부르면 약 2,500호출이라 중간에 연결이 끊기고, 묶으면 26호출에 1분이면 끝난다
- **국내 C1 의 조인 · 컷 · 순위는 `peer_후보조립_국내.py` 가 한다**(손으로 조립하지 않는다 — 회차마다 컷 기준이 조용히 달라진다).
    python 스크립트/peer_후보조립_국내.py --대상 {종목코드} --연도 {직전 연간} --기준일 {평가기준일} \\
        --경로2키워드 … --슬롯 "부문:비중:키워드" … --목적 위험동종,운영동종
    (유사기업 쪽 `--기준일` 은 모두 평가기준일 T 다 — 종가 · 시가총액 · 주식수 · 베타 창 끝 · 환율 · 상장 경과. 국내 사슬의 `--년도 · --보고서` 는 대상 재무기준일 F 의 보고서다)
  기본 규모대는 위 선언과 같은 **1/5~5배**(`--규모배수 5` — 미국 `sec_peer_사슬.py` 와 같다). 부문 비례 슬롯은 `--슬롯` 을 여럿 준다.
  산출(`_raw/peers/핵심표본_초안.json`)의 꼴은 `가정_스키마.md` 「갈래 산출물」의 **`핵심표본.json`** 이 정본이다 — 회사마다
  종목코드 · **고유번호**(국내 — 비면 도구가 corpCode 로 푼다) · 시장 · 슬롯 · **목적** · 경로 · 사업접점. 뒤 도구(사슬 · `peer_운영지표.py`)가
  고유번호로 DART 를 부르므로 이 칸이 비면 운영 지표가 통째로 빈다(실측 펄어비스 옛 표본: 10곳 전부 「DART 를 부를 수 없음」)
- **세 층을 두 갈래에 나눠 싣는다 — 비싼 층은 멈춤 뒤다.**
  **병목은 전송이 아니라 숙고였다.** 실측(릴리, 후보 59곳): 옛 C 갈래 55분 중
  **10초 이상 멈춤이 2,725초(82.7%)**, 최장 멈춤 약 7분 — **전송은 6~11%뿐**이다.
  도구가 깔린 빈 폴더에서 전 층 + 조립은 국내 1분 안쪽·미국 19곳 약 10분에 끝난다.
  **회차 실측과의 차이는 전부 호출과 호출 사이의 시간**이라, 층을 줄여서는 안 풀리고
  **층을 어느 갈래에 싣느냐**로 푼다
    싼 것   주요계정(매출·영업이익·자산·부채·자본)          **후보 전원** · **C1** — 100곳 묶음 26호출 1분
    중간    주식수·자기주식·기업개황·종가 1점 → **시가총액**  컷 통과분 20곳 안팎 · **C2 · CP1**
    비싼 것 **5년 주간 시세·베타 회귀·잔차상관·companyfacts 전체 · `운영지표`**  **C2** — CP2(핵심+예비) 먼저, CP3(넓게) 나중
  **C1 은 싼 층 하나만 만진다.** 종전에는 중간 층까지 싣고 2차 컷을 걸었는데,
  **시가총액 한 칸이 중간 층 전체를 멈춤 앞으로 끌어왔고 함정의 대부분이 거기 붙어 있다** —
  ADS 배율(TSM 5배·ONC 13배) · 수권주식수 오인(2.6배) · 묵은 주식수. 옛 최장 단일 멈춤
  약 7분도 그 자리였다. **함정 밀도가 가장 높은 층을 임계 경로에서 뺀다.**
  컷은 싼 층 재료만으로 건다(목적·지분 관계·**매출·자산 규모대**·사업 단계).
  **시가총액 기준 규모대 재판정은 C2 의 CP1 이 하고, 뒤집히면 통지 정정을 낸다.**
  **종전의 「잔차상관으로 자르려면 시세가 있어야 하는 모순」은 자르는 규칙을 바꿔서 풀었다** —
  슬롯 순서가 값과 무관하므로 **표본 확정에 시세도 시가총액도 필요 없다**.
  기업개황은 한 번에 한 곳씩만 답하므로 전수로 부르면 같은 자리에서 또 끊긴다
- **C1 에는 단단한 벽시계 상한이 있다 — 국내 8분 · 미국 10분.**
  문서 열람 6건 · 웹 검색 8회. 중간 층이 C2 로 빠지면서 종전(12/15분)에서 줄었다. 실제로 몇 분·몇 건·몇 회를 썼는지 `예산실측` 에 적는다.
  **상한을 넘겨야 할 이유가 생기면 넘기기 전에 사람에게 알린다. 사후에 적지 않는다.**
  상한에 닿으면 **채워진 만큼으로 넘긴다** — `상한 도달 · N분 사용 · 미완: …` 을 달아서.
  **불완전한 명단은 멈춤을 막지 않는다. 명단이 아예 없을 때만 막는다**(중간 층 전부 실패 등).
  빠진 것은 사람에게 보이는 순간 정보가 되지만, 늦는 것은 아무에게도 정보가 아니다.
- **B 갈래도 둘로 갈랐다 — B1(멈춤 앞) · B2(심화). (2026-09-13)**
  **상한이 시간이 아니라 문서 수에서 걸렸다는 것이 실측이다** — LG엔솔 4.5분/4건, 한화오션 6분/4건.
  둘 다 (당시) 벽시계 7분을 남기고 문서 4건에서 멈췄다. 그러니 **시간을 늘리는 것은 처방이 아니다.**
  늘릴 것은 문서 수이고, 문서를 늘리면 시간이 늘고, B 는 멈춤을 막으므로 사람이 더 기다린다.
  그래서 B1 의 상한은 **국내 8분 · 미국 10분 + 출처 종류 체크리스트**(핵심 동인마다 독립 출처 둘)다 — 문서 건수 상한을 걷었다.
  (2026-10-24 국내 12분 — 축의 숫자를 주는 공시 표(가격변동추이 · 생산실적 · 수주상황)를 웹보다 먼저 읽게 하면서 8분에 안 들어갔다 · 실측 HPSP 13.5분)
  **C1/C2 와 같은 해법을 쓴다** — 멈춤 문항이 쓰는 것(축 후보 · 신뢰도 강/보통/약 · 갈래 제안)은 B1 에 남기고,
  깊은 재료(시장 분모 정의 · 판가 · 전가)는 B2 로 옮겨 **사람이 통지를 읽는 창**에서 받는다. **공장별 능력 · 단위 투자비 ·
  리드타임은 F(투자능력)의 몫으로 옮겼다**(2026-10-16).
  **잇는 방법이 셋이다.** ① B1 이 못 본 것을 `심화_큐` 로 넘겨 B2 가 처음부터 다시 찾지 않는다
  ② B2 의 체크포인트가 후속 단계와 일대일이다(CP2→시장 분모와 점유율 대조 · CP3→판가 · 전가. 옛 CP1(능력)은 F 로 갔고 이름은 그대로 둔다)
  ③ 합치는 것은 사람도 에이전트도 아닌 `스트림병합.py` 이고, 갈리면 **고르지 않고** 모순 장부 M-09 로 올린다. B2 가 신뢰도를 올린 축만 B2 값을 쓰고 B1 은 `…_B1` 에 남는다(W18).
  B2 는 축을 지우지 못하지만 **「축 추가 통지」**로 더할 수는 있다(결정 11).
  **B1 상한을 C1 과 같게 둔 이유** — 멈춤 도달 시각은 가장 늦은 것이 정하므로, C1 보다 짧게 두면
  그만큼이 그냥 버려진다. 국내 8분·미국 10분.
  **심화가 안 왔는데 판매량 경로를 형식만 세우지 않는다.** `판매량산정 = 능력` 인데 라인 능력의 출처(F · B2)가 비어 있으면
  그 매출 구분은 증가율 경로로 두고 「심화 없이 세움」을 적는 것이 옳다 — **능력 경로의 값어치는 출처에 있지 형식에 있지 않다.**
  (v12 판에서는 자체검사 ㊱ 이 이 자리에서 울었다 — v13 에서 ㊱ 은 비었다)
  **왜 상한을 두는가** — 옛 B 갈래에는 벽시계 7분이 있어서 7분에 끝났고, 옛 C 갈래에는
  시간 상한이 한 줄도 없어서 55분까지 갔다. 「가장 오래 걸린다」는 **관측**을 다섯 번 적는
  동안 그것을 **규칙**으로 바꾼 적이 없었다. 그 사이 실측 교훈은 전부 멈춤 앞 프롬프트에
  덧붙어 임계 경로를 늘렸다. **새 교훈이 생기면 먼저 C2 에 붙일 수 있는지 본다**
- **B 갈래 · 수집 보강(2026-10-24 W15 · W17)**
  **B1 은 축의 숫자를 주는 공시 표를 먼저 읽는다(2026-10-24).** 재무제표 · 부문 매출 분해는 여전히 A2 몫이다. 판가 · 물량 · 가동률 · 수주잔고를
  사업 · 반기보고서의 「주요 제품 등의 가격변동추이」 · 「생산능력 및 생산실적」 · 「수주상황」 표(미국은 10-K Item 7 · 10-Q 핵심 지표 표)가 주면
  웹보다 먼저 읽고 축 `근거범위` 의 첫 출처로 쓴다. 실측(LG이노텍) — 축 신뢰도를 「강」 으로 올린 재료가 B2 가 뒤늦게 읽은 그 표였다. 그래서 B1
  상한을 국내 8분에서 12분으로 늘렸다(HPSP 13.5분 실측 — 공시 읽기 + 리포트 PDF 3건).

  - **PDF 는 `python 스크립트/pdf글.py`** — PyMuPDF 먼저 · pdftotext 다음 · 깨짐 판정(한글 글꼴 표 없는 꼴) · 둘 다 안 되면 「본문 못 읽음」(요약에서 축 · 출처 성격 「요약기사」).
  - B1 산출에 `리포트[]`(발행사 · 작성자 · 발행일 · 식별자 · 열람 · 가져온_축) · `IR[]`(종류 · 분기 · 날짜 · 열람 · url) — 숫자 · 목표주가 · 투자의견은 적지 않는다.
    **조사축적(W14)은 출처 as-of 를 `리포트[].발행일` · `IR[].날짜` 에서 먼저 읽게 한다**(W14 결과 「남은 것」 둘째 줄 — 이 칸이 그 구조화 칸이다).
  - 축의 `근거범위_밴드`[표현] — 밴드로만 말한 변동률. 스트림병합이 밴드사전(`표현실현.밴드` · LSD/MSD/HSD 별칭)으로 숫자 범위에 잇고 `[밴드 변환]` 딱지
    (합본 `근거범위_밴드변환`). 사전에 없는 표현은 「못 옮김」 으로 남긴다.
  - 스트림병합 — `scenario_axes` 는 이름이 같으면 같은 축(출처가 달라도 한 줄 · B2 는 `보강_B2` 로).
  - **스트림병합(2026-10-24 W18 · 2026-10-25 총괄).** B2 가 신뢰도를 **올린** 축은 신뢰도 · 까닭 · 독립출처수 · 근거범위를 축 칸에 올리고 B1 값은
    `신뢰도_B1` · `근거범위_B1` 에, 올린 사실은 `보강_올림` 에 둔다 — 「B1 칸은 덮지 않는다」(규칙 ①)의 예외다. 실측(하이닉스 F · B2): B1 이 쓴
    기준일 뒤 콜 표현이 실적과 어긋났고 B2 가 반기보고서 표현으로 바로잡았다. 내리거나 같은 등급의 보강은 종전대로 `보강_B2` 에만. 메타 칸(갈래 ·
    회사 표기 · 도구 · 시각 · 평가기준일)은 견주지 않고, 평가기준일이 갈리면 `평가기준일_갈림` 으로 따로 경보한다. 두 국면이 같은 대상을 각자 적은
    충돌은 한 줄로 묶는다. `근거범위_까닭` 을 적은 빈 축은 경보가 아니라 정보 줄이다.
  - **독립 리서치(2026-10-25 결정).** 국내 회사는 출처 종류 체크리스트에 「독립 리서치(한국IR협의회 기업리서치센터)」 가 있다 —
    `python 스크립트/kirs_리포트.py 받기 --종목 <6자리> --기준일 <평가기준일> --게시판 모두`(기준일 앞 최근 1건 · 같은 파일이 있으면 다시 받지 않음 ·
    요청 간격 1.5초 · 5xx 재시도 셋 · 403 · PDF 가 아닌 응답이면 멈추고 까닭을 `멈춤` 에). 산출 `_raw/리포트/KIRS_<종목>.json`(「KIRS리포트/1」 —
    발행기관 · 목록[식별자 `KIRS-<게시판>-<번호>` · 제목 · 작성자 · 발행일 · pdf · 기준일뒤 · 파일이름에종목명없음] · 받음 · 커버리지). B1 은 받은 보고서를
    `리포트[]` 에 발행사 「한국IR협의회 기업리서치센터」 · 작성자 · 발행일 · 식별자로 한 줄씩 적는다. `파일이름에종목명없음: true` 는 여러 종목을 한 파일에
    담은 산업 보고서일 수 있다 — 그 회사 대목만 읽는다. 기본은 최근 1건이고, 앞뒤 두 보고서를 견줘 「고친 칸이 축」 을 볼 때(B2 심화 큐)만 `--최근 2`.
    **PDF · 글은 회차 `_raw/리포트/` 에만 둔다** — 보고서 끝 고지가 무단 복제 · 배포를 금한다(공용 캐시 · 배포 묶음에 넣지 않는다 · `조사축적.py` 는 이 폴더를 줍지 않는다).
    목록 JSON(본문 없는 메타)을 B1 재료로 공용 캐시에 쌓는 일은 다음 조사축적 묶음에서 한다.

- **고유번호 대조표에는 상장이 폐지된 회사도 종목코드를 단 채 남아 있다.**
  약 3,986건 중 1,400건이 그렇고 불러도 데이터가 없다. `modify_date`가 오래된 것은 빼고
  부르되 — **그 날짜는 상장 상태가 아니라 정보 갱신일이라 살아 있는 회사도 걸러질 수 있다.**
  스크립트가 남기는 `필터제외_고유번호.csv` 에 유사기업 후보가 있으면 `--codes` 로 따로 받는다
- **연결로 요청해도 별도 행이 섞여 온다.** `fs_nm`을 보고 골라낸다.
  첫 행을 그냥 집으면 어떤 회사는 연결, 어떤 회사는 별도가 들어가 표가 조용히 섞인다
- **표시통화가 원화가 아닌 회사가 있다.** 금액을 그대로 나란히 놓지 않는다.
  환산하면 적용 환율과 기준일을 적는다. 비율 지표는 통화와 무관하다
- 수집 단계에서 후보를 임의로 탈락시키지 않는다.
  조회에 실패한 티커는 실패했다고 적는다. 조용히 빼지 않는다
- **사업이 가장 닮은 회사가 전부 비상장일 수 있다.**
  네 경로가 모두 상장사를 전제하므로 이때는 「사업 유사성」과 「베타를 구할 수 있는가」가 충돌한다.
  **둘 중 하나를 조용히 버리지 않는다.** 비상장이라 뺀 회사를 이름으로 적고,
  대신 무엇으로 모집단을 넓혔는지와 그렇게 넓혀서 무엇이 닮지 않게 되었는지를 함께 적는다
- 붙일 재료
    규모: 평가기준일(T) 종가 × 평가기준일 유통주식수(자기주식 차감 — 못 구하면 발행주식수 사용 기재).
          통화가 다르면 환산하고 적용 환율과 기준일을 명시
    시장 동조: 5년 주간 로그수익률 기준 단순상관과 잔차상관을 **둘 다**(베타 입력 규칙의 회귀 창과 같다).
              표본 수를 함께 적는다. 시장지수는 그 나라 넓은 시장 지수다(상장시장 지수는 대안 사양).
              **잔차상관에는 잡음 문턱을 같이 낸다** — 표본 n 주면 대략 1/√n 이 상관의
              표준오차이고, 그 두 배(2/√n)를 밑도는 값은 0과 구별되지 않는다.
              문턱을 넘는 후보가 몇 곳인지 세어 적는다
    성장·수익성: 매출·순이익 2개년 CAGR, 영업이익률, 부채비율, PER, PBR
    `운영지표`(운영 동종): 매출총이익률 · 판관비율 · 연구개발비율 · 매출 대비 CAPEX · CAPEX 대비 상각 · 매출 대비 유형자산 ·
              매출채권 · 재고자산 · 매입채무 회전일수 · 정상 영업이익률 · 유효세율 — C2 가 비싼 층 재무제표에서 낸다
- 산출이 불가능하거나 값이 발산하면 **확인 불가**로 적는다.
  숫자를 만들어 채우지 않는다
- **재료가 다 갖춰진 후보가 몇 개인지 세어 보고한다.**
  셋 미만이면 베타 입력 규칙의 무차입 베타 세 값 대조가 성립하지 않으므로
  그 사실을 알리고, 자료를 못 구해 빠진 후보를 다시 나열한다
- 원자료의 출처와 기준일을 남긴다
- 정리는 잔차상관 내림차순 표 하나로. **핵심 표본·예비·그 밖을 표에 표시한다.**
  이어서 네 시각별로 어느 후보가 상위에 오는지만 나열한다
- **선언한 컷 기준(선언 시각 포함)을 보고 맨 앞에 싣는다.**
  그 아래에 **C1**: 경로별 후보 수 → 싼 층 컷 → 핵심 표본 + 예비 수,
  **C2**: CP1 통과 수 → 재료 완비 수 → **비싼 층을 CP2·CP3 에 각각 몇 곳에 돌렸는지**를 적는다
- **종목코드를 기억으로 적지 않는다.** 회사 이름으로 CORPCODE를 역조회해 얻은 코드만 쓰고,
  받아 온 회사명이 찾던 이름과 같은지 대조한다. **코드 한 자리가 틀리면 다른 회사가 조용히 들어온다**
- **상장일이 5년 안이면 회귀 창을 다 못 채운다.** 있는 기간 전부를 쓰되 최소 156주(3년)이고, 표본 수를 적는다.
  3년도 안 되면 그 회사를 뺄지 짧은 표본으로 갈지 밝힌다

**20-F 등록인(외국계 상장사)은 시가총액을 XBRL 만으로 못 만든다.** XBRL 주식수는
보통주 수인데 미국 상장 라인은 ADS 라, 20-F 표지의 ADS:보통주 비율을 먼저 확인해야
종가 × 주식수가 성립한다. **멀티클래스 회사도 함정이다** — dei 태그가 한 클래스만
주는 회사(PINS·RDDT류)는 클래스를 합산했는지 확인하고, 못 하면 확인 불가로 적는다.
**시가총액의 분모는 자기주식을 뺀 유통주식수로 통일한다** — 대상회사도 유사기업도 같다.
유통 정보를 못 구한 유사기업은 발행주식수를 썼다는 사실을 적는다. 못 구하면 시가총액을 확인 불가로 적고 그 회사는 D/E 계산에서
빠진다. 외국계 대형사가 유사기업의 중심인 업종(자동차·반도체)에서 표본이 크게 준다 —
재료 완비 회사 수를 함께 보고한다.

**유사기업(C1 · C2) — 경로 · 파일 이름 한 규칙(2026-10-24 W15).**
- **명단 경로는 `피어경로.명단경로`** — 이름 · 작업 폴더 기준(`_raw/peers/x.json`) · 절대 경로 셋 다 같은 파일. `peer_조립_us` · `peer_기준일종가` ·
  `sec_peer_screen` · `sec_peer_사슬` 가 같은 함수를 쓴다(종전 이중 붙임 · 이름만 받기).
- **기준일 종가 캐시 이름은 `종가_YYYYMMDD.json` 하나**(`피어경로.종가파일`) — 기준일을 어느 꼴로 줘도 같다. 읽는 쪽은 옛 꼴(`종가_YYYY-MM-DD.json`)도
  합쳐 읽는다(`피어경로.종가읽기`). `peer_기준일종가` 도 사슬 `--캐시`(`DCF_PEER_CACHE`)를 따른다.
- **사슬 싼층은 frames 매출이 없는 후보를 규모로 먼저 거른다** — 대상 자산(frames)의 1/참고밴드배수~참고밴드배수 · 장외(미국 거래소 비상장) 뺌 · 자산 모르면
  거래소 상장만 · 상한 `--보충상한`(40). 뺀 곳은 `_raw/peers/싼층_보충뺌.json`. `--보충전부` 면 종전처럼 전부. 대상은 `--대상` 또는 `_raw/peers/대상.json`.
- `sec_외화개념` 은 곳마다 따로 — 메타 · cik 가 없는 곳은 건너뛰고 `fx_실패.json` 에 까닭(한 곳이 큐 전체를 멈추던 결함).
- 사업발췌는 같은 보고기간의 원본 10-K · 20-F 를 정정본(/A)보다 먼저 연다(정정본에 Item 1 이 없는 일이 흔하다).
- **해외 동종 경로 ⑤ 는 매핑 줄의 전 세계 회사**(`산업베타.세계후보`) — 회사마다 `SEC`(미국 상장 · SEC 신고(ADR · 20-F) · SEC 명부(장외) · SEC 밖)와
  `B1거론` 을 단다. SEC 명부는 `~/.dcf캐시/C1/sec_company_tickers_exchange.json`(SEC 공개 파일 · 연락처 환경변수가 있을 때 한 번 받는다). 차례 = B1 거론 →
  SEC 신고 외국 회사 → 미국 상장(거래소 층) → 장외 → SEC 밖. SEC 밖은 `해외경로.SEC밖` 에 참고로만(위험 동종은 다모다란 지역 산업 βU 대용 표지 ·
  운영 동종은 그 회사 공시 · IR). 사명 열쇠가 같은 다른 회사(동명)가 섞일 수 있다 — C1 이 사업 서술로 확인한다.
- **경로 ② 낱말 하나로만 들어왔고 업종 대분류가 대상과 다른 후보(사업 접점 「유」 아님)는 정렬 맨 뒤** — 다른 후보로 핵심을 먼저 채운다.
- βU 본값 — 본값에서 빠진 곳은 모두 까닭과 함께 싣는다(βU 를 못 세운 곳 포함). 캡티브 금융 동종이 둘 이상 빠지면 「제조 부문 βU(본선 판단) 또는 산업 βU 대용」 문장.

**핵심표본은 한 함수로 읽는다(2026-10-24 W16).** C1 `핵심표본.json` 의 `핵심[]` · `예비[]` · `운영동종전용[]` 이 정본이고 `컷통과전체` /
`컷통과_전체` 는 그 밖의 회사에만 쓴다(문자열이면 「컷통과」). 미국 βU(`peer_βU_us`) · 국내 조립(`peer_조립`) · 두 사슬의 운영 단계 · 국내
종가(`peer_기준일종가_국내`)가 모두 `스크립트/핵심표본읽기.py` 의 `구분표` · `명단` · `운영명단` 을 쓴다. 종전에는 미국 βU 가 `컷통과전체[].구분` 만
읽어 그 칸이 비면 핵심 묶음이 비고 본값 0곳 · 산업 βU ★ 로 떨어졌다(유니버스 조사 미국 회사 대부분). βU 본값 표본 = C1 핵심, 예비는 「포함」 칸.
βU 산출 머리 `본값.판정` · `본값.기본값` 에 핵심 판정을 올리고, 핵심 묶음이 비면 `경보` 에 까닭을 적는다.

**캡티브 금융 판정은 계약부채 · 선수금을 뺀 부채로 잰다(W16).** 「차입 미포착 · 캡티브 의심(D ÷ 부채 < 5% · 부채 ÷ 자산 > 50%)」 이
수주 산업(조선 · 방산 · 건설 — 선수금 · 계약부채가 부채의 대부분)을 오탐했다. 국내는 `dart_fs_all` 이 `계약부채선수금`(계약부채 · 선수금 ·
초과청구공사 · 공사선수금 · 선수수익)을 `전체재무_추출.csv` 에 더 적고, 미국은 companyfacts 의 ContractWithCustomerLiability · CustomerAdvances ·
DeferredRevenue 를 읽는다. 값이 없으면 종전 판정 그대로다.

**국내 후보 조립의 판정 넷(W16).** ① 대상 등록 업종이 지주 · 금융(KSIC 64…)이면 경로 ① 을 끈다(`지주대상` · ★ — 연결 매출 최대 부문의
업종을 `--업종코드` 로) ② 경로 ② 낱말이 가장 많이 걸린 업종(4자리)이 등록 업종과 다르면 `업종제안` · ★ — 자동으로 바꾸지 않는다 ③ 경로 ① 로만
들어왔고 주요제품 낱말이 대상 · 경로 ② 키워드와 하나도 안 겹치면 `낱말무`(경로 ② 키워드를 선언했을 때만 · 정렬 뒤로) ④ 이전상장(코스닥 →
유가증권)은 상장 경과 컷에서 자르지 않는다 — 공용 기저율 패널에 상장일 해보다 앞선 행이 있으면 그전부터 상장된 회사다.

**해외 경로 ⑤(W16).** 다부문 회사는 `--해외산업 "줄;줄"` 로 다모다란 산업 줄을 부문마다 더하고, B1 이 거론한 회사가 매핑 줄 밖이면 SEC 명부에서
사명으로 찾아 맨 앞에 둔다(`경로: ④⑤`). 사업 접점 미확인 과반만으로 열렸으면 `열림근거: 약함`.

**미국 사슬(W16).** 싼층은 meta 를 받기 전에 frames 자산으로 규모를 거른다(`싼층_메타전거름.json` — 경로 ② · ④ 와 자산 모르는 후보는 남긴다).
대상이 대형이면 frames 자산이 없는 외국 · 소형 신고인은 보충에서 뺀다. `sec_concept` 는 곳마다 실패를 적고 계속(`cc_실패.json`).
후보표의 대상 매출은 국내 대상이면 공용 C1 캐시 매출(원) ÷ 기준일 환율, frames 연도가 대상의 최신 연차와 어긋나면 concept 최신 연간
(`대상매출출처`). 명단은 `티커` · `ticker` · `Ticker` · `tickers[]` 를 받고 국내 줄은 뺀다 · 한 곳도 못 읽으면 받는 꼴을 알리고 멈춘다.
운영 단계는 `--tickers` 를 그대로 · 핵심표본이면 운영 동종(미국)만. 비싼 층은 `--세율표`(소재국 세율)를 조립 · βU 에 넘긴다.
`sec_표지주식수 --기준일` 은 기준일 무렵 보고서의 표지를 읽는다(최신 10-Q 가 아니라).

**국내 사슬(W16).** 명단 경로는 `피어경로.명단경로` 한 규칙(조립 · 종가에도). 운영 단계는 핵심표본이면 운영 동종(국내)만.
`peer_병합` 은 입력마다 `핵심수` 를 적고 한 입력의 핵심이 0곳이면 `병합경보` · 대상 티커는 `산업베타.티커정규`(KRX: · KOSE: · A 접두 · 숫자만).

**조사 단계 도구(W16).** `관세청수출입.py` 는 가정 없이 `--hs … --기준일 …` 로 돈다(상태공간 대조는 가정이 생긴 뒤). `유사기업대장` 의 기본
자리는 공용 캐시 `<공용>/유사기업대장`(환경변수 `DCF_유사기업대장` · 저장소에 옛 자리가 있으면 그것) — 회사 작업 폴더 안에 쌓이지 않는다.

**미국 사슬은 companyfacts 를 공용 캐시에서 먼저 읽는다(2026-10-24 W17).** `sec_concept` · `sec_외화개념` · `sec_shares_us` 가
`기저율/US/companyfacts/companyfacts_<날>.zip`(과 `회사/CIK….json`)을 먼저 보고(`스크립트/cf로컬.py`), 판이 기준일보다 75일 넘게 늦게
지어졌을 때만 쓴다(늦게 들어오는 10-Q · 10-K). 회사가 로컬에 있으면 그 태그가 없어도 네트워크로 다시 묻지 않는다. 실측 — 곳당 요청 20번 안팎
(META 외국 소형 신고인 여덟 곳 509초)이 0번으로. 여러 태그 가운데 첫 태그가 1년 넘게 묵었으면 가장 늦은 태그를 쓴다(회사가 태그를 바꾸면 옛
태그에 옛 값만 남는다).

**위험 동종이면서 운영 동종인 회사(W17).** 같은 회사가 `핵심[]` · `예비[]` 와 `운영동종전용[]` 에 다 있으면 위험 동종 줄을 정본으로 두고
`겸운영: true` 를 단다 — βU 표본에 남고 운영 단계에도 든다(`핵심표본읽기.구분표` · 두 사슬 명단 읽기). 명단은 `{"tickers": […]}` 처럼 목록 하나를
감싼 꼴도 받고(`핵심표본읽기.목록꼴`), 국내 사슬은 문자열 줄을 건너뛴다. 미국 비싼 단계는 dict 줄 목록이 아니면 늘 펴서 조립기에 넘긴다.

**주식수가 묵었거나 클래스가 여럿이면 표지 iXBRL 제안(W17).** `sec_shares_us` 가 dei 주식수가 1년 넘게 묵었거나 없으면 `dei묵음` 을 적고
중간 단계가 그 회사를 표지 큐에 넣는다. `sec_표지주식수` 는 `dei:EntityCommonStockSharesOutstanding` 을 클래스마다 더해 `주식수_제안.json` 에
**제안**으로 적는다 — 사람 확정(`주식수_대체.json`)은 건드리지 않는다. 받아들이기로 판단했으면 `--표지제안채택`(조립기 `--표지제안` · 비고
「[판단] 표지 iXBRL 제안 채택」).

**국내 후보 조립의 판단 길과 낱말 규칙(W17).** `--고정핵심` · `--고정예비` · `--뺄 "코드:까닭"` 이 판단으로 정한 표본을 넣고 `판단대장[]` 에
남긴다(손 스크립트로 핵심표본을 고치지 않는다). 경로 ② 는 세 글자 이상 키워드를 합성어 낱말 안에서도 잡고, 일반 낱말(플랫폼 · 솔루션 · 라이선스 ·
시스템 · 모듈 …)이나 영문 약어(다섯 자 이하 — GIS)로만 걸린 다른 업종 회사는 넣지 않는다. `업종대분류다름` · `낱말무` 이고 접점 「유」 가 아니면
핵심에 두지 않고 예비 끝으로(`핵심제외`) — 못 채우면 핵심을 줄인다. B1 거론 회사 이름 칸은 `회사` · `회사명` · `이름` · `name` 을 다 읽는다.

**판단 표본 보강(2026-10-24 W18).** `--고정핵심` · `--고정예비` 는 해외 티커도 받는다(시장 US 줄 — 규모 · 재무 · βU 는 미국 사슬 · 병합).
`--뺄` 로 빈 핵심 자리는 예비 1순위로 채우고(업종 대분류 다름 · 낱말 없음으로 내린 후보는 올리지 않는다) 빈 예비는 컷 통과 다음 순위로 채운다 —
`판단대장` 「충원」. 수집 밖 국내 회사는 싼 층 표에서 재무 칸을 채우고, 반영 뒤 성숙 동종 영업이익률 · 표본 흔들린 자리를 다시 잰다. 이미 낸
`핵심표본.json` 에 해외 동종만 더할 때는 `python 스크립트/핵심표본읽기.py 해외더하기 --핵심 … [--예비 …] --까닭 "…"`(`판단대장` 「해외 더함」).
대상 자신의 다른 증권(ADR)은 해외 후보에서 뺀다(`해외경로.자기증권뺌`). 해외 후보는 매핑 줄마다 60곳까지 둔다. 국내 종가 도구도 기존
`종가_<기준일>.json` 에 병합한다(미국 사슬이 받아 둔 티커를 지우지 않는다 — 두 사슬이 서로 덮던 결함).

**운영 지표 · βU 재료(W17).** 운영 지표 파일 꼬리는 시장마다 — 국내 사슬 `운영_국내` · 미국 사슬 `운영_해외`(종전 둘 다 `운영` 이라 서로 덮었다).
`peer_운영지표` 는 있는 파일에 이번 명단에 없는 회사가 있으면 `덮기경보` 와 `_이전_운영지표_<표본>.json` 을 남긴다. 국내 사업보고서의 접수일이
기준일 뒤여도 최초 접수일(정정 전 · DART 공시검색)이 앞이면 그 보고서를 쓴다. 세전이익이 매출의 1% 미만인 해는 유효세율을 재지 않는다.
**βU 본값 제외 판정은 `βU_본` 이 나눈 그 값(창 평균 `현금비중_본`)으로 잰다** — 종전에는 기준일 한 점으로 재어, 창 평균 68% 로 βU 를 세 배 부풀린
회사가 「현금비중 6%」 로 본값에 남았다. 100% 이상은 「계산 확인 필요」. 국내 대상의 해외 경로 ⑤ 도 대상 자산(C1 캐시 ÷ 환율)으로 규모를 거르고,
대상 자산 200억 달러 이상이면 대형으로 본다. 경로 ② 가 60곳을 넘거나 명단 절반을 넘으면 업종 목록으로 보고 우선에서 뺀다(SIC 목록은 경로 ①).

**유니버스 일괄 조사(2026-10-24 W15).** C1 확정 신뢰도가 약함이라 문항이 나도 멈추지 않는다 — 갈래가 선택지 하나를 `[판단]` 근거와 함께 정하고 C2 를 이어 간다(`핵심표본.json` `판단대장[]`).
축적된 조사는 「사람 확인 전」 이다 — 그 회사로 실제 평가 회차를 열 때 사람이 다시 본다. 의심 후보(업종 대분류 다름 · 사명만 일치)는 핵심에서 빼고 예비로.

## 유사기업 베타 계산 규칙 (보완)

- 회귀는 **각 종목이 상장된 나라의 넓은 시장 지수 대비**로 한다(2026-10-17 S7-05 — 베타 입력 규칙의 회귀 사양)
    한국 KOSPI(KOSDAQ 상장 회사도 — KOSDAQ 회귀는 대안 사양으로 병기) / 미국 S&P 500 / 일본 TOPIX · 닛케이 225 / 대만 TAIEX
  지수가 다른 종목의 베타를 섞어 평균 낼 때는(두 시장 병합 — `peer_병합.py`) 그 사실을 표에 적는다
  회귀마다 결정계수와 표준오차를 함께 낸다
- **βU 는 핵심 표본과 넓은 표본 두 벌로 낸다**(유사기업 수집 규칙의 참고 밴드).
    본값     핵심 표본 5~8곳 중 **본값 규칙(★주석 큐 · 차입 미포착 · 시총 없음 · 현금 ≥ 50% · 두 지수 R² < 0.05 · 156주 미만 제외)**을
             지난 회사 — 표본 수 · 중앙값 · 범위 · 95% 구간 · 「포함 시 값」 · 산업 βU 대조
    참고 밴드 재료 완비 전원 — 표본 수 · 중앙값 · 범위
  **두 값의 차이가 표본 선택의 불확실성이다.** 어느 쪽이 옳다고 말하지 않고 나란히 적는다.
- **고부채 동종 · 거래 정지 · 세 겹의 두 제한 · 차입금 확정(2026-10-25 FX3-b · 결정 ① ② ③ ⑤).**
  ① **D/E ≥ 2 동종은 부채베타가 기본이다**(본값 ⑧ — 아래 사다리 ② 를 대상을 다시 입힐 때만이 아니라 동종을 벗길 때도 쓴다). `peer_조립.py` 가 회사마다 합성등급
  (영업이익 ÷ 이자비용 → 다모다란 등급표 스프레드)으로 βD = 스프레드 ÷ ERP 를 세운다(이자비용은 `전체재무_추출.csv` 의 `이자비용` 칸 — 손익 → 현금흐름표 이자 지급 →
  금융원가 근사). 두 경계: **βD 는 βL 을 넘지 않게 자른다**(★ — 투기 등급 스프레드에 기대 손실 · 유동성 몫이 섞여 실측 βD 가 2.6~3.9 였다) · **이자보상배율 < 1 인
  D/E ≥ 2 회사(부실 신용)와 스프레드를 못 세운 D/E ≥ 2 회사는 본값에서 뺀다**(포함 값에만). 회사채 실제 등급이 있으면 타인자본비용 입력 규칙대로 그 등급 스프레드가 먼저다. 옛 동작 `--부채베타 인자만`
  ② **거래 정지는 얇은 거래가 아니다**(본값 ⑦ 보강) — 일봉 연속 무거래 ≥ 3일 구간을 유동성 비율의 분자 · 분모와 회귀 창에서 빼고 재개 첫 주도 회귀에서 뺀다.
  일봉 창 밖의 연속 무수익 3주 이상은 회귀에서만 뺀다(띄엄띄엄 무거래인 얇은 거래는 그대로 잣대에 걸린다)
  ③ **대상 자체 βU 를 점검값에서 뺀다**(`βU본값.대상자체판정`) — 유사기업과 같은 본값 제외 사유(두 지수 R² < 0.05 등) · 지주형(지분 투자 장부 ÷ 시가총액 ≥ 30% —
  자체 베타가 보유 지분의 베타) · 연결 지주(다른 상장사 이름의 연결 부문이 C1 슬롯 밖) · 캡티브 금융 연결(연결 D/E ≥ 2 · 금융 부문 — 금융 부채로 벗기기가 틀어진다).
  빼면 세 겹은 두 겹이 되고 뺀 값은 참고로 남는다. 사람이 `--대상신호` 로 주거나 「없음」으로 끈다(같은 업종 지분이 큰 회사). 캡티브 대상의 자체 βL 을 **산업 부문
  D/E 로 벗긴 값**(위 이자부부채 절의 셋째 값)은 A3 부문 재무상태표가 있어야 도구가 낸다 — 아직 사람 몫
  ④ **부문 가중을 기본값 자리에 쓰지 않는 경우** — 덮은 비중 30% 넘는 슬롯이 한 곳 · 결정계수 중앙값 < 0.15 · 회사 전원이 대상 시총 1% 미만이면 ② 전체 중앙값으로,
  ② 도 본값 셋 미만이면 산업 βU 선택지(값 없음 · ★★)
  ⑤ **해외 동종 병합도 같은 규칙** — `peer_병합.py --핵심표본 핵심표본.json --기본값규칙 세겹`(입력 행의 핵심 · 예비 · 슬롯을 새 핵심표본으로 다시 가름). 사슬 `--대상` 은
  종목코드 한 칸만 줘도 캐시로 푼다 · 비싼 단계는 옛 산출에 새 회사가 없으면 멈춘다
  ⑥ **국내 차입금 주석 확정은 파일로 덮는다** — `_raw/peers/C2_차입금_확정.json` = `{"고유번호": {"연도 보고서": {"D", "근거"}}}`(별칭 `C2_차입금_확정_국내.json` ·
  `차입금_확정.json` · `--차입확정`). `전체재무_추출.csv` 를 손으로 고치지 않는다. `dart_fs_all.py` 는 리스부채만 잡히고 「기타금융부채」가 따로 큰 회사도 `차입금_확인필요`.
  실측(스크래치): 고부채 철강 동종 표본 0.539 → 0.666(부실 신용 하나 제외 · βD 자름 둘) · 상장 지분 158% 인 지주형 대상 자체 1.193 제외 · 캡티브 금융 완성차 → 산업 βU 선택지 ·
  인적분할 정지 17일 동종이 본값에 듦
- **이자비용 · βU 규칙 ① ② · 도구 결함(2026-10-25 FX4-P — C2 다시 셈 1~4조 · 위 ① ~ ⑥ 을 지우지 않고 보완한다).**
  ⓐ **합성등급 분모는 이자비용만**(위 ① 의 「금융원가 근사」를 걷어낸다) — 차례는 손익 「이자비용」 줄 → 현금흐름표 이자 지급 →
  금융원가 주석 내역의 이자비용 줄이다. 셋 다 없으면 **스프레드를 세우지 않는다**(`부채스프레드_근거` 「스프레드 못 세움 — 까닭」). 그 동종이 D/E ≥ 2 면 부채베타를 못
  세우므로 본값 밖으로 보내고 사유에 「이자비용 줄 없음 …」을 적는다. 금융원가 · 금융비용 줄이 있으면 「○○ 줄은 있으나 이자비용이 아님」이라고 이름만 남긴다.
  미국 `peer_βU_us` 의 이자 태그에서도 `FinanceCosts` 를 뺐다. 실측: 금융원가 대안으로 부채베타가 선 동종은 유니버스에 0곳이었다(금융원가 근거 행은 모두 D/E < 2).
  주석의 「금융원가 내역 — 이자비용」 줄을 받아 오는 수집은 남은 일이다
  ⓑ **규칙 ① 대상 차입금은 대상 공시로 세운다**(3-3) — 대상 행이 없거나 「차입금 미확정(주석 큐)」이면 A3 `_raw/동인원천.json` 재무시계열의 이자부부채 · 차입금 → 대상의
  `_raw/dart_재무_{연결|별도}_{연도}_{보고서}.json` 을 `dart_fs_all.뽑기` 로 읽은 값 차례로 세운다. 세우면 `D판정` 「확정(대상 공시)」 · `머리.대상차입` 으로 남긴다.
  금융부채 뭉침처럼 못 세우면 까닭을 남기고 종전대로 점검값에서 뺀다(리스만 잡히거나 뭉친 회사는 반기 주석이 있어야 한다)
  ⓒ **연결 지주 신호는 같은 사업 종속회사에 걸지 않는다**(4-8) — 상장 종속회사의 KIND 주요제품이 대상 슬롯 낱말에 맞으면 신호에서 빼고 `연결지주_참고` 로 남긴다.
  지주형 근거에는 「지분 장부 X억 ÷ 시가총액 Y억 = Z%」를 싣는다(`신호.지분장부` · `신호.대상시총`)
  ⓓ **결제 예수 · 정산금은 캡티브 금융이 아니다**(4-9) — `dart_fs_all` 은 예수금 · 미지급정산금 · 선불충전금 · 고객예탁금 같은 부채를 `예수정산부채` 로 센다(자산 쪽
  예치금 · 정산채권 · 미수는 세지 않는다). `βU본값` 캡티브 판정은 이 금액을 계약부채 · 선수금과 같이 부채총계에서 빼고 잰다
  ⓔ **규칙 ② 비중 큰 빈 슬롯**(1조 · 3-4) — 덮은 비중 30% 넘는 슬롯에 본값 동종이 0곳이면 ① 부문 가중을 쓰지 않고 ② 전체 중앙값으로도 내려가지 않는다. 기본값 제안은
  없고(★★), 다음 차례를 `해외경로먼저` 에 적는다. 해외 동종으로 그 슬롯을 채우고, 그래도 비면 산업 βU 선택지다. `부문가중.빈큰슬롯` · `큰슬롯약함[].빈` 에 남긴다
  (위 ④ 의 보완 — 결정계수 중앙값이 낮을 때 산업 βU 를 선택지로 올리는 종전 판정은 그대로)
  ⓕ **도구 결함** — 「차입부채」는 차입금이다. 띄어 쓴 「유동 금융부채」도 뭉침 후보로 보고 확인 경보를 내고, 「기타 (비)유동 금융부채」는 뭉침이 아니다(기타금융부채
  줄이 따로 본다). 쓰는 행(예: 반기)에 맞는 차입 확정이 없으면 같은 회사의 가장 늦은 사업보고서 확정을 「대용(직전 사업보고서 …)」으로 덮고 화면 경보와
  `머리.차입확정대용` 에 남긴다. `_사슬명단_X.json` 과 `X.json` 은 같은 명단이다. 세방식은 βL · D/E · 세율이 없는 행을 (a) 에서 빼고 `(a)표본수` 를 적는다(다 비면
  None · 멈추지 않는다). 부채베타 규칙 전 산출의 D/E ≥ 2 행은 병합에서 다시 벗기고 `병합다시판정` 표지를 단다(ERP 는 `--ERP` 가 없으면 시장 자료 캐시 — 한국은 성숙시장
  프리미엄 + CRP). 미국 단기 줄이 둘 이상(CP · 은행 단기)이고 줄 합이 총액형 태그와 ±1% 안이며 포함관계 판정이 갈리면 비유동 · 유동성장기 · 단기 줄 합으로 자동
  확정한다(주석 큐로 보내지 않는다). 주간 무거래 비율의 분모에서 주봉으로 찾은 정지 주도 뺀다. `peer_조립.py` · `dart_peer_사슬.py` · `주요제품확인.py` 는
  `--폴더 <회차 뿌리>` 를 받고, 사슬이 부르는 하위 도구는 환경변수 `DCF_RUN_ROOT` 로 같은 뿌리를 쓴다(`peer_병합` 은 환경변수만). 조사축적은 `C2_상태.json` · `C2_` 로
  시작하는 파일을 C2 갈래로 센다
- **잡음 βU 규칙(2026-10-25 FX5-P — 총괄 결정 「스스로 판단」 ①).** 본값 표본의 결정계수 중앙값이 0.10 미만이면 회귀 βU 는 잡음이 지배한다. 그때 동종 중앙값(②) ·
  대상 자체 βU(점검값으로 쓸 수 있을 때) · 산업 βU(다모다란 현금보정 — 대상 지역 줄, 없으면 GLOBAL) 세 값이 0.30 넘게 갈리면 **세 값의 중앙값**을 3단계 기본값으로,
  **민감도 폭은 최솟값 ~ 최댓값**으로 둔다. 대상 자체가 점검값에서 빠지면 동종 중앙값과 산업 βU 둘의 가운데다. 비중 큰 빈 슬롯이면 ② 를 쓰지 않는다. 차례는 세 겹 →
  잡음 규칙이고, 조건이 맞을 때만 덮는다(`--기본값규칙 세겹` 일 때 기본값을 덮고, 아니면 `본값.세겹.잡음규칙` 에 참고로 싣는다). 국내 조립기 · 병합이 같은 함수
  (`βU본값.잡음규칙` · `잡음기본값`)를 쓰고, 문턱은 `문턱["잡음R2"]` · `문턱["잡음갈림"]` 이다.
  **베타 입력 규칙과의 관계** — 베타 입력 규칙은 회귀가 아무것도 못 읽으면(서열 검사 붕괴 · 결정계수 0.16 미만 · 음수 βU) 1단 산업 평균 βU → 2단 부채베타로 물러서고, 테슬라 예에서
  「하나를 고르고 나머지를 버리지 않는다 — 가운데를 기준, 양끝을 민감도로」를 보인다. 이 규칙은 그 정신을 결정계수가 0.10 밑으로 떨어지고 추정량이 크게 갈리는 자리에
  미리 적용한 것이다. 산업 βU 가 혼자 기본값이 되지 않고 세 값 가운데 하나로 들어와 가운데를 고른다. 베타 입력 규칙의 「산업 βU 는 선택지 — 바꾸는 것은 사람의 지시」(표본 < 5 ·
  결정계수 중앙값 < 0.15)는 0.10 ~ 0.15 구간에서 그대로이고, 0.10 미만 · 갈림 > 0.30 의 「사람의 지시」를 총괄 결정(저자가 βU 판단을 총괄에 맡김 — 2026-10-25)으로
  미리 정해 둔 것이다. 서열 검사 · 1단 · 2단 물러서기는 바뀌지 않는다. **근거 칸**에는 세 값 · 결정계수 · 가운데를 고른 까닭 · 민감도 폭을 사실로 적는다(「세 겹」 ·
  「잡음 규칙」 같은 기법 이름은 독자 글에 쓰지 않는다)
- **회귀 βU 가 못 쓸 물건인지 먼저 본다 — 서열이 판정한다.**
  회귀로 조립한 자기자본비용이 **세전 타인자본비용보다 낮으면 그 베타는 틀린 것이다**
  (검사 ⑲ — 주식은 후순위라 채권보다 쌀 수 없다. 판단이 아니라 산술이다).
  표본에 **음수 무차입베타**가 섞여 있어도 같은 신호다 — 사업이 시장과 거꾸로 움직이는
  회사는 드물고, 대개 얇은 거래의 회귀 잡음이다.
  실측(SGC에너지): 회귀 중앙값 0.161(넓은 표본 범위 −0.136~0.520)로 Ke 6.94% < Kd
  7.10% 가 나왔다. **이 한 칸이 값의 부호를 갈랐다** — 섹터 베타로 바꾸면 기준 주당가치가
  +42,623 → −7,562. 시나리오 다이얼 전부보다 큰 지렛대인데 아무 검사도 없던 층이었다.
  실측(한일시멘트): **어느 βU 를 써도 Ke 4.80~5.54% < 세전 Kd 6.13%** 였다.
  같은 표본에서 **음수 βU 셋**, **결정계수 12곳 전부 0.16 미만**, 대상회사 자신이 **0.043**.
  얇게 거래되는 소형주가 표본의 대부분이면 회귀는 잡음만 낸다 — 세 신호가 한꺼번에 뜬다.
- **회귀가 무너졌으면 사다리로 내려간다.**
    ① **섹터 상향식 βU** — 다모다란 산업표에서 부문별 무차입베타를 받아 **부문 매출로
       가중**한다. 어느 산업표의 어느 줄을 썼는지 근거 칸에 적는다
    ② **D/E 가 높으면(≳2) 부채베타를 반영해 리레버한다** — 부채베타 0 인 하마다식은
       고레버리지에서 주식위험을 과장한다(βL 이 2~3 까지 튄다). 부채베타는 신용스프레드로
       역산한다: **βD = 스프레드 ÷ ERP**, 리레버는 βL = βU + (βU − βD)(1−t)(D/E)
    ③ **부채베타는 두 군데가 함께 본다** — 3번 시트의 WACC 와 **열별 실제 할인율**이
       각각 리레버를 한다. 한쪽에만 넣으면 요약은 멀쩡한데 깎는 값이 다르다(⑲-④ 가 대조).
    ④ 바꾼 뒤 **검사 ⑲ 를 다시 돌려 서열이 성립하는지 확인한다** — 사다리를 내려갔는데도
       위반이면 스프레드나 D/E 쪽 재료를 본다
  회귀값은 버리지 않고 **참고 밴드로 강등해 나란히 적는다** — 왜 안 썼는지가 곧 근거다.
  회귀는 핵심 표본 + 예비에만 돌린다 — 후보 전원에 돌리면 여기가 파이프라인을 막는다
- **지분 관계로 엮인 회사는 유사기업에서 제외한다.**
  지주회사, 모회사, 자회사, 관계회사, 합작 상대.
  상관이 높게 나오지만 사업이 닮아서가 아니다
- 대상회사가 자국 지수에서 비중이 큰 대형주면 그 사실을 표에 적는다.
  자기 자신이 든 지수와 비교하면 베타가 1 쪽으로 눌린다
- 계정명은 회사마다 다르다. 아래를 모두 훑는다
    차입금, 단기차입금, 장기차입금, 유동성장기부채, 사채,
    리스부채, 유동리스부채, 비유동리스부채
  **합계가 0으로 나오면 이름을 못 찾은 것으로 본다.**
  0을 그대로 쓰지 말고 어떤 이름으로 찾았는지 보고한다
- 값을 못 찾으면 확인 불가로 적되 원인을 넷 중 하나로 분류하고
  대안 경로를 함께 제시한다. 그냥 확인 불가로 끝내지 않는다
    (1) 조회 경로 문제 다른 회계기준 체계에 있을 수 있다.
                        실제로 확인해보고 답한다
    (2) 항목 부재 경로는 맞으나 회사가 그 항목을 올리지 않았다.
                   어떤 유사 항목이 잡혔는지 나열한다
    (3) 보고 의무 없음 애초에 이 시스템에 제출하지 않는 회사다.
                       대체 공시 시스템을 제시한다
    (4) 보고 시점 미도래 결산은 끝났으나 보고서가 아직 접수되지 않았다.
                         작년 같은 분기 접수일과 견줘 확인한다

## 타인자본비용 입력 규칙

- 기준값은 **신용등급 + 시장 스프레드**로 구한다.
  과거 이자비용을 차입금으로 나눈 값을 기준값으로 쓰지 않는다
- 등급 확인 순서
    국내 기업: DART 사업보고서 본문 「회사의 개요」 안
              「신용평가에 관한 사항」.
              국내 등급과 해외 등급을 반드시 구분해 적는다
    해외 기업: **10-K 본문(MD&A·유동성 절)을 먼저 훑는다** — 스스로 적는 회사가 있다.
              없으면 신평사 사이트·회사 IR. 미국은 공시 의무가 없다.
              그래도 못 찾으면 합성등급으로 간다
  등급이 평가기준일 전후로 바뀌었으면 변경 전 등급과 변경일도 적는다
- **등급이 있으면 합성등급을 쓰지 않는다**
- **「등급이 있다」는 1차 출처로 확인된 등급만이다.** (2026-09-13 신설, 세일즈포스) 1차는 신용평가사 공시·회사 공시(사업보고서
  신용평가 절·10-K 유동성 절)·신평사 사이트다. **기사·증권사 리포트·데이터 사이트로만 확인된 등급은 「2차 등급」** 이라 적고
  그것만으로 합성등급을 버리지 않는다. 합성등급을 본값으로 두고 2차 등급을 대조값으로 병기한다.
  **멈춤의 Kd 문항은 선택지를 둘로 낸다** — (a) 합성등급 Kd (b) 2차 등급 Kd — 선택지마다 주당가치를 붙이고, 1차 확인이
  되면 그 뒤로는 (b)가 본값이 된다.
- **회사채를 낸 적 없는 회사는 기업신용등급(NCR·이크레더블류)을 쓸 수 있다.**
  채권 등급과 척도가 다르다는 것을 적고, 합성등급을 대조값으로 병기한다.
  **재무기준일이 반기·분기면 그 보고서의 신용평가 절을 함께 읽는다** — 등급 변경이
  사업보고서 이후에 실리는 일이 실측으로 있었다. F 와 T 사이 등급 변경은 신평사 · 수시공시로 확인해 T 의 등급을 쓴다
- **다모다란 대용 Kd 가 금융투자협회 최하 공시등급(BBB-) 수익률보다 낮으면 역전이다.**
  더 나쁜 등급이 더 싼 부채가 되는 조합 — 후자를 하한 후보로 함께 보고하고 사람이 정한다
- 국내 기업의 등급별 수익률은 **금융투자협회 채권정보센터**에서 받는다.
  AAA·AA+·AA0·AA-·A+·A0·A-·BBB+·BBB0·BBB- 열 등급이고 만기는 3월~50년이다
    kofiabond.or.kr → 시가평가 → 채권시가평가수익률 → 일자별
    조회일: 평가기준일 T(분석일 — 재무기준일이 아니다). 주말·공휴일이면 직전 영업일
    기관명: 평가사평균(2023-01-09 이후), 기관 모두 체크
    표에서 「회사채 I(공모사채)」 무보증의 해당 등급 **10년** 수익률
  화면 클릭이 어려운 사이트다. **화면을 띄우지 말고 스크립트를 쓴다.**
    python 스크립트/kofia_bond_yield.py --date 2026-06-30 --grade AA+
- **무위험이자율도 같은 표에서 받는다.** 같은 조회일·같은 평가사 구성이라
  스프레드를 뺄 때 짝이 저절로 맞는다. 국고채를 다른 곳에서 받아 오면 그 짝이 어긋난다
    python 스크립트/kofia_bond_yield.py --date 2026-06-30 --gov
- **BBB- 가 바닥이다.** 그 아래 등급은 시가평가가 공시되지 않는다.
  국내 기업이라도 등급이 BBB- 아래면 **국고채 10년 + 다모다란 등급별 스프레드**로 간다.
  다모다란 표는 눈금이 굵어 BBB0·BB- 같은 세부 등급이 없다. **한 단계 묶어 읽고 어느 쪽으로
  묶었는지 적는다.** 대용했으면 근거 칸에 「금융투자협회 표에 없는 등급이라
  다모다란 스프레드로 대용」이라 적는다
- **공시된 차입금 조건은 대조용 경로다.** 재무제표 주석의 차입금 명세에 종류별 이자율 범위와
  만기가 나온다. **어느 경로를 쓰든 함께 읽어 방향을 확인하되, 담보와 약정이 붙은 값이라
  기준값으로는 쓰지 않는다**
- 스프레드는 **같은 만기끼리** 뺀다.
  회사채 10년(해당 등급) − 국고채 10년
- 해외 기업은 다모다란 등급별 스프레드 표를 쓴다
- 대상회사 등급의 수익률이 없어 다른 등급이나 다른 만기를
  대용했으면 무엇을 대용했는지와 방향(보수적/공격적)을 적는다
- 합성등급을 쓸 때 이자보상배율의 분모는 **반드시 이자비용**이다.
  금융비용·금융원가 같은 묶음 계정을 쓰지 않는다.
  요약 재무제표에 없으면 주석에서 찾는다
  유사기업 부채베타의 합성등급(C2 `peer_조립.py` · `peer_βU_us.py`)도 같다 — 이자비용 줄이 없으면 스프레드를 세우지 않는다(2026-10-25 FX4-P · 「유사기업 베타 계산 규칙」 ⓐ)
- **합성등급은 도구로 낸다 — `스크립트/합성등급.py`**(2026-10-17 S7-11). 값을 보기 전에 정한 순서:
    분자   기준일 연환산 EBIT(직전 12개월 — 없으면 반기 × 2, 어느 쪽인지 적는다)
    분모   이자비용 단독. 무차입(이자비용 0 · 순차입금 음수)이면 최상위 구간
    표     **시가총액 50억 달러 이상이면 「대형 비금융」, 미만이면 「중소형·고위험」**(다모다란 표 머리말의 구분). 금융회사 · 인프라는 그 표
  **척도를 섞지 않는다.** 합성등급은 다모다란의 **글로벌 척도**다. 국내 무등급 회사는 「합성등급(글로벌) → 다모다란 등급 스프레드 +
  표시통화 국채」 가 본값이고, 금융투자협회 등급별 회사채 수익률(**국내 척도**)은 **1차 출처로 확인된 실제 국내 등급이 있을 때만** 쓴다 —
  글로벌 척도 등급을 국내 척도 수익률 표에 붙이지 않는다(국내 AA+ 와 글로벌 AA+ 는 같은 위험이 아니다)
- **다모다란 등급 스프레드는 국채 위의 값이다.** `구조.할인.무위험이자율 = 부도스프레드차감` 이고 `타인자본비용 = 스프레드`
  이면 엔진의 Kd = 무위험이자율 + 스프레드 칸이므로 **스프레드 칸에 등급 스프레드 + 국가 부도스프레드** 를 넣는다(Kd = 국채 + 등급 스프레드 —
  `합성등급.py` 가 `가정_스프레드` 로 낸다). 관측수익률 갈래(회사채 수익률 그대로)는 Rf 정의와 무관하게 Kd 가 같다.
  스프레드 근거(3번 21)가 국채 위의 등급 스프레드(민평 − 국고채 · 회사채 − Treasury)인데 부도 스프레드를 말하지 않으면 자체검사 ⑲-⑫ 가
  경보한다(Kd 가 부도 스프레드만큼 낮다 — S7R1-N2)
- **적자 · 결손금 회사의 이자 절세**(S7-11 · S6R1-N3) — 예측 초기 과세소득이 없으면 이자의 절세가 그만큼 늦어진다. 한계세율(3번 13)은
  구간별 한 값이라 그 사실을 담지 못한다 — 결손금 소진 전 해의 한계세율을 0(또는 최저한세율)으로 낮춘 WACC 를 **대안 사양으로 병기**하고
  근거(13)에 소진 연도를 적는다. 본값을 바꾸려면 사람이 정한다
- **기업규모 위험프리미엄(3번 105)은 기본으로 쓰지 않는다**(S7-14). 다모다란은 규모 프리미엄을 β · 국가위험 · 현금흐름 위험과 이중으로 보고
  쓰지 않는다. 국내 실무(한공회 가이던스)는 쓰기도 한다 — 쓰면 근거(105)에 ① 출처(규모 구간 · 산출 방법) ② β 와 CRP 와의 이중 여부
  ③ **미사용 값(대안 사양)** 을 적는다. 근거 없이 0 아닌 값이면 자체검사 ⑲-⑨ 가 경보한다
- 검산: `이자비용 ÷ 이자부부채`가 2~15% 범위인가.
  벗어나면 계정을 잘못 쓴 것이므로 값을 쓰기 전에 보고한다
- **대조용으로 `이자비용 ÷ 이자부부채`도 함께 계산해 나란히 낸다.**
  분모 시점을 이자비용 기간과 맞추고 어느 잔액을 썼는지 밝힌다.
  두 값 차이가 3%p를 넘으면 원인을 지목한다
- 어느 것이 정답이라고 단정하지 않는다. 나란히 제시한다
- Ke와 Kd에 **같은 무위험이자율 셀**을 참조한다.
  **말로만 두지 말고 구조로 강제한다.** 세전 Kd를 조회한 회사채 수익률로 직접 입력하면
  Rf 셀을 안 보게 된다. **부도 스프레드를 입력값으로 두고 `Kd = Rf + 스프레드`로 짠다.**
  값은 같지만 Rf를 바꿨을 때 Kd가 따라 움직이느냐가 갈린다
- 기록: 워크북 `3. WACC_working` 시트 세전 타인자본비용 행

## 대안 평가 규칙

- **현금흐름할인법이 성립하지 않는다고 판정했으면 거기서 멈추지 않는다.**
  생애주기 단계에 맞는 배수로 주당가치를 내는 길을 사람에게 제안하고 답을 기다린다
- **단계 판정이 배수를 정한다.** 매출 전이면 사용자 수·시장 규모 대비,
  초기 성장이면 매출 배수, 성숙이면 이익 배수, 쇠퇴면 장부가 배수다.
  **어느 배수도 모든 회사에 통하지 않는다**
- **두 단계에 걸쳐 있으면 둘 다 대 보고 값이 얼마나 갈리는지 함께 낸다.**
  하나로 좁히면 단계 판정이 틀렸을 때 알아챌 방법이 없다
- **비교 대상은 규모와 단계를 함께 맞춘다.** 배수는 규모에 민감하고,
  임상 단계나 사업 단계가 다르면 같은 배수로 묶을 수 없다
- 배수의 중앙값을 쓰고 평균을 쓰지 않는다. 표본 수와 흩어진 정도를 같이 적는다
- **기업가치에서 주당가치로 내려가는 브리지는 주당가치 규칙 그대로 쓴다**
- **값은 `python 스크립트/대안평가.py <가정.json> [--표본 핵심]` 이 낸다**(2026-10-17 S8-09) — C2 의 `_raw/peers/βU_{표본}.json`(시가총액 · D ·
  현금) · `운영지표_{표본}.json`(매출액 · 영업이익 · 감가상각비 · 세전이익 · 법인세)과 대상의 마지막 회계연도 실적(13번)으로 배수 넷의
  중앙값 · 사분위 · 주당 값을 내고 DCF 기준 주당과 나란히 둔다(`_raw/대안평가.json`). `메타.생애주기.단계` 로 둘을 제안만 한다
  (날짜 둘 — 배수 값 + 2번 브리지(재무기준일 장부)에 2번 165(사이 자본거래 현금)를 더해 평가기준일 적용 주식수(152)로 나눈다 · 옛 판은 165 가 없다)
- **이 값은 「이 회사의 값」이 아니라 「시장이 비슷한 회사에 매기는 값을
  이 회사에 옮긴 것」이다.** 워크북과 보고에 그렇게 적는다
- **고른 배수와 고른 비교 대상이 판단이다.** 고른 이유와,
  다른 기준이었으면 얼마였는지를 함께 적는다

- **배수의 분모를 먼저 정화한다.** 소송 합의금 같은 일회성 수령액과 사업에서 나오지 않은
  매출을 빼고, 무엇을 뺀 수치인지 적는다
- **분자의 정의를 맞춘다.** 비교 대상의 배수를 기업가치(시가총액+순차입금)로 구했으면
  대상회사도 같은 정의로 간다 — 현금이 많은 회사는 이 하나로 값이 뒤집힌다
- 매출 전 칸의 배수에는 사용자 수·시장 규모에 더해 **미래 추정 매출 대비**가 들어간다
- **DCF 적합성 — 성립은 하지만 값이 가정 몇 개에 매달리는 회사를 독자에게 알린다(2026-10-25).**
  도구 `스크립트/DCF적합성.py` · 문턱 `스크립트/DCF적합성문턱.json` · 근거 총괄 결정 「스스로 판단」 ③. 관문 ⓪(현금흐름할인이 *성립*하나 — 둘 이상 걸리면
  멈춘다)과 다르다. 항목은 다섯이다.
    ① 매출배수     EV ÷ 직전 회계연도 매출 ≥ 10배 또는 동종 중앙값의 3배 이상. 단 EV ÷ 직전 영업이익이 40배 미만이면 걸지 않는다(고마진 회사는 지금 이익이 값을 설명한다)
                   (날짜 둘 — EV = 평가기준일 시가총액 + 순차입. 순차입은 재무기준일 장부에서 2번 165(사이 자본거래 현금)를 빼 평가기준일로 옮긴다 ·
                   그 사이 영업 현금흐름은 옮기지 않는다(근사) · 산출 `재무기준일` · 재료 `날짜`)
    ② 영구 몫      Terminal Value 몫 > 엔진의 `영구비중문턱`(85% · 80%)
    ③ 이익 기반    직전 관측 영업이익률 ≤ 0
    ④ 파이프라인   관측.기존제품매출 = 아니오, 또는 이름이 기술이전 · 라이선스 · 마일스톤 · 로열티 류인 매출 구분이 매출의 30% 이상
    ⑤ 역산         평가기준일 종가를 맞추는 예측기간 매출 연평균 증가율 ≥ 30% · 풀이 없음 · 뜻 범위 밖
    ⑥ 이력         감사받은 연간 재무 해 수(`_raw/이력판정.json` — 없으면 정기 앵커의 해 수) < 3. 1해 이하면 그 하나로 경보(「이력해수강함」 · 2026-10-25 Y2 —
                   9절 설계 판단 4 「이력 3해 미만은 빼지 않고 젊은 회사 경로」). 경보면 키트밖에 「도착점형 가정은 아직 키트에 없다(Y3)」 줄 · 고지에
                   「감사받은 연간 재무는 N해뿐이다」 · 참고 이력이 있으면 「감사받지 않은 부문 재무 N개 기간은 참고로만」
  (위 「항목은 다섯이다」 를 지우지 않고 보완한다 — 2026-10-25 Y2 뒤 항목은 여섯이다.)
  (⑥ 의 키트밖 줄을 지우지 않고 보완한다 — 2026-10-25 Y3 뒤 사실이 바뀌었다.) ⑥ 이 걸리면 「도착점형 가정은 아직 키트에 없다」 줄 대신
  `대응.젊은회사`{뜻 · 명령(`도착점짓기.py` → `도착점가드.py` → `확률가중.py`) · 템플릿(`가정_템플릿_도착점형.json`)} 을 낸다. 규칙은 매출 분해 규칙의
  「젊은 회사 경로」 불릿 · 「기저율 · 이례 신호 규칙」 절의 도착점가드 불릿 · 주당가치 규칙의 확률 가중 불릿이다.
  **경보 = 둘 이상, 또는 ① 이 강함 · ⑥ 이 강함**(매출배수 20배 이상이면서 적자이거나 이익배수 80배 이상). 경보면 ⑴ `연장.py` 로 10년 대조 판을 낸다(기준 주당 · 전후 차 · 영구 몫 —
  값에 쓰지 않는다 · 연수를 회차에 옮길지는 예측기간 규칙 「길이 결정」) ⑵ 역산 · 배수 대조(`대안평가.py` EV/매출)를 본다 ⑶ 파이프라인 확률 가중처럼 키트에 없는 방법은
  「사람 확인」으로 남긴다 ⑷ **고지 글**(`_raw/DCF적합성.json` 의 `고지글[]`)을 낸다. 고지는 「이 회사는 현금흐름할인으로 값을
  매기기 어려운 회사다」로 시작하는 사실이고, 권유어 없이 주당가치를 「이 가정들에서 계산한 주당가치」로 적는다. 신호 실행기 「끝」 단계
  (395 — 변수카드 앞)가 돌리고 신호파일 꼴 `신호[]` 를 낸다(경보 = 자체검사 51 의 R-167 경보). 고지 글을 워크북에 싣는 시트는 아직 없다.
  값 · 엔진은 바꾸지 않는다. 회사 · 업종 이름은 도구에 없다

## 은행·금융회사 형태 규칙 (대안 평가 보칙 — 2026-09-10 신설, SOFI 실측)

**2단계 「모델 형태 판정」 넷째 문항이 100% 로 걸리는 회사가 있다.** 연결 안의 금융 부문이
자산·부채의 3분의 1이 아니라 **전부**인 회사 — 은행지주회사다. 그때는 분리 SOTP 도 성립하지
않는다. 떼어 낼 산업 부문이 없기 때문이다. **형태는 자기자본 직접할인이다.**

- **FCFF/WACC 를 쓰지 않는다. 두 가지가 동시에 부서진다.**
    ① **공시 매출이 이미 이자비용 차감 후다.** 은행의 손익 최상단은
       `RevenuesNetOfInterestExpense`(= 순이자이익 + 비이자수익)이고, 여기엔 예금이자가
       이미 빠져 있다. FCFF 는 이자를 안 뺀 영업이익에서 출발해 「이자는 할인율에 반영했다」고
       전제하므로, 얹는 순간 **이자를 두 번 센다**
    ② **예금을 순차입금으로 빼면 주주가치가 지워진다.** 실측(SOFI 2026-06-30): 예금 455.4억
       + 차입 33.1억 − 현금 31.3억 − AFS 39.9억 = **순차입금 417.4억 달러**로 시가총액
       231.4억의 1.8배다. Ford Credit 1,410억과 같은 자리다
- **쓰는 것은 둘이고, 둘을 나란히 세운다** — `스크립트/은행엔진.py`.
    **FCFE** = 기초CET1 + 당기순이익 − 필요CET1 (필요CET1 = 목표CET1비율 × RWA)
    **초과이익(RI)** = 당기순이익 − Ke × 기초 자본장부가, 가치 = 기초자본 + Σ RI 현가
  청산관계 `B_t = B_{t-1} + 순이익 − FCFE` 가 성립하면 **두 모형은 같은 값을 낸다.**
  **어긋나면 배선이 틀린 것이다** — 엔진이 「기말할인으로 다시 재면 일치하는가」로 검산한다
  (기중할인을 쓰면 B0 항에만 반기 계수가 안 걸려 예측 가능한 규약 차가 남는다).
  영구에서 `TV_FCFE = TV_RI + 마지막 예측 열 자본장부가` 도 함께 본다
- **재투자 자리를 규제자본이 대신한다.** 제조업의 CapEx 가 은행에는 없다. 대출이 늘면
  위험가중자산(RWA)이 늘고, CET1/RWA 를 목표 위로 유지하려면 **ΔRWA × 목표CET1** 만큼
  이익을 유보해야 한다. 그만큼 주주에게 못 간다. **여유자본이 있으면 그것부터 소진하고,
  모자라면 FCFE 가 음수(증자)로 나온다 — 음수를 막지 않는다**
- **규제자본은 XBRL 에 없다.** companyfacts 에는 「well capitalized 최저 기준」만 있고
  **실적 비율·RWA 금액은 10-Q/10-K 주석 「Regulatory Capital」 원문에서 받는다.**
  지주와 은행 자회사가 **각각** 공시되니 어느 쪽을 썼는지 적는다(SOFI 실측: 지주 CET1
  18.7% · 은행 15.2%). 요구 최저는 12 CFR §217.10(a)(1) 4.5% + §217.11 자본보전완충 2.5%
  = **실효 7.0%** 이고, 완충 아래로 내려가면 배당·자사주가 법정 계단식으로 깎인다
- **βU 환원을 하지 않는다.** 하마다식은 부채를 「조달」로 보고 걷어내는 식인데 은행의
  부채(예금)는 영업 그 자체다. 벗기면 뜻이 없는 수가 나온다. **관측 βL 을 그대로 쓰고,**
  후보를 나란히 낸다 — 자체 회귀 · 다모다란 은행 줄(Banks (Regional) · Bank (Money Center) ·
  Financial Svcs. (Non-bank & Insurance) · Brokerage & Investment Banking) · 유사기업 βL 중앙값 ·
  **시장가 내재 βL(역산 — 입력이 아니라 읽는 값)**. 유사기업도 두 축으로 갈린다(디지털뱅크·
  소비자금융 은행지주 / 핀테크·뱅킹플랫폼 비은행) — **섞으면 표본이 무너진다**
- **성숙 동종 관측치는 영업이익률이 아니라 ROE · ROA · NIM · 효율성비율 · P/B 로 잰다.**
  은행에 영업이익률은 없다. 종착 효율성비율에는 **45% 하한**을 건다 — 그 아래는 관측된 적이 없다
- **13번 원천이 제조업 스키마다.** 매출원가·재고자산·매입채무·자본적지출 행은 은행에
  존재하지 않는다. **「확인 불가」로 뭉뚱그리지 말고 「항목 부재 — 업종상 해당 없음」으로
  가른다.** 대신 예금(이자부·무이자부)·대출채권·대손충당금·순이자이익·비이자수익·비이자비용·
  대손전입·규제자본 넷을 받는다. `sec_원천.py`·`sec_앵커.py` 는 제조업 태그표로 돌아
  **매출을 총순매출의 12% 로 잡고 투자목적 대출채권을 통째로 빠뜨린다** — 그 산출물을
  그대로 쓰지 않는다(SOFI 실측: 총자산의 27.8% 가 빠졌다)
- **워크북은 `스크립트/은행워크북.py` 가 짓는다.** 이 도구는 v12 판의 13시트 규약으로 짓고(일반 스캐폴드는 v13 에서 16시트) 셋이 바뀐다 —
  3번이 WACC_working 이 아니라 **Ke_working**, 8번 CapEx_working 자리에 **규제자본_working**,
  매출원가·운전자본 시트 자리에 **순수익·비용대손·세금**이 온다. 입력은 3·12·13 세 시트뿐이고
  나머지는 100% 수식인 것, 3행 띠, 검증 블록과 시트 상태, 근거 4칸, 시나리오 스위치는 같다

## 케이스 대조 규칙

- 회사를 바꿔도 순서는 바꾸지 않는다. 매출 → 원가 → 재투자 → 운전자본
  → 세금 → 기간 → 이익률 → 시나리오 → 할인율 → 조립 → 역산 → 판정
- 갈리는 것은 순서가 아니라 각 단계에서 쓸 수 있는 방법이다.
  방법이 갈리면 왜 갈렸는지를 공시가 준 것으로 설명한다
- 매출을 스트림으로 나눌지는 두 가지로 정한다.
  공시가 나눠 주는가, 그리고 나눈 것들의 방향이 서로 다른가.
  방향이 같으면 나눠도 남는 것이 없다
- 과거 평균을 쓸 수 없는 회사는 목표 마진으로 수렴시킨다.
  목표는 값 하나로 정하지 말고 손익계산서의 층을 축으로 삼아 가른다.
  매출총이익률과 영업비용 정책이 그 축이다
- 예측기간 안에 소멸시키기로 한 매출은 마진 계산에서도 빼고 시작한다.
  대응 원가가 없는 매출은 마진을 밀어 올리고 있으므로 소멸 후 마진을 다시 계산한다
- 순현금에서 빼는 것은 차입금이 아니라 이자부부채 전액이다.
  리스부채가 이자부부채에 이미 들어 있는지 확인하고, 빠져 있으면 더해서 뺀다
- ROIC가 할인율에 못 미치면 성장이 가치를 깎는다.
  매트릭스를 가로로 읽어 값이 내려가는 줄이 있는지 확인한다.
  경계는 할인율 ÷ (1 − 세율) ÷ 투하자본회전율이다
- 매트릭스가 주가에 못 닿으면 눈금을 넓혀 보고, 넓혀도 안 닿으면 원인을 셋으로 나눈다.
  할인율 차이인가, 마진 차이인가, 모델에 세우지 않은 사업인가
- 내재 할인율이 무위험이자율보다 낮게 나오면 그 방향의 해석을 버린다.
  성립할 수 없는 값이므로 「시장이 위험을 낮게 본다」로 읽지 않는다
- 모델 밖의 값은 시장 영업가치에서 내 영업가치를 뺀 금액으로 구하고,
  시가총액 대비 비중과 주당 금액으로 함께 적는다
- 그 값을 매출로 환산해 크기를 대조한다. 대조 대상은 그 회사의 현재 매출과
  같은 업종 회사의 매출이다. 시장 규모를 확인 못 하면 확인 불가로 적고 멈춘다
- 환산에 얹은 마진과 자본효율은 임의값임을 함께 적는다.
  환산값은 자릿수를 보는 용도이고 근거가 있는 값이 아니다
- 판정 문장에는 「갈리는 지점」을 반드시 적는다.
  그 지점이 확인 가능한 것인지 아닌지도 함께 적는다
## 검증 규칙

- 검증은 모델을 만든 대화가 아니라 읽기 전용 서브에이전트에 맡긴다.
  정의 파일은 `.claude/agents/검증.md`,
  다음 종목에서도 쓰려면 `~/.claude/agents/` 에 둔다
- 검증 에이전트에는 읽기 도구만 준다 (`tools: Read, Grep, Glob`).
  고치지 말라고 적는 대신 고칠 수 없게 만든다
- 에이전트에는 규칙 파일과 **시트별로 자른** 워크북 덤프(`_raw/덤프/<시트 번호>__<이름>.txt` — `덤프.py --시트 N --검증용`.
  통짜 덤프는 Read 하다 죽는다 — 2026-10-18 S10-17), 그리고 `_raw/` 산출물(웹조사 JSON·완주 기록·계정매핑_추가분·시장데이터 캐시 ·
  자체검사.txt · 넘긴몫.json)을 준다. 만들면서 나눈 이야기는 주지 않는다
- 기계적으로 대조할 것
    깨진 시트 간 참조 / 따옴표 없이 부른 시트 이름
    부분합과 전체의 차이 / 시트가 선언한 단위와 실제 자릿수
    근거 4칸이 덜 찬 칸 / 같은 항목이 시트마다 다른 값으로 있는 곳
    규칙 파일의 각 줄과 워크북의 실제 상태
- 핵심 입력값은 서로 다른 경로로 한 번 더 조회해 대사한다.
  재무제표는 정리된 API와 공시 원문, 시장금리는 시세 화면과 공식 통계.
  허용 차이를 미리 정하고 넘으면 멈춘다. 어느 쪽이 맞는지는 고르지 않는다
- 읽기 전용 에이전트는 밖에 나가 다시 조회하지 못한다.
  재조회는 조회가 되는 대화에서 따로 하고, 받아 온 값만 에이전트에 넘긴다
- 적어 넣지 않은 항목은 항등식으로 찾는다. 개별 항목을 세지 말고
  전체에서 빼 나간다
    자산 총계 − 영업자산 − 비영업자산 = 0
    비용 총계 − 매출원가 태깅분 − 판관비 태깅분 = 0
    부채 총계 − 이자부부채 − 비이자부부채 = 0
  남는 금액은 「미분류」로 이름을 붙여 남긴다. 0으로 맞추지 않는다
- 검증 결과는 셋으로 가른다
    확인함 / 확인 못 함(원인 포함) / 사람이 볼 것(무엇을 판단해야 하는지)
  이 형식은 프롬프트가 아니라 에이전트 지시문에 적어 둔다
- 같은 자료를 같은 방식으로 다시 읽는 것은 검증이 아니다.
  에이전트를 갈라도 모델은 같다.
  자료의 해석이 걸린 자리는 「사람이 볼 것」으로 보낸다
- **독립 층은 둘이다**(2026-10-18 S10-08) — ① **엔진 = 워크북 대조**(`대조.py` — 파이썬 엔진과 엑셀 수식은 따로 구현한 셈이다)는 **아무 회사나**
  받는 범용 독립 층이고 대조 0곳(세 시나리오)이 통과 조건이다 ② **독립 재계산**(`검증2/독립/재계산.py` — 엔진 · 참조 모형 코드를 보지 않고 짠 셈)은
  **하이닉스 회귀 전용**이다(하이닉스 꼴 — 기본구조 · 값열 · 프로젝트를 박았다. 하이닉스 참조 판(최종5) 뒤의 새 갈래 — 국면 회전일수 · 할인표 · 기말 영구 ·
  T10 · 매출자본비율 · 저량 · 지표연동 · 수준지수 — 는 따라가지 않는다). 그래서 범용 회차는 **워크북이 지어져야** 독립 검증이 선다 — 짓기 · 붓기 ·
  재계산 · 대조는 건너뛰지 못한다(`회귀.py` · `시험모두.py` 가 키트 예시로 그 한 판을 늘 돈다)
- **엔진과 워크북의 대조는 계산식이 서로 다른지를 보는 것이 아니다.** 둘은 같은 구조를
  구현한 것이므로 계산식은 같아야 정상이다. 이 대조가 잡는 것은 **값이 엉뚱한 셀에
  들어갔는지, 참조가 깨졌는지, 스위치가 딴 데를 가리키는지**다 — 실제로 값을 틀리게
  하는 자리가 그쪽이다. **세 시나리오 전부**에 돌리고, 대조 항목은 계산 시트의 주요 행과
  결과 스칼라다 — 워크북의 모든 셀을 뜨는 것이 아니다. 대조가 무엇을 봤는지 함께 남긴다
- **스캐폴드를 고치면 엔진 회귀를 반드시 돌린다.** 계산기가 하나가 된 만큼
  스캐폴드와 엔진이 어긋나면 그 뒤의 모든 종목이 같이 틀린다. 수술 점검 목록에
  「완성 워크북들의 값을 엔진이 여전히 재현하는가」를 넣고, 통과 못 하면 배포하지 않는다.
  **한 명령은 `python 스크립트/시험모두.py`**(2026-10-18 S10-09 — `_*시험.py` 전부 + 값 회귀 + 짓기 · 붓기 · 재계산 · 대조 한 판, `--빠르게` 는 몇 분 ·
  `--병렬 4`). 값 회귀(`회귀.py`)는 옛 닻의 줄별 값과 **v13 원생 판의 줄 지문**(`회귀기준선/줄별_v13/` — 키트 예시 넷 · 설비 제조 참조 · 플랫폼 · 유통 기본값 판)을
  보고, `--엔진만` 이 아니면 키트 예시로 짓기 · 붓기 한 판을 돈다(S8 이 범위 지문을 승인하지 않아 모든 회사의 짓기가 멈춘 것을 값 회귀가 못 잡았다 — S10-01).
  **생성기 줄 명세를 고치면 범위 지문을 덧명세와 함께 승인한다** — `python 생성기/범위지문.py 승인 생성기/줄명세 --덧명세 생성기/납품시트/S14.jsonl
  생성기/납품시트/S15.jsonl 생성기/납품시트/S16.jsonl 생성기/납품시트/S17.jsonl --위치범위`(덧명세 없이 승인하면 15번이 읽는 13번 범위가 새로 막힌다 · S17 을 빼면 「[S17R196] 를 행 ID 로 풀 수 없다」로 명세를 못 읽는다 — 2026-10-25 Y3-2). 기준을 새로 굳히는 것은
  값이 바뀐 까닭을 저자가 확인한 뒤에만(`회귀.py --굳히기 이름=가정.json`).
  `_날짜둘시험.py` 는 엑셀(DispatchEx 따로 띄운 인스턴스)로 이월 판 한 판을 재계산 · 대조한다 — `시험모두.py` 의 엑셀 시험(홀로 돈다)이자 느린 시험이라
  `--빠르게` 에서 빠진다(`--엑셀없이` 면 짓기 · 붓기까지). 백테스트 회차(유니버스 62곳 등)는 날짜 둘로 다시 평가하지 않는다 — 재무기준일이 없으면
  τ = 0 이라 값이 그대로다(2026-10-25 저자 범위 한정)
- 사고가 나면 그 자리에서 이 파일에 한 줄을 추가한다.
  다음 회사를 평가할 때 그 줄부터 시작한다
- **모순 장부를 대조 목록에 넣는다.** 검증 에이전트는 `_raw/모순장부.json` 을 받아
  ① critical 미해결마다 닿는 행의 확인상태가 「확인완료」가 아닌지 ② 승격(시나리오·확인불가·
  모니터링)이 실제로 그 자리에 있는지(시나리오 승격이면 비관·낙관 근거 칸에 X-ID, 모니터링이면
  가정의 `신호`(볼 신호)에 지표) ③ 「해소」로 표시된 것의 해소 근거(원문·주석 페이지)가 있는지를 본다.
  **장부에 없는 모순을 새로 찾으면 고치지 않고 X-계열 후보로 목록에 낸다.**
- **커버리지를 함께 센다 — 오류 0 과 완료는 다르다.** 검사 오류 0 은 「적힌 것이 서로 어긋나지
  않는다」이고, 완료는 「값을 정하는 자리가 다 채워졌다」다. 12번 시점가정·4번 물량·단가 행 중
  「확인불가」·「[판단]」·「[미해결]」인 칸의 수를 세어 완주 기록 머리에 적는다. 이 수가 크면
  값 하나를 내는 대신 매트릭스로 보고한다 — 아스트라가 커버리지 72%에서 점 가치를 유보한
  것과 같은 자리다.
- 기계적 대조 목록에 **노트가 없거나 「미기재」인 직접 입력 칸**을 넣는다.
  값은 들어 있는데 어디서 왔는지가 없는 칸이 제일 조용히 지나간다
- **검증행이 잡는지 일부러 틀려 확인한다.** 점검만으로는 묻는 쪽이 놓친 자리를 못 잡는다
    구조 — 빈 워크북에서. 띠 지우기, 근거 열 오른쪽 셋 비우기,
           기준일을 값 없는 열에 복사, 참조 셀 글씨색 바꾸기,
           평가기준일을 날짜 값으로 넣었다 되돌리기
    값   — 값을 부은 뒤에. 가정 한 줄 지우기, 확인상태 한 칸 비우기, 원천 매출 두 배
  **사본에서 하고 끝나면 사본을 지운다.** 안 걸리는 것이 있으면 그 검증행을 고친다
- **형식도 센다.** 값만 세는 검증은 형식 결함을 통과시킨다.
  띠가 오류값이어도 시트 상태는 OK로 뜨고, 근거 열 넷 중 첫 열만 세면 나머지 셋이 비어도 통과한다
- **검증은 넷을 나란히 던진다 — V1 · V2 · V3 와 V4 동인지도검증.** (2026-10-16) V4(`.claude/갈래/V4_동인지도검증.md` →
  `_raw/검증_V4.md`)는 동인 지도(`_raw/동인지도.json`)와 엔진 `구조` · 가정 값 · 근거가 서로 맞는지 보고, 연결 검사 ㊶~㊽ 과 자체검사 52(시나리오 전파)의 결과를 읽는다 —
  고른 동인이 매출 · 원가 · 인건비 · 투자 · 운전자본 · 법인세로 끝까지 이어졌는지다. 다른 셋처럼 읽기 전용이고 목록만 낸다.
  연결 검사의 번호 · 뜻 · 등급은 「동인 지도 규칙 — 무엇이 무엇을 미는가」 절의 「연결 검사 — ㊶~㊿」 표가 정본이다.
  깊이 등급 3 은 V4 를 던지지 않고 연결 검사만 본다. **기호마다 맡은 갈래 하나**(`.claude/agents/검증.md` 「누가 무엇을 보나」 — ㊶~㊽ · 52 V4 ·
  ㊾ ㊿ · 거친 바퀴 · 멈춤대조 · 넘긴 몫 V3 · 검증행 1 · 3 · 11 · 14 · 15 · 16 V1 · 2 · 4~10 · 12 · 13 V2 — `_검사시험` · `_S10시험` 이 표와 검사 목록을 맞댄다)
- **넘긴 몫은 한 장부에 모은다**(2026-10-18 S10-02) — `python 스크립트/넘긴몫.py 가정.json` → `_raw/넘긴몫.json`: 자체검사가 15번으로 넘긴 줄(워크북
  마감 기록이 「마감」이면 닫힘) · 닫히지 않은 검토 경보 · 마지막 멈춤의 문항 · 범위 문항(답이 왔나) · 동인 지도의 성격 확정 대기 · 근거 칸의
  「[기본값]」 · 「[판단] 기본값」 딱지(사람 답 대신 둔 기본값) · V1~V4 「사람이 볼 것」 · 승격 없는 critical · 가정 줄에 잇지 않은 조사 축(「미배선 축」 · 2026-12-03). 납품관문과 8단계가 미결 0(또는
  `--사유` 로 적은 까닭)을 요구한다. **값 전체를 무의미하게 하는 빈칸**(예측 매출 0 · 인건비 0 · 법정세율 빈칸 · 유통주식수 0 · 상각 배분 빈칸)은 넘기지 않고
  자체검사가 오류로 막는다 — 워크북을 짓기 전에도.
  **15번으로 넘긴 자체검사 경보는 그 번호의 검토 의견으로 닫힌다**(2026-10-22) — 줄 끝의 「→ 15번 R-n(…) 가 판정」을 읽어 `검토의견.R-n` 이 있으면 자체검사에서도
  목록으로 내린다(15번 의견 칸과 같은 의견 하나 · 구조지문 규칙 같음 — `_넘김의견닫기`). 검토번호 표에 그 검사의 번호가 없어 닫힐 길이 없던 넘김 경보가
  옛 배포 관문을 막았다(실측: ㉔ ②-4 의 R-46 — 넘김 번호가 표에 빠진 검사가 열 곳이었다)
  **선언 밖 갈림은 검토 의견으로 닫지 않는다**(2026-10-22 · `자체검사.의견으로못닫음`) — ㉕ 의 「driver · 딸린행 밖에서 갈린 묶음」 · 「driver 가 비었는데」 ·
  「선언한 이야기와 실제로 민 칸이 다릅니다」는 검토번호 표에 R-62 가 있어도 닫히지 않는다. 축을 따라 같이 움직인 칸은 `딸린행` 으로 선언하고, 선언할 수
  없으면 기준으로 되돌린다(둘 중 하나이지 고백하고 넘어갈 자리가 아니다). 의견이 닫으면 「그 변수와 이에 연동되는 항목만
  변경했다」가 사실이 아닌 채로 관문을 지난다(실측: 운전자본 회전일수가 비관 · 낙관에서 갈렸는데 R-62 가 닫았다)

---

## 워크북 구조

**v13 에서는 가정 파일의 `기간` 이 열을, `구조` 가 줄을 정하고 생성기가 그 둘로 스캐폴드를 짓는다.** 칸의 실제 자리는
좌표 지도(`DCF_워크북_좌표지도.json`)가 정본이다 — 아래 열 배치 표(D~R)는 v12 판의 고정 배치이고 뜻(실적 · 잔여 · 상세 · 수렴 · 영구)만 그대로 쓴다.

**기간 열** — 전 계산 시트 공통. 마스터 정의는 `12. 가정_시나리오` 한 곳이고 나머지 시트의 머리 4~7행은 그곳을 수식으로 참조한다.

| 열 | D~F | G | H~L | M~Q | R |
|---|---|---|---|---|---|
| 라벨 | 실적 셋 (Y-2 A · Y-1 A · 당기 경과분 A) | 당기 잔여분 E | Y+1 ~ Y+5 E | Y+6 ~ Y+10 E (둔화 층) | 영구 |
| 구분 | 실적 | 추정 | 추정 (상세 층) | 추정 (둔화 층 — 연장할 때만 쓴다) | 영구 |
| 기간 길이 | 1.0 / 1.0 / 날짜에서 계산 | 날짜에서 계산 | 각 1.0 | 각 1.0 (안 쓰면 종료일을 비운다) | 1.0 |
| t (기말) | – | 잔여 | +1 ~ +5 | +6 ~ +10 | 마지막 사용 열과 같다 |

예측 열은 최대 11개(잔여분 + 10년)를 수용한다. **기본은 5년이고 6년차 이후 열(M~Q)은
예측기간 규칙의 연장 트리거가 성립할 때만 둔화 층으로 쓴다.** 「마지막 예측 열」을 가리키는 수식은
전부 열 개수 설정 셀을 읽는 동적 참조라, 몇 열을 쓰든 수식을 고치지 않는다.
근거 4칸(값·출처·기준일·확인상태)은 데이터 열 밖 **S~V 열**이다.

**라벨과 기간 길이를 손으로 적지 않는다.** 재무기준일(메타.재무기준일 — 없으면 평가기준일)에서 계산한다. 기준일이 6월 30일이면 경과분과 잔여분이 각각 0.5년이라 기본이 5.5년이고, 9월 30일이면 0.75와 0.25라 5.25년이며, 12월 31일이면 잔여분 열이 없어 5년이다. **열은 가정의 `기간` 이 정한다 — 안 쓰는 열이 없다**(v13 — 짓기가 그 가정의 기간으로 스캐폴드를 짓는다, S8-11. 옛 판의 「열 개수는
그대로 두고 안 쓰는 열은 비운다」는 v12 꼴이다).
| t (기중) | – | – | – | 잔여÷2 | 기말−0.5 | 기말−0.5 | 기말−0.5 | 기말−0.5 | 기말−0.5 | 마지막 기말 |

- **당기 경과분 실적 열은 재무기준일 잔액**(운전자본·유형자산 기초)을 담는다. 이 열이 없으면 첫 예측 열의 증감이 반년만큼 어긋난다
- **영구 열은 마지막 예측 연도의 다음 해 정규화 현금흐름**이다. 사양은 다섯이고 엔진과 워크북이 **같아야 한다**
    1. 매출: **영구기간 매출 = 최종 예측 연도 매출(연간 기준) × (1+g)** 하나다(증가율 경로는 영구기간 칸의 증가율 — 비우면 g).
       v12 의 「기간가중 평균」 선택지(영구 매출 기준 스위치)는 v13 에서 걷었다. **그래서 마지막 해가 사이클 정점이면 정점을 영원히 판다** —
       관측 구간에 사이클이 있는지 먼저 판정하고, 있으면 **최종 예측 연도가 평상시 수준에 오도록 예측기간 안에서 경로를 꺾거나**(예측기간 규칙 「사이클은 두 군데에서 담는다」)
       영구기간 열의 원가 줄 가정으로 수준을 손본다. 판정 근거와 어느 국면에서 예측기간이 끝나는지를 적는다
    2. 영업이익률: **영구기간 열의 매출 · 원가 · 급여 · 상각에서 결과로 나온다**(`구조.영구가치.영구이익기준 = 영구열` — 2번 41~43).
       마지막 해 손익을 통째로 (1+g)배 하는 것과 같아 **목표 마진율을 따로 둘 필요가 없다.**
       **손질하는 것은 사이클·일회성이 남아 있을 때뿐이고**, 그때는 원가 줄 가정의 영구기간 열(Normalization 가정)에 값을 적는다.
       12번 213 은 그 결과와 견주는 대조 기준값이다(2번 140, 비우면 「–」). 정규화는 **수준을 손보는 일**이지
       마진을 딴 데서 가져오는 일이 아니다
    3. 재투자: `재투자율 = g ÷ ROIC`로 정한다(2번 113 영구기간 순투자 = 재투자율 × 영구기간 NOPLAT). 영구기간 상각은 `구조.영구가치.영구상각`(추세 · 정상유지투자)
    4. 운전자본: 영구기간의 운전자본 증가는 따로 넣지 않는다 — **재투자율(g ÷ ROIC)이 대신한다**(영구기간 열의 재고자산 변동도 0)
    5. TV = 영구열 FCFF ÷ (영구기간 WACC − g), **마지막 예측 연도 말 시점**의 값이다
  **다섯 중 하나라도 두 곳에서 다르게 짜이면 주당가치가 갈린다.** 5단계에서 엔진과 워크북을 대조한다
- 할인 컨벤션은 스위치로 전환하되 **영구가치의 t는 컨벤션과 무관하게 마지막 예측 열의 기말 t와 같다**

**시트 구성** — 17개, 순서 고정(17 은 2026-10-23 W4). 명명은 `번호. 이름`, 계산 시트는 `_working` 접미사(v13 스캐폴드 · 2026-10-16 확인).

```
1. 주당가치         결과        9. NWC_working        계산
2. DCF             결과        10. Tax_working        계산
3. WACC_working    계산+입력    11. NOA_working        계산
4. Sales_working   계산        12. 가정_시나리오        입력
5. COGS_working    계산        13. 원천_재무제표        입력
6. SG&A_working    계산        14. 민감도              결과(도구 기입)
7. Payroll_working 계산        15. 검증                점검(검증 · 검토사항 — C-xx · R-xxx)
8. CAPEX_working   계산        16. Narrative와 숫자    결과(가정을 바꾸면 다시 적는다)
                                17. 동인 지도와 근거    결과(붓기 기입 — 모델 설계를 셀로)
```

**17. 동인 지도와 근거**(W4 · 2026-10-23). 모델 설계를 워크북에 셀로 남긴다. 줄은 동인 지도(`_raw/동인지도.json`)의
노드마다, 노드의 판단 칸마다 한 줄이다 — 노드 · 무엇에 연동 · 성격(변동비 · 준고정비 · 인건비 · 이익 연동 비용 · 고정비 · 조정 · 2026-10-27 옛 계단비 · 준고정비(인건비) · 이익 연동비)
· 산식(엔진 자리) · 가정 번호(12번 그 가정으로 가는 하이퍼링크) · 단위 · 근거 강도 · 근거 · 적용 값 · 근거 범위 하 · 상 · 범위 출처 · 같은 집단
자리(기저율) · 지속성 · 연동 계수와 수축 w(계수사전) · 민감도(변수 카드) · 결합 몫(결합민감도) · 읽는 상위 노드. 붓기(`_설계붓기` →
`설계시트.내용`)가 적고, 재료가 없으면 그 열을 비우고 재료 줄에 「없음(도구 이름)」 을 적는다. 동인 지도가 없으면 변수 카드의 가정 칸으로 대신
하고 검증 줄 「노드 수 차이」 가 그 공백을 보인다. 검증 줄 — 동인 지도 노드 수 · 시트에 적은 노드 수 · 차이(0 이어야 함) · 연동 빈칸 수(0 이어야
함) · 근거 강도 「추정」 칸 수 · 12번 [기본값] 딱지 줄 수. 빈 노드 줄은 워크북 마감이 접는다. **값을 정하지 않는다 — 옮겨 적을 뿐이다.**


**결합 민감도 구획**(W4) — `_raw/결합민감도.json` 의 주효과 몫 상위 여섯(가정 · 근거 범위 · 몫 · 표준화 계수 · 범위 출처) · 쌍 상호작용 상위
셋(곱항의 주효과 대비) · 판의 분위 다섯(5 · 25 · 50 · 75 · 95%) · 판 수와 설명력 · 기준 주당가치와 종가의 자리. 확률로 읽지 않는다(판의 분포).
1번 「주요 민감도」 의 가정 · 근거 칸 끝에 그 손잡이의 결합 몫을 붙인다.

**줄 이름**(W4) — 12번 원가 비율 줄 일곱(80 · 84 · 88 · 92 · 112 · 116 · 120)이 모두 이름 칸이다. 구조.원가줄[k].이름이 「경비 k (매출액 대비)」 의
「경비 k」 자리에 들어간다(판관 원가 줄 5 · 6 · 7 도). 판매량명칭 · 판매단가명칭을 준 매출 구분은 4 · 12 · 1번
「판매량 증가율」 · 「판매단가 변동률」 줄 이름을 그 낱말로 쓴다(판매량명칭이 구분 이름에 든 말이면 「<구분> 증가율」, 매출이면 「<구분> 매출
증가율」). 명칭이 이미 「<구분 이름> 」 으로 시작하면 앞의 구분 이름을 떼고 잇는다(「<구분> <구분> 매출 증가율」
겹침 없음 · 워크북 이름 칸 — `장부.구분뗀말` · 2026-11-01).

**연구개발비 자본화 구획**(2026-10-25 Y3-2 — `구조.투자.연구개발자본화 = 예` 일 때만 선다). 8번 「연구자산」(700) — 705 기초 · 701 (+) 연구개발비(실적 13번 536 ·
예측 · 영구 4번 54 × 12번 804 또는 원가 줄 k) · 702 (−) 상각비(마지막 FY 실적 · 누계 · 예측 · 영구 — 12번 434 회계연도로 그 앞 L 해를 SUMPRODUCT 로 모으고
12번 810 + d 를 더한다) · 703 기말(닫힌 식 — 누계 열만 굴림) · 706 차이(0 이어야 함) · 704 조정(701 − 702). 2번 「연구개발비 자본화」(110) — 115 · 119 · 116 · 117 ·
118 차이(0 이어야 함) · 영구가치 구획 141. 읽는 해가 빈 칸은 「확인 불가」(글)로 서고 엔진은 None 이다(대조가 건너뛴다).

**평가기준일 이월 구획**(2026-10-25 날짜 둘 — 재무기준일 ≠ 평가기준일인 회차에서만 선다 · 조건식 `기간.이월` · 줄 번호 정본 `연구/평가기준일_날짜둘_20261025/02_줄번호.md`).
12번 10 「재무기준일」(값 = 메타.재무기준일 · 값2 이월 연수 = (12번 6 − 12번 10) ÷ 365) — 12번 22 의 기준일 열이 이 칸을 읽는다. 13번 「재무기준일 뒤 ·
평가기준일까지 자본거래」(130) — 131 유입 현금 · 132 자기주식 취득 현금 · 133 배당 지급 현금 · 134 주식수 증가 · 135 주식수 감소(기준일 열 한 칸 + 근거 4칸 ·
빈칸은 0). 2번 주주가치 산정 구획 — 161 재무기준일 주주가치 · 162 이월 연수 · 163 자기자본비용 · 164 이월 계수 · 165 사이 자본거래 · 66 주주가치 (평가기준일) ·
67 유통주식수 (재무기준일) · 151 · 166 재무기준일 적용 주식수 · 167 사이 주식수 변동 · 152 적용 주식수 (평가기준일) · 68. 1번 121~125 가 그 줄을 보인다.
3번 14 의 E · 1번 68 은 평가기준일 시가총액이다. 15번 I-21 은 이월 판에서 영업가치 + 조정을 161 과 견주고 I-119 는 152 = 67 + 151 + 167 을 본다.
옛 판(같은 날)은 이 줄이 하나도 서지 않는다.

**접는 줄**(W4) — ① 구조.원가줄이 선언하지 않은 원가 번호의 12번 비율 줄(미사용 표지 · 까닭 「구조」) ② 판매량명칭이 매출인 구분의 판매단가
변동률 줄이 모든 시나리오에서 0 이면(가격 몫이 없다) ③ 매출원가 합계(5번 17)가 모든 시나리오 · 열에서 0 인 회사의 5번 몸통 ④ 0 인 선택 기능 줄
(주력 제품 매출 비중 · 재료비 및 경비 소계) ⑤ 17번의 빈 노드 줄. ②~⑤ 는 엔진 값으로 정한다(`미사용.구조접을줄` · 워크북마감).

**15번 마감 판정에 [기본값] 줄 수 · 17번 연동 빈칸 수(2026-10-24 결정 · W11).** 15번 「II. 완결성」 끝에 두 줄이 선다 —
C-109 「[기본값] 딱지 줄 수 (12번 근거)」(값 = 17번 196 — 붓기가 12번 근거 1 칸이 「[기본값]」 으로 시작하는 가정 줄을 센다) ·
C-110 「17번 동인 지도 연동 빈칸 수」(값 = 17번 194 수식). **구조가 쓰지 않는 줄(`미사용.접을줄` — 접히는 줄)의 [기본값] 은 세지 않는다** —
엔진이 읽지 않는 칸의 기본값이 마감을 막지 않게(NAVER 실측: 12번 [기본값] 딱지 8줄 가운데 6줄이 쓰지 않는 매출 구분 2 · 기타 · 주력 제품 비중 · 원재료 · 공공요금 줄,
엔진이 읽는 줄은 126 기말 인원 · 152 유형자산 처분·손상 둘). 둘 다 0 이어야 하고, 완결성 줄이라 **검토 의견으로 닫지 못한다** —
0 이 아니면 워크북 마감은 「미완」 이다. 닫는 길은 가정을 확인해 딱지를 바꾸는 것(사람이 확인한 값이면 출처 딱지 · 판단이면 「[판단]」 과 까닭)과
동인 지도의 노드에 연동을 적는 것뿐이다. 붓기는 17번 설계 내용이 실패해도 196 은 먼저 적는다(빈칸이면 C-109 가 미비로 운다).
워크북 마감은 미비의 자리를 함께 적는다(`워크북마감.빈칸자리` — 「12번 <번호> <이름>」 · 「17번 <노드>」).

**같은 공백을 세는 세 자리와 관계.** [기본값] 은 세 곳이 본다 — 겹쳐 막는 것이 아니라 막는 대상이 다르다.

| 자리 | 무엇을 막나 | 닫는 길 |
|---|---|---|
| 15번 C-109(이번) | **워크북 마감**(엑셀 납품물) | 가정의 딱지를 바꾼다(의견으로 못 닫음) |
| 넘긴 몫 장부 「기본값 확인 대기」(`넘긴몫.py`) | **납품관문**(워크북 납품) | 사람 답 · 닫는 사유 |
| 자체검사 ⑯ 출처 종류(R-154) | 막지 않는다 — 「기본값으로 둔 값 n개」 를 알린다 | — |

그래서 [기본값] 이 남은 회차는 워크북이 먼저 「미완」 으로 멈추고, 넘긴 몫이 닫혀도 납품관문이 워크북 마감 판정에서 다시 막는다.
**미완인 워크북을 내보내는 길은 없다** — 2026-10-24 결정의 뜻은 「사람 확인 전 값이 남은 워크북을 마감이라 부르지 않는다」 이다.

**워크북 1번 「이 주당가치가 나오려면」 되살림(2026-10-24 결정 ④ · W11).**
**결정 ④ — 되살린다.** 본선 질문의 (가) 「워크북 1번에 되살린다」 = `레터워크북_최적화_20261023/조문_W4.md` 3절의 (나) 「S01 에 되살린다」.
같은 3절의 (가)(문서를 v13 실제 꼴로 고치기)는 쓰지 않는다 — 「읽는 법과 띠」 의 약속 문장은 그대로 두고 아래를 덧붙인다.

- **「이 주당가치가 나오려면」**(1번 III — 가치 산정 요약 다음 · 주요 가정 요약 앞, `생성기/줄명세/S01.jsonl` S01R240 ~ S01R249 · S01R25{s}) —
  열은 첫 예측 열(연환산 — 머리 「2H26E (연환산)」 꼴) · 최종 예측 열 · 연평균 변화 · 읽는 법. 줄: 매출액(4번 55 연환산 · CAGR) · 매출 구분별 판매량 지수
  (4번 1s3 — 구조에 있는 구분만 선다 · 이름은 4번 그 줄의 이름을 읽어 구분 이름이 들어간다) · 영업이익률 · 매출원가율 · 판매비와관리비율 · CAPEX / 매출액(차이는 %p) ·
  FCFF(첫 열 ÷ 그 열의 기간 · 연평균은 두 끝이 양수일 때만) · 영구기간이 만드는 영업가치 몫(2번 54 ÷ 58) · 마무리 「이 가정들에서 계산한 주당가치」.
  연평균의 햇수 = 예측 열 기간 합 − 첫 열 기간. **읽는 법은 수식 문장이다**(「매출액 연환산 a에서 b까지 · 연평균 +c%」 — 하우스스타일대로 명사구 · 단문, 「~입니다」 · 화살표를
  쓰지 않고, 숫자 뒤 조사는 「까지」 로 받침과 무관하게). 주당 금액은 원이면 정수 · 그 밖은 소수 둘째 자리. 값은 다른 시트를 읽기만 한다(엔진 대조 밖 — `"대조": false`).
  매출원가 합계가 모두 0 인 회사(영업비용 한 줄)는 매출원가율 줄을 접는다(`미사용.구조접을줄` 1번 244).
- **「비관 · 기준 · 낙관은 어디서 갈리나」**는 v13 의 1번 「시나리오별 결과」 구획이 그 자리다. 빠져 있던 것을 더했다 — 주요 전제(12번 18) · 설정 근거(12번 19) ·
  적용 표시(12번 13 시나리오 번호 — 적용 중인 열에 「적용」 · 기호 대신 글) · 비관 대비 낙관 주당가치(배 — 1번 61 낙관 ÷ 비관, 붓기가 세 시나리오 엔진 값을 적은 칸).
  예측기간 평균 드라이버 줄(판매량 · 판매단가 · 원가 · CAPEX · 인원 · 정상 수준 · g)은 v13 에 이미 있다(49 ~ 60).
- 주의 — 12번 18 · 19(주요 전제 · 설정 근거)에 장부 자리표시(`{A:30:기준:FY2027E}`)를 적은 회차(MO 실측)는 1번에도 펴지지 않은 채 보인다. 12번에서도 같다(옛 공백 —
  붓기가 시나리오 서술을 펴서 적거나 원고에서 자리표시를 쓰지 않는 쪽으로. 이번에는 고치지 않았다).

**워크북 17번 「같은 집단 자리」 열의 80% 띠(2026-10-24 PM).** 17번 「같은 집단 자리」 열 끝에 ` / 80% 띠 …` 를 잇는다(`설계시트._띠글` — 변수 카드의 같은 세 갈래 · 띠 없음은 까닭).
판단 칸이 없는 노드는 엔진 자리(산식)에 적힌 가정 번호(`A-80 · A-711~718` 꼴)에서 띠가 있는 카드만 모아 `A-711 80% 띠 …` 로 적는다(`_노드띠글`).

**읽는 법과 띠** — 숫자 위에 문장을 한 겹 더 둔다. 주주가 이 파일을 열어 「이 값이 나오려면 회사가 무엇을 해야 하는가」를 시나리오 시트를 안 열고도 알 수 있어야 한다.

- `1. 주당가치`는 여덟 절이다. 평가 개요 / 가치 산정 요약 / **이 주당가치가 나오려면** / **비관·기준·낙관은 어디서 갈리나** / 시장가격 대비 / 시트별 작성 현황 / **이 워크북의 말 — 쉬운 뜻** / 셀 색상
- 「이 주당가치가 나오려면」은 아홉 줄에 마무리 한 줄이다. 매출액·매출 구분별 판매량·영업이익률·매출원가율·판관비율·자본적지출/매출·FCFF·영구기간.
  열은 `첫 예측 열(연환산) / 마지막 예측 열 / 연평균 변화 / 읽는 법`이고, **읽는 법 칸은 문장이며 수식으로 만든다.**
  「매출이 ○○에서 ○○으로 가야 합니다. 해마다 +○%씩입니다」처럼 값이 바뀌면 문장도 바뀐다.
  아홉째 줄은 영구 가정이 영업가치의 몇 %를 만드는지이고, 마무리 줄이 그래서 나오는 주당가치다
- 「비관·기준·낙관은 어디서 갈리나」는 `12. 가정_시나리오` B-1의 이름·세계 서술·관측 근거 세 줄을 세 열로 가져오고,
  그 아래 핵심 드라이버의 예측기간 평균(매출 구분별 판매량과 판매단가를 갈라서, 재료비율·매입단가·물가·연구개발비율·자본적지출 합·기말 인원·1인평균 인건비·영구기간 영업이익률(결과)·g)을 세 시나리오 나란히 둔다.
  적용 중인 열에 「◀ 적용」이 뜬다. 시나리오별 주당가치 기록 칸이 여기 있고, 비관 대 낙관 폭을 배수로 센다
- **모든 시트(열일곱) 머리에 띠를 둔다**(v13 스캐폴드는 2행 — 회사 · 평가기준일 · 적용 시나리오). v12 판의 띠는 3행에 「적용 시나리오 「기준 — 이름」 · 이 시트가 무엇으로 세우는지 한 문장 · 이 시트가 받는 가정의 예측 경로와 5년 평균」을 담았다.
  머리행 위, 틀 고정 영역 안이라 스크롤해도 보인다. 색은 시나리오 적용값과 같은 연보라다.
  `3. WACC_working`과 `13. 원천_재무제표`의 띠는 「시나리오와 무관」이라고 말한다
- **띠와 읽는 법 문장에 숫자를 손으로 옮겨 적지 않는다.** 전부 수식이다. 손으로 적는 순간 스위치를 돌려도 문장이 안 따라온다
- **시나리오별 결과 기록 칸은 회색이다.** 스위치를 돌려 나온 값을 옮겨 적는 자리라 입력 시트 셋 밖에 있는 유일한 예외이고, 입력 색(노랑)을 쓰지 않는다

**입력 위치 — 세 곳뿐**

| 시트 | 담당 | 성격 | 근거 열 |
|---|---|---|---|
| `12. 가정_시나리오` | 모든 추정 가정 | 판단 | 근거 |
| `13. 원천_재무제표` | 조회 원본 수치 (가공 금지) | 조회 | 출처·기준일·확인상태 |
| `3. WACC_working` | 할인율 구성요소 | 조회 + 판단 | 출처·기준일·확인상태 |

**나머지 열 시트는 100% 수식이다. 숫자를 직접 넣지 않는다.** 새 가정이 필요하면 `12. 가정_시나리오`에 만들고 수식으로 물어 온다.

**시나리오 스위치** — 스위치 셀 하나가 1/2/3으로 변환되고, 모든 적용값 행이 `INDEX(...)`로 선택한다.
변환은 `=IF(스위치="비관",1,IF(스위치="낙관",3,2))`로 짠다. **`MATCH`로 짜면 스위치가 비었을 때 0이나 오류가 나오고, `INDEX(범위, 0)`은 배열을 돌려주어 스칼라 자리에서 `#VALUE!`가 전 시트로 번진다.** 기본값을 기준 시나리오로 두면 비어 있어도 계산은 돌고, 비었다는 것은 검증행이 잡는다.
가정 한 묶음은 네 행이다 — `→ 적용값` / `· 비관` / `· 기준` / `· 낙관`.
**다른 시트는 적용값 행만 참조한다.** 비관·기준·낙관 행을 직접 참조하면 스위치가 무력화된다.

**주당가치의 분모는 유통주식수다.** 발행주식총수에서 자기주식을 뺀 값이고, 자기주식은 주주 몫이 아니기 때문이다. 원천 시트에 발행주식총수와 자기주식수를 각각 조회해 넣고 유통주식수는 **수식으로 뺀다.** 시가총액을 발행주식총수로 잡았다면 그 사실을 적고 어느 쪽을 썼는지 밝힌다. 재무기준일과 평가기준일이 다르면 13번 95 · 96 은 재무기준일 정기보고서의 주식수이고(평가기준일 주식수를 넣지 않는다 — 사이 변동 134 · 135 가 두 번 센다), 분모(2번 152)는 그 위에 사이 변동을 더한 평가기준일 적용 주식수다.

**형식도 센다.** 검증 체계가 값만 세면 형식 결함이 통째로 빠져나간다. 다음 넷을 세는 줄을 둔다.

- **모든 시트(열일곱) 머리에 띠가 있는가** (문장이 비었거나 오류값이면 확인 필요)
- **근거 열 넷을 다 세는가** (N열 하나만 세면 나머지 셋이 비어도 통과한다)
- **기준일이 값의 시점과 맞는가.** 한 행에 여러 열이 있으면 기준일도 열마다 다르다.
  **값이 있는 열만 적고, 한 날짜를 행 전체에 복사하지 않는다**
- **색이 규칙과 맞는가.** 다른 시트를 물어 온 값은 초록, 시나리오 적용값은 보라,
  직접 입력은 노랑이다. 참조인데 검정으로 남으면 어디서 온 값인지 화면에서 안 보인다

**검증은 자기 시트에서 먼저 운다.** 각 계산 시트의 검증 블록은 **그 시트가 물어 오는 입력이 비었을 때 그 시트에서** 「확인 필요」가 뜨게 짠다. 롤업으로만 잡히면 어느 시트가 원인인지 안 보인다. **결과값이 범위 안이라는 이유로 통과시키지 않는다** — 범위 안이면서 입력이 빈 상태가 있다.

**시나리오 서술** — 스위치 아래에 세 행을 둔다. 이름, 어떤 상황인지 두세 문장, 그 상황을 규정하는 관측 근거.
**값보다 먼저 채운다.**

**셀 색상**

| 표시 | 의미 |
|---|---|
| 파란 글씨 + 노란 배경 | 직접 입력 |
| 보라 글씨 + 연보라 배경 | 시나리오 적용값 (자동 선택) |
| 초록 글씨 | 다른 시트 참조 |
| 검정 글씨 | 계산식 |
| 회색 배경 | 기록 칸 (입력 시트 셋 밖의 유일한 예외) |

**표시형식**

| 종류 | 서식 |
|---|---|
| 금액·수량·일수 | `#,##0_);[Red](#,##0);"-"_);@` |
| 백분율 | `0.0%_);[Red](0.0%);"-"_);@` (WACC·g는 `0.00%`) |
| 배수 | `0.00"x"_);[Red](0.00"x");"-"_);@` |
| 베타 | `0.000_);[Red](0.000);"-"_);@` |
| 연수 | `0.00_);;"-"_);@` |
| 날짜 | `yyyy-mm-dd` |

원칙은 천단위 콤마, **음수는 빨간 괄호, 0은 하이픈.**

**검증 체계** — v13 은 점검을 `15. 검증` 한 시트에 모은다(정합성 C-xx · 검토사항 R-xxx — 목록은 `스크립트/점검목록.json`). 아래 원칙은 그 시트와 시트별 판정에 그대로 선다(v12 판은 시트마다 맨 아래에 검증 블록을 두고 「시트 상태」 한 줄로 롤업했다).

- 값이 맞는지보다 **값이 있는지**를 먼저 센다. 「이 시트의 입력 칸 중 빈 것이 몇 개인가」
- 규칙에서 값을 정해 둔 칸은 **그 값과 직접 대조한다.** 「유효한 값인가」가 아니라 「우리가 정한 값인가」
- 비율에 상한·하한을 걸어 있을 수 없는 값을 걸러낸다
- 롤업은 정확일치로 세지 않는다. 아래 시트가 「확인 필요 (2건)」으로 답하면 못 센다
- **롤업이 참조하는 범위를 막아 쓴다.** 전열(`D:D`)로 잡으면 도구에 따라 못 풀고,
  못 풀면 IFERROR가 삼켜 시트가 전부 실패로 보인다
- **빈 칸을 세는 범위에 머리 행·이름 행·계산 행을 넣지 않는다.**
  늘 비어 있어야 하는 자리라 세면 언제나 걸리고, 그러면 검증행을 아무도 안 본다
- **0과 빈칸을 가른다.** 무차입 회사의 차입금 0은 미입력이 아니다
- **결과 칸에도 하한을 건다.** 영업가치가 0인데 통과하는 일이 생긴다.
  가정 시트가 비면 원가와 판관비가 0이 되어 마진 100%짜리 모델이 조용히 만들어진다
- **판정 수식이 오류로 터지면 「확인 필요」로 떨어뜨린다.**
  `AND()`와 `OR()`는 인수를 전부 평가하므로 빈 칸이 섞이면 판정 칸 자체가 `#VALUE!`가 된다.
  `IFERROR(IF(조건,"OK","확인 필요"), "확인 필요 — 값이 비어 판정할 수 없다")`로 감싼다.
  **조용히 통과시키는 쪽이 아니라 크게 우는 쪽으로 보낸다**
- **글을 쓰는 칸도 센다.** 서술이 비면 값이 왜 그 값인지가 사라진다

**수식 유지보수** — 행을 추가하거나 지우면 다음 넷을 같이 고친다.

- 행 번호를 이름으로 부르는 딕셔너리
- 시트 간 참조를 문자열로 하드코딩한 자리
- 검증 블록의 범위
- 시트 이름을 텍스트로 적어 둔 안내문·라벨

**`#REF!`가 안 뜨는 어긋남이 제일 위험하다.** 옆 계정의 값이 조용히 그 자리에 앉는다.
