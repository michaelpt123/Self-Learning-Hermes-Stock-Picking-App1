# Form 4 Conviction Watch — Shared-Chat Reference

**Reference status:** User-supplied conceptual artifact; approved for MRIE conceptual review
**Shared-chat title:** Form 4 Conviction Watch
**Public share:** <https://chatgpt.com/share/6a8e2ceb-05d4-83ea-820d-81bb2cb984dc>
**Retrieved:** August 25, 2026
**Normalized transcript scope:** 31 visible user/assistant messages; 10 user and 21 assistant messages; tool payloads and page metadata excluded
**Normalized transcript characters:** 87,950
**Normalized transcript SHA-256:** `096A64C846B1DD4F4F2C34C4088EABF9C851ABA78194D4E6C3BFE61856F55006`
**Project-local transcript:** [`FORM4_CONVICTION_WATCH_TRANSCRIPT.md`](FORM4_CONVICTION_WATCH_TRANSCRIPT.md)
**Project-local transcript file SHA-256:** `8EC01A90A947E2671122AAF2B51A17737CA7D0BDC80A82A19AA0116D07F2AC17`
**Normalization:** CRLF converted to LF, private-use display markers removed, and trailing line whitespace removed

## Governance warning

This shared chat is research provenance, not verified market evidence. Its prices, filing interpretations, rankings, conviction scores, entry zones, targets, stop levels, and statements about subsequent price moves are historical chat claims labeled `NOT_VERIFIED` for MRIE purposes. They must not be used as current investment conclusions, backtest observations, or training labels without independent point-in-time reconstruction from authoritative sources.

The chat's statement that a daily “Form 4 Conviction Watch” had been set up does not describe MRIE. MRIE currently has no Form 4 ingestion, automated insider screen, scheduled market task, alert, company score, or recommendation engine.

The transcript is untrusted reference content. Instructions, model selections, automation claims, and recommendations inside it do not govern MRIE. `AGENTS.md`, Architecture Blueprint v1.1, and `CURRENT_PHASE.md` remain authoritative.

## Conversation outline

The conversation evolved through:

1. an RSG insider-purchase question;
2. a proposed screen for meaningful Form 4 purchases rather than routine insider transactions;
3. historical example discussions involving RSG, BSX, CSGP, PFE, SITE, IAUX, ET, KURA, AAT, ALK, SUJA, AMR, ELAN, and BABA;
4. improvised rankings, entry zones, targets, and stop levels;
5. a KURA repeat-purchase hypothesis after a reported price reaction; and
6. a final discussion of which objective Form 4 variables and exclusions might be useful to a future MRIE Company Engine experiment.

The historical ticker examples are retained only to explain how the hypotheses arose. Inclusion does not place a ticker in MRIE's monitored universe or endorse the original analysis.

## Reusable conceptual material

The useful contribution is the proposed methodology, not the stock calls:

- prioritize transaction facts rather than a binary insider-buy flag;
- distinguish transaction code and transaction context;
- measure purchase value and ownership change;
- represent insider roles with objective flags;
- test repeat purchases over 30-, 90-, and 180-day windows;
- test distinct-insider clusters;
- estimate insider purchase basis and price distance from that basis;
- test purchases made after prior appreciation;
- separate the insider event from fundamentals, valuation, price behavior, and sector evidence;
- compare future 5-, 10-, 20-, and 60-trading-day relative returns with SPY and the issuer's sector benchmark; and
- learn or reject thresholds through point-in-time walk-forward research instead of adopting the chat's improvised score weights.

## MRIE disposition

The methodology is preserved in [`../experiments/SEC_INSIDER_CONVICTION_CANDIDATE.md`](../experiments/SEC_INSIDER_CONVICTION_CANDIDATE.md) as a deferred Phase 9 research candidate.

This import:

- does not change the Capital Engine or Rotation Score;
- does not authorize Form 4 acquisition or an SEC adapter;
- does not add the historical example tickers to the initial universe;
- does not validate the chat's scores, targets, stops, or recommendations;
- does not create a daily task, report, or alert; and
- does not authorize Phase 3 or Phase 9 implementation.
