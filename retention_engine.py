#!/usr/bin/env python3
"""Retention Money Calculator — item #217.

Rules (verified 11 Nov 2026; see README):
- Retention is a contractual term, not a statutory rate: the % and the
  release schedule are whatever the contract says. Common practice in
  Indian construction contracts is 5-10% of each running bill, often
  capped at 5% of contract value (sources: zaptiz.com, sitese.in,
  crestlineintelligence.com; CPWD GCC 2019 security deposit is 2.5%
  of each bill — government contracts differ, read yours).
- Common release pattern: 50% on completion, 50% after the defect
  liability period (DLP, typically 6-24 months). Both are user-editable
  defaults here, not rules.
- Retained amount = contract value x retention% (capped if a cap is set).
Estimates only — your contract governs; not legal advice.
"""
import datetime

def _num(value, field, minimum=None, maximum=None):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if n != n or n in (float("inf"), float("-inf")):
        raise ValueError("%s must be a finite number" % field)
    if minimum is not None and n < minimum:
        raise ValueError("%s must be >= %s" % (field, minimum))
    if maximum is not None and n > maximum:
        raise ValueError("%s must be <= %s" % (field, maximum))
    return n

def _inr(n):
    return "{:,.2f}".format(n)

def _opt_num(payload, field, default, minimum=None, maximum=None):
    v = payload.get(field, None)
    if v is None or v == "":
        return default
    return _num(v, field, minimum=minimum, maximum=maximum)

def _add_months(d, months):
    m = d.month - 1 + months
    y = d.year + m // 12
    m = m % 12 + 1
    day = min(d.day, [31, 29 if y % 4 == 0 and (y % 100 != 0 or y % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1])
    return datetime.date(y, m, day)

def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    cv = _num(payload.get("contract_value"), "contract_value", minimum=0.01)
    rp = _opt_num(payload, "retention_pct", 5.0, minimum=0, maximum=100)
    cap = payload.get("cap_pct", None)
    cap_pct = None if cap in (None, "") else _num(cap, "cap_pct", minimum=0, maximum=100)
    first = _opt_num(payload, "first_release_pct", 50.0, minimum=0, maximum=100)
    dlp = _num(payload.get("dlp_months", 12), "dlp_months", minimum=0, maximum=120)
    comp = payload.get("completion_date", None)
    comp_date = None
    if comp not in (None, ""):
        if not isinstance(comp, str):
            raise ValueError("completion_date must be a YYYY-MM-DD date string")
        try:
            comp_date = datetime.date.fromisoformat(comp.strip())
        except ValueError:
            raise ValueError("completion_date must be a valid YYYY-MM-DD date")
    return {"contract_value": cv, "retention_pct": rp, "cap_pct": cap_pct,
            "first_release_pct": first, "dlp_months": dlp,
            "completion_date": comp_date}

def build(inp):
    cv, rp = inp["contract_value"], inp["retention_pct"]
    raw = round(cv * rp / 100.0, 2)
    cap_amount = round(cv * inp["cap_pct"] / 100.0, 2) if inp["cap_pct"] is not None else None
    retained = min(raw, cap_amount) if cap_amount is not None else raw
    capped = cap_amount is not None and raw > cap_amount
    first = round(retained * inp["first_release_pct"] / 100.0, 2)
    second = round(retained - first, 2)
    comp = inp["completion_date"]
    dlp_end = _add_months(comp, int(inp["dlp_months"])).isoformat() if comp else None
    return {
        "title": "Retention %.1f%% on Rs %s — Rs %s held" % (rp, _inr(cv), _inr(retained)),
        "inputs": {"contract_value": cv, "retention_pct": rp, "cap_pct": inp["cap_pct"],
                   "first_release_pct": inp["first_release_pct"], "dlp_months": inp["dlp_months"],
                   "completion_date": comp.isoformat() if comp else None},
        "retained_amount": retained, "uncapped_amount": raw,
        "cap_amount": cap_amount, "capped": capped,
        "first_release": first, "second_release": second,
        "first_release_pct": inp["first_release_pct"],
        "second_release_pct": round(100 - inp["first_release_pct"], 1),
        "dlp_months": inp["dlp_months"], "dlp_end_date": dlp_end,
        "breakdown": [
            "Contract value: Rs %s" % _inr(cv),
            "Retention %.1f%%: Rs %s" % (rp, _inr(raw)),
        ] + (["Cap %.1f%% of contract value (Rs %s) applies — retained capped at Rs %s" % (inp["cap_pct"], _inr(cap_amount), _inr(retained))] if capped else []) + [
            "Total retained: Rs %s" % _inr(retained),
            "Release 1 — %.1f%% on completion: Rs %s" % (inp["first_release_pct"], _inr(first)),
            "Release 2 — %.1f%% after defect-liability period (%.0f months): Rs %s" % (100 - inp["first_release_pct"], inp["dlp_months"], _inr(second)),
        ] + (["Defect-liability period ends: %s" % dlp_end] if dlp_end else []),
        "footnotes": [
            "5% is a common-practice default, not a legal rate — your contract's % governs.",
            "50/50 release and the DLP length are editable defaults; CPWD government contracts use different terms (security deposit 2.5% per bill).",
            "Estimate only — not legal or tax advice. Check your contract and a CA/lawyer.",
        ],
    }

def export_text(result, fmt):
    lines = []
    if fmt == "md":
        lines.append("# " + result["title"]); lines.append("")
        lines.append("**Total retained:** Rs %s" % _inr(result["retained_amount"]))
        lines.append("**Release on completion (%.1f%%):** Rs %s" % (result["first_release_pct"], _inr(result["first_release"])))
        lines.append("**Release after DLP (%.1f%%):** Rs %s" % (result["second_release_pct"], _inr(result["second_release"])))
        lines.append("")
        lines.append("## Breakdown")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        lines.append("## Notes")
        for f in result["footnotes"]:
            lines.append("- " + f)
    else:
        lines.append(result["title"])
        lines.append("Total retained: Rs %s" % _inr(result["retained_amount"]))
        lines.append("Release on completion: Rs %s" % _inr(result["first_release"]))
        lines.append("Release after DLP: Rs %s" % _inr(result["second_release"]))
        lines.append("")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        for f in result["footnotes"]:
            lines.append("- " + f)
    return "\n".join(lines) + "\n"
