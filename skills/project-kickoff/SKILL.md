---
name: project-kickoff
description: Start a new product, app or service from an idea or an empty repository. Use for a new project's first working user journey, local setup and initial CI plan. Skip feature additions to established products.
---

# Project Kickoff

When the user requests hosted coding agents or a local versus cloud benchmark, apply the sibling [cloud-runners](../cloud-runners/SKILL.md) skill before assigning work. Offload independent work on an approved base. Keep unpublished scaffolding local.

Identify the first user, the action they need to complete and the visible result worth shipping. Decide what can wait until a second iteration. A planning request ends with a decision and acceptance checks. When implementation is requested, deliver the first usable path.

## Choose a starting point

- Check the intended directory, existing files, project instructions and target platforms. Confirm that a template or an old checkout is safe to reuse before writing there. A checkout with no commits can still contain someone's work.
- For each requested client, agree on a small example input, expected state, error and recovery. Decide which behavior is shared and which depends on platform APIs. Resolve routine choices from the user's stack and available tools.
- If a previous product offers a useful pattern, verify it against this project's constraints. Reuse only authorized code. Give this product its own identifiers, environment variables, data locations, ports and test fixtures. Leave signing identities, analytics keys, production endpoints, customer data and release automation behind.
- Ask only when a decision changes ownership, data boundaries, irreversible costs or a core product promise and cannot be inferred safely.

## Prove the first journey

1. Connect the actual entry point to the smallest working action and visible outcome. Use local test data. Label any simulated service and document how to replace it.
2. Verify the result across a restart when persistence matters. Exercise the most expensive failure to recover from, such as a repeated submission after a connection loss. Check that a fresh user can recover.
3. Provide one reproducible fast check from a clean environment. Record prerequisites, example configuration without secrets, the run command and how to reset only disposable data. Verify the commands you give.
4. For requested CI setup, distinguish quick PR checks from full release checks. Check available runner labels, isolate untrusted work from release credentials and keep the final status meaningful on skipped or missing jobs. Measure a first run before adding caches or parallel jobs. Avoid depending on a personal machine path or a paid service by default.

Finish with what the user can run today, the verified result, the largest remaining risk and the next small milestone. Creating remote repositories, registering apps, provisioning paid services and publishing each require authorization for that action.
