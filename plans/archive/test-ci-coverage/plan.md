---
gist: "Read me when: you need to shorten the passphrase-deck test gate and preserve coverage."
---

# Passphrase behavior, browser matrix and release verification

Reduce repeated parsing, fixture construction and equivalent assertions where the measurements support it. Preserve the existing full test and release paths. The [goal](goal.md) specifies what must pass.

## Baseline at 5f9dfae701fa7b544433d7b824e185d06b884207

Default branch `main`. These entries come from the tracked tree. Confirm branch protection, exact checks, timings and the complete local inventory in step 01.

- [.github/workflows/context.yml](../../../.github/workflows/context.yml) runs on pull_request, push, workflow_dispatch with jobs context. Entry points include `python3 scripts/secret_guard.py --tracked`, `python3 scripts/secret_guard.py --range "$BASE_SHA..$HEAD_SHA"`, `python3 scripts/plan_preflight.py --all`.
- [.github/workflows/test.yml](../../../.github/workflows/test.yml) runs on pull_request, push with jobs product. Entry points include `python3 scripts/verify_wordlist.py`, `npm test`, `python3 scripts/verify_release.py --self-test`, `python3 scripts/check_context.py`.

Compare `tests/fixtures/parity.json`, `tests/fixtures/exhaustive.json`, `tests/test_exhaustive.py` and `tests/browser/exhaustive.spec.js`. Keep one source per vector or invariant and load it once per process. Trace repeated wordlist validation and browser startup using the existing Playwright fixtures. Retain isolated browser contexts for storage and offline checks.

Keep independent Python and JavaScript implementations, browser lifecycle/PWA and offline behavior, randomness and truncation invariants, npm audit and release self-test. Cross-implementation parity intentionally evaluates both implementations.

## Steps

| Step | Evidence | Depends on |
| --- | --- | --- |
| [01-baseline](steps/01-baseline.md) | Test inventory, timing and candidate duplicate list | None |
| [02-reuse](steps/02-reuse.md) | Assertion map, parser counts and fixture isolation | 01-baseline |
| [03-guidance](steps/03-guidance.md) | Maintenance instructions and review decisions | 02-reuse |
| [04-verify](steps/04-verify.md) | Coverage, workflow parity and full gate results | 03-guidance |

## References

- [Ralph runner efficiency](https://github.com/dullroar/ralph-looper/pull/29) and [template efficiency](https://github.com/dullroar/repo-template/pull/13) show fixture reuse, full discovery and verification on the exact candidate.
- [LOS performance](https://github.com/dullroar/reg-driven-los-poc/pull/12) describes the baseline, assertion map and common gate. `compliance_poc` local commit `94da1e6b6530eb492391865dff952a411560dfc6` is the source prototype for counting parses, protecting mutations and refreshing changed input.
- [Ralph review workflow](https://github.com/dullroar/ralph-looper/pull/28) and [template guidance](https://github.com/dullroar/repo-template/pull/12) describe the implementation order, fresh review, decisions and shortcut log.
