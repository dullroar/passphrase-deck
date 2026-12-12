# Verification

Measured baseline `06fea11726aece8d4a0fb059839322d346982cf0` and candidate `ec8f1881e67195a2f063f14a2ff56b8433e3bb3d`. The candidate contains guidance and records. It changes no application code, test, fixture, dependency lock, workflow or release script. [Assertion ownership](assertions.md) records why the existing assertions and their execution boundaries remain. The separate [review record](review.md) names the fixed review snapshot, its decision and follow-up evidence.

## Coverage and negative probes

The paired runs compared the 72 Python test IDs and 107 Chromium test IDs against the baseline. Both retain their independent Python and JavaScript checks, deterministic test inputs, real randomness paths, actual browser contexts, offline and storage behavior, wordlist checks, release self-test and dependency audit. The browser collection has one implicit Chromium project. Exact IDs and mapped invariants are in [baseline](baseline.md) and [assertions](assertions.md). No assertion was retired. [Reuse](reuse.md) records the no-change decision and measured cost ceilings.

On scratch copies, the original exhaustive and truncation fixtures each passed their matching Python fixture-equality test. Changing one numeric field in each fixture made the same respective test fail at that assertion with exit 1. The saved `negative-probe-summary.log` records test identities and statuses without outputs. These two probes cover their specified mutations, not every possible failure.

## Workflow parity

The Git diff has no changes to `.github/workflows`, scripts, dependency locks or tests. `test/product` retains pull-request and main-push triggers, read permission, Ubuntu 24.04, pinned actions, Python 3.12, Node 22, wordlist verification, Python discovery, pinned browser installation, npm audit, Chromium, release self-test and context checks. `context/context` retains pull-request, main-push and dispatch triggers, read permission, full checkout, tracked secret scan, PR-only range scan, plan preflight, pinned controls and always-attempted report upload. Neither workflow defines tag, schedule, release or deployment events. No live publication was performed. An uploaded artifact alone is not evidence that its content is valid; the operator verifies the exact candidate report separately.

## Paired local runs

Three alternating-order pairs ran on clean detached scratch clones, using the same installed pinned Playwright and Chromium, local Python 3.12.3, Node 24.15.0 and npm 12.2.2. Each run passed wordlist verification, 72 Python tests, 107 Chromium tests, release self-test, context checks and plan preflight. All 72 Python IDs matched between each pair; Playwright collection matched all 107 browser IDs. Both clones separately passed `npm audit --audit-level=high` and the tracked secret guard. The timed runs omit dependency installation and the separate network audit.

| Pair | Baseline seconds | Candidate seconds |
| --- | ---: | ---: |
| 1 | 23.26 | 23.27 |
| 2 | 23.01 | 22.87 |
| 3 | 23.47 | 23.46 |
| Median | 23.26 | 23.27 |

Ranges were 23.01–23.47 and 22.87–23.46 seconds. Population variances were 0.035 and 0.060 seconds squared. Three pairs are too few to infer a stable difference; the changes do not modify test execution. Do not extrapolate local results to hosted Node 22 runners.

An independent unittest result harness on both clean clones recorded 72 methods, 59 subtests, zero subtest failures and zero skips on each. Method and subtest IDs matched after normalizing the checkout root only. This comparison covers Python subtests; the 107 browser case comparison uses Playwright collection. Raw pair, collection, audit, guard and subtest logs remain in the execution scratch directory outside Git.

## Hosted evidence

PENDING: operator will record exact candidate run attempts, checkout revision, check results and controls report content.

## Hosted implementation candidate

[PR #18](https://github.com/dullroar/passphrase-deck/pull/18) had base `06fea11726aece8d4a0fb059839322d346982cf0`, implementation head `ec8f1881e67195a2f063f14a2ff56b8433e3bb3d` and synthetic candidate `e64098b4442b79830a707dd3022abc171d1bbb72`. The candidate had the recorded base and head parents and its tree matched the head tree.

- `.github/workflows/context.yml` attempt 1 completed with `context` (success). [Actions run](https://github.com/dullroar/passphrase-deck/actions/runs/49036925976)
- `.github/workflows/test.yml` attempt 1 completed with `product` (success). [Actions run](https://github.com/dullroar/passphrase-deck/actions/runs/49036925958)

The archive update requires an independent exact-head run before merge. The PR keeps that final hosted result and merge record.

Both jobs checked out `e64098b4442b79830a707dd3022abc171d1bbb72`. Product verified 72 Python tests, 107 Chromium cases, dependency audit and the release self-test. The context job passed the PR-only range scan and uploaded a nonempty `controls-report`. Its `repository_revision` matches the checked-out candidate. The report retains schema, tool and control revisions, the `ci` profile, config digest, passing overall status and the same seven passing check IDs. The final archived candidate requires the same artifact check before merge.
