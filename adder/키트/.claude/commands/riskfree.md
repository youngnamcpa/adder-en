---
description: Fetch the latest US Treasury daily par yield curve (10-year risk-free rate) and Damodaran US equity risk premium data.
argument-hint: "[--date YYYY-MM-DD]"
---

# /riskfree — Check US Risk-Free Rate & Market Parameters

Run `python -X utf8 스크립트/market_data.py --country US $ARGUMENTS` from the working folder and summarize the US 10-year Treasury yield, equity risk premium, and reference date in English.

The tool needs the valuation date. When `$ARGUMENTS` has no `--date`, add `--가정 가정_<TICKER>.json` if the folder has an assumptions file (the tool reads the valuation date from it), otherwise `--date <today, YYYY-MM-DD>`. Without either it stops with `--date(평가기준일) 또는 --가정 이 있어야 합니다`.

Values are cached per valuation date (`_raw/시장데이터_US_<date>.json` and the shared cache). If the output shows `확인 불가` (could not be verified) for values that should exist, a failed download was cached: run the same command again with `--refresh`.
