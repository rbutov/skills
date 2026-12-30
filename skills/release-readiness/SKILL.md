---
name: release-readiness
description: Check a candidate build for TestFlight, App Store, Google Play or a coordinated web and backend rollout. Use for first releases, store drafts, submission readiness and release blockers. A readiness check is read-only.
---

# Release Readiness

When the user requests hosted coding agents or a local versus cloud benchmark, apply the sibling [cloud-runners](../cloud-runners/SKILL.md) skill before assigning work. Offload only read-only analysis of sanitized evidence. Keep signing, account access, submissions and release actions local.

Establish the requested destination and action for each platform. Distinguish readiness review, build upload, draft preparation, submission, approval and public rollout. Carry forward explicit holds. A request for a draft ends at the draft, even when the next button is available.

## Trace one candidate per destination

Record only applicable fields. Use redacted evidence and a timestamp for changeable remote states.

| Evidence | Decisive check |
| --- | --- |
| Source and artifact | Match the reviewed revision or build provenance, version, build number, app ID, signing channel and target environment. Flag missing provenance. |
| Distribution | Read the actual track, processing status, selected artifact and review state. Verify the selected build even if a newer upload exists. |
| Backend | Match deployed service versions, environment and flags to the candidate. Check compatibility with currently installed clients and a safe rollback order. |
| Product | Verify launch, upgrade, primary action, interrupted flow and recovery. Separate simulator, physical device, sandbox and live observations. |
| Store and policy | Check required locales, approved screenshots, privacy declarations, review access and applicable product availability. Verify uncertain current requirements with the platform's official documentation. |
| Monetization | Where relevant, check product IDs, entitlement restoration, test versus live ads and whether the intended storefront can see the products. Avoid real purchases. |

For each destination, classify findings as **blocking**, **unverified** or **advisory**. A passing local test cannot establish remote processing, store approval or device behavior. A backend deployment cannot establish that a mobile build uses it. Recheck stale evidence after a build, environment or flag changes.

## Respect the requested stopping point

- For review only, return a per-platform decision for the requested stage, with the exact blocker, evidence and smallest decisive next check. A candidate can be ready for internal testing while public release remains blocked.
- For separately authorized actions, verify account, destination and artifact immediately before the change. Read back the result. If an upload or submission times out, reconcile the remote state before retrying. Stop on uncertain identity or duplicate risk.
- Keep billing, budgets, service quotas and spending limits unchanged. Never include keys, tokens, reviewer credentials or access links in reports. Do not submit, enable sales, change production or roll out beyond the user's authorization.
