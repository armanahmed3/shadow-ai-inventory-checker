#!/usr/bin/env python3
"""Shadow AI Inventory Checker — which AI apps already have access?

Unapproved AI apps connect to company mail, drives and admin consoles with
broad OAuth scopes, on personal accounts, with no owner and data egress to
vendors nobody vetted. Given an inventory of connected AI apps, this scores
the governance exposure app by app.

Verdicts: GOVERNED / REVIEW / EXPOSED (risk score: higher is worse).
CI exit codes 0 / 1 / 2. Python standard library only. No API keys.
"""
from __future__ import annotations
import argparse, json, sys

BROAD_SCOPES = {"mail", "gmail", "drive", "admin", "full_access", "files.all",
                "mail.readwrite", "drive.all", "directory", "calendar.all"}

def _broad(app: dict) -> list:
    scopes = [str(s).lower() for s in (app.get("oauth_scopes") or app.get("scopes") or [])]
    return [s for s in scopes if s in BROAD_SCOPES or s.endswith(".all") or "admin" in s]

def check_inventory(payload: dict) -> dict:
    if not isinstance(payload, dict): payload = {}
    apps = [a for a in (payload.get("apps") or []) if isinstance(a, dict)]
    findings, notes = [], []
    unapproved, broad, personal, ownerless, egress, stale = [], [], [], [], [], []
    for a in apps:
        name = str(a.get("name") or "(unnamed app)")
        if not a.get("approved"):
            unapproved.append(name)
        b = _broad(a)
        if b:
            broad.append(f"{name} ({', '.join(b)})")
        if str(a.get("account_type") or "").lower() == "personal":
            personal.append(name)
        if not a.get("owner"):
            ownerless.append(name)
        if a.get("data_egress") and not a.get("vendor_known"):
            egress.append(name)
        try:
            days = int(a.get("last_used_days") if a.get("last_used_days") is not None else 0)
        except (TypeError, ValueError):
            days = 0
        if days > 90:
            stale.append(f"{name} (unused {days}d, access still live)")
    risk = 0
    if unapproved:
        risk += min(40, 20 * len(unapproved))
        findings.append(f"unapproved AI app(s) x{len(unapproved)}: " + "; ".join(unapproved))
    if broad:
        risk += min(30, 15 * len(broad))
        findings.append(f"broad OAuth scopes (mail/drive/admin) x{len(broad)}: " + "; ".join(broad))
    if personal:
        risk += min(20, 10 * len(personal))
        findings.append(f"connected via personal account x{len(personal)}: " + "; ".join(personal))
    if ownerless:
        risk += min(20, 10 * len(ownerless))
        findings.append(f"no owner accountable x{len(ownerless)}: " + "; ".join(ownerless))
    if egress:
        risk += min(40, 20 * len(egress))
        findings.append(f"data egress to unknown vendor x{len(egress)}: " + "; ".join(egress))
    if stale:
        risk += min(20, 10 * len(stale))
        findings.append(f"stale access x{len(stale)}: " + "; ".join(stale))
    approved = [a for a in apps if a.get("approved") and a.get("owner")]
    if approved:
        notes.append(f"{len(approved)} app(s) approved with a named owner — governance exists for part of the estate")
    if not apps:
        notes.append("empty inventory — an empty list usually means nobody has looked, not that nothing is connected")
    risk = max(0, min(100, risk))
    verdict = "EXPOSED" if risk >= 60 else "REVIEW" if risk >= 25 else "GOVERNED"
    return {"organisation": str(payload.get("organisation") or payload.get("organization") or "(unnamed)"),
            "score": risk, "verdict": verdict, "findings": findings, "notes": notes,
            "apps": len(apps), "unapproved_apps": len(unapproved), "broad_scope_apps": len(broad),
            "personal_account_apps": len(personal), "ownerless_apps": len(ownerless),
            "unknown_vendor_egress": len(egress), "stale_access_apps": len(stale)}

def render_report(r: dict) -> str:
    lines = [f"Shadow AI Inventory Checker — {r['verdict']} (risk {r['score']}/100) for {r['organisation']}", ""]
    lines += [f"- {f}" for f in r["findings"]] or ["- No shadow-AI exposure found in this inventory."]
    lines += [f"+ {n}" for n in r["notes"]]
    lines += ["", {"GOVERNED": "Recommendation: keep the inventory current; review scopes quarterly.",
                   "REVIEW": "Recommendation: assign owners, approve or remove each app, and narrow broad scopes.",
                   "EXPOSED": "Recommendation: treat as an access incident — revoke unapproved broad-scope apps first, then rebuild the approved list with owners."}[r["verdict"]]]
    return "\n".join(lines)

def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("inventory", help="JSON file: organisation, apps")
    p.add_argument("--json", action="store_true", help="machine-readable result")
    a = p.parse_args(argv)
    with open(a.inventory, encoding="utf-8") as fh:
        r = check_inventory(json.load(fh))
    print(json.dumps(r, indent=2) if a.json else render_report(r))
    return {"GOVERNED": 0, "REVIEW": 1, "EXPOSED": 2}[r["verdict"]]

if __name__ == "__main__":
    sys.exit(main())
