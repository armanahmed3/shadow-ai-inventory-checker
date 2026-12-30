# shadow-ai-inventory-checker — Shadow AI Governance: Score Connected AI Apps, OAuth Scopes and Data Egress

**Which AI apps already have access to your mail and drives? Score the inventory: unapproved apps, broad OAuth scopes (mail/drive/admin), personal accounts, no owner, data egress to unknown vendors, and stale access nobody revokes. 0–100 risk score, GOVERNED / REVIEW / EXPOSED verdict.**

46% of 400 IT/security workers were confident unapproved AI apps are connected to their company systems (DNSFilter, reported Dec 2026). Shadow AI is not a hypothetical — it is an access list nobody owns. This checker makes it one.

## Features

- **Unapproved apps** — connected AI tools nobody approved (+20 risk each)
- **Broad OAuth scopes** — mail, drive, admin and `.all` scopes named per app (+15 each)
- **Personal accounts** — company data reachable through a personal login (+10 each)
- **No owner** — nobody accountable for revoking or reviewing the app (+10 each)
- **Unknown-vendor egress** — data leaving to a vendor nobody vetted (+20 each)
- **Stale access** — unused 90+ days with access still live (+10 each)
- **GOVERNED / REVIEW / EXPOSED verdict** with CI exit codes 0 / 1 / 2, so an inventory export can gate a security review
- **Zero dependencies, no API keys, no network** — Python 3.9+ standard library only

## Quickstart

```bash
git clone https://github.com/armanahmed3/shadow-ai-inventory-checker
cd shadow-ai-inventory-checker

# Check the bundled fictional company inventory
python3 shadow_ai_inventory_checker.py fixtures/company-ai-inventory.json

# Machine-readable result for a pipeline
python3 shadow_ai_inventory_checker.py fixtures/company-ai-inventory.json --json

# Run the tests (14 tests)
python3 -m unittest -v
```

Live demo (runs in your browser, nothing uploaded): https://huggingface.co/spaces/flexfitfury9/shadow-ai-inventory-checker

## Example output

```text
Shadow AI Inventory Checker — EXPOSED (risk 100/100) for fictional-logistics-co

- unapproved AI app(s) x2: QuickSummarise Free; ChatWithDocs Pro
- broad OAuth scopes (mail/drive/admin) x2: QuickSummarise Free (mail, drive); ChatWithDocs Pro (drive.all, admin)
- connected via personal account x2: QuickSummarise Free; ChatWithDocs Pro
- no owner accountable x2: QuickSummarise Free; ChatWithDocs Pro
- data egress to unknown vendor x2: QuickSummarise Free; ChatWithDocs Pro
- stale access x1: QuickSummarise Free (unused 140d, access still live)
+ 1 app(s) approved with a named owner — governance exists for part of the estate

Recommendation: treat as an access incident — revoke unapproved broad-scope apps first, then rebuild the approved list with owners.
```

(The fixture is fictional. A clean inventory — approved, owned, narrow scopes — scores 0 GOVERNED.)

## Input format

```json
{"organisation": "fictional-logistics-co",
 "apps": [{"name": "Notes AI", "approved": true, "oauth_scopes": ["calendar.read"],
           "account_type": "company", "owner": "ops-lead", "vendor_known": true,
           "data_egress": true, "last_used_days": 3}]}
```

## Limitations (honest)

- It scores the inventory you give it. Apps connected outside your identity provider's view will not appear — export from Google Workspace / Microsoft 365 admin, and treat an empty list as "nobody has looked".
- Scope matching covers common broad scopes and `.all`/`admin` patterns; normalise vendor-specific scope names first.
- Risk weights are a triage heuristic, not a compliance standard. Tune thresholds to your policy.

## Roadmap

- Google Workspace / Microsoft 365 OAuth grant export adapters
- Per-app remediation list (revoke / narrow scope / assign owner)
- Inventory diff between reviews (new shadow apps since last check)

## GitHub topics to set

`shadow-ai` `ai-governance` `oauth` `ai-security` `access-control` `llm-security` `python` `ai-engineering` `audit` `ci`

## Author

Built by **Arman Ahmed** (Karachi, Pakistan) — AI engineering: AI receptionists, chatbots, voice agents, MCP tooling and automation for clinics and service businesses. Open to remote AI roles and client projects: https://github.com/armanahmed3

## License

MIT — see [LICENSE](LICENSE).
