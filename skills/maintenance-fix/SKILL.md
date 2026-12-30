---
name: maintenance-fix
description: Diagnose a specific regression or production bug in an existing product and, when requested, deliver a small compatible fix. Use for maintenance and hotfixes. Route pipeline-only failures to ci-triage and broad visual refinements to ui-polish.
---

# Maintenance Fix

When the user requests hosted coding agents or a local versus cloud benchmark, apply the sibling [cloud-runners](../cloud-runners/SKILL.md) skill before assigning work. Offload isolated reproduction, fixes or tests. Keep production access and sensitive evidence local.

Start with the affected version, user-visible symptom and last known good behavior. Distinguish the currently deployed build from the development branch. For a diagnosis-only request, report the cause, confidence and smallest confirming check without changing the project.

## Find the failing boundary

- Trace one concrete input through the relevant client, service and persisted state. Use redacted fixtures, a sandbox or local reproduction. Avoid replaying production orders, payments, messages and webhooks.
- Compare the bad path with one working case. If development already contains a fix, verify the exact deployed revision and delivery path before proposing more code.
- Check repository rules for the maintenance branch, supported versions and forward integration. Preserve unrelated edits. Avoid moving staged work into a hotfix or resetting an active checkout.

## Make the smallest durable repair

1. Reproduce the pre-fix failure and record the expected invariant. Add a targeted regression check where practical. If the original environment is unavailable, describe the substitute and its limits.
2. Fix the layer that owns the invariant. Preserve older clients, stored data and wire formats unless the request covers migration. Keep unrelated cleanup, dependency upgrades and visual redesign out of the fix.
3. Test the original failure, the previously working case and a relevant retry or recovery. For an interrupted write, verify both final state and the number of side effects. For an update, test existing data alongside a fresh install.
4. Run required project checks. Reuse valid evidence for the same revision, build inputs and environment. Coordinate expensive builds with existing work through the project's resource controls. Escalate the scope only on evidence that the defect crosses a boundary.

Report affected versions, cause, regression evidence, what remains unverified, and the smallest rollback or containment option. Keep local, merged, deployed and verified-live states distinct. A release, production data repair or customer notification requires its own authorization.
