#!/usr/bin/env python3
"""Sim tests for Retention Money Calculator (no server, no LLM).

Run: python3 test_sim.py
"""
import sys

import retention_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def main():

    # acceptance: Rs 1cr, 5% -> 5L retained; 50/50 -> 2.5L each; DLP ends 2027-06-01
    r = retention_engine.build(retention_engine.parse_inputs({
        "contract_value": 10000000, "retention_pct": 5, "first_release_pct": 50,
        "dlp_months": 12, "completion_date": "2026-06-01"}))
    check("retained 500000", r["retained_amount"] == 500000, str(r["retained_amount"]))
    check("first 250000", r["first_release"] == 250000)
    check("second 250000", r["second_release"] == 250000)
    check("dlp end 2027-06-01", r["dlp_end_date"] == "2027-06-01")
    check("not capped", r["capped"] is False)
    # defaults: retention_pct defaults to 5, first release to 50
    r = retention_engine.build(retention_engine.parse_inputs({"contract_value": 2000000}))
    check("default 5% = 100000", r["retained_amount"] == 100000)
    check("default first 50000", r["first_release"] == 50000)
    # cap: 10% of 1cr = 10L raw, cap 5% = 5L -> capped at 5L
    r = retention_engine.build(retention_engine.parse_inputs({
        "contract_value": 10000000, "retention_pct": 10, "cap_pct": 5}))
    check("cap applies 500000", r["retained_amount"] == 500000)
    check("capped flag", r["capped"] is True)
    check("uncapped 1000000", r["uncapped_amount"] == 1000000)
    # cap above raw -> no capping
    r = retention_engine.build(retention_engine.parse_inputs({
        "contract_value": 10000000, "retention_pct": 5, "cap_pct": 10}))
    check("cap above raw no cap", r["retained_amount"] == 500000 and r["capped"] is False)
    # custom split 70/30
    r = retention_engine.build(retention_engine.parse_inputs({
        "contract_value": 1000000, "retention_pct": 5, "first_release_pct": 70}))
    check("70/30 split", r["first_release"] == 35000 and r["second_release"] == 15000)
    # DLP month-end clamp: 2026-01-31 + 1 month = 2026-02-28
    r = retention_engine.build(retention_engine.parse_inputs({
        "contract_value": 1000000, "completion_date": "2026-01-31", "dlp_months": 1}))
    check("dlp month clamp", r["dlp_end_date"] == "2026-02-28", str(r["dlp_end_date"]))
    # validation
    for bad, why in [
            ({"contract_value": 0}, "zero contract"),
            ({"contract_value": 100, "retention_pct": 101}, "retention > 100"),
            ({"contract_value": 100, "retention_pct": -1}, "negative retention"),
            ({"contract_value": 100, "first_release_pct": 150}, "first release > 100"),
            ({"contract_value": 100, "completion_date": "31-01-2026"}, "bad date"),
            ("not a dict", "non-dict"),
    ]:
        try:
            retention_engine.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    r = retention_engine.build(retention_engine.parse_inputs({"contract_value": 10000000}))
    md = retention_engine.export_text(r, "md")
    check("export md has retained", "500,000.00" in md, md[:200])
    check("export txt has release", "250,000.00" in retention_engine.export_text(r, "txt"))

    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
