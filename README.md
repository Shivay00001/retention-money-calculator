# Retention Money Calculator

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Retention % on contract value -> amount retained and a release schedule (default 50% on completion + 50% after the defect-liability period — both editable). The % is contractual, not statutory. **Estimate only — verify with your CA / contract.**

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules (verified 11 Nov 2026)

- Retained amount = contract value x retention% (capped at cap% of contract value if a cap is set).
- Release 1 = retained x first-release%; release 2 = the remainder, due after the defect-liability period.
- DLP end date = completion date + DLP months.
- 5% is a COMMON-PRACTICE default, not a legal rate: Indian construction contracts commonly retain 5-10% of each running bill, often capped at 5% of contract value; CPWD GCC 2019 government contracts use a 2.5% security deposit per bill instead. The common release pattern is 50% on completion + 50% after the DLP (typically 6-24 months). Your contract governs.

Sources (11 Nov 2026 search): zaptiz.com/glossary/retention-money, sitese.in/blog/retainage-retention-money-construction-india, crestlineintelligence.com/blogs/retention-money-construction-india.