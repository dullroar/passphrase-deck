---
id: 07-independent-review
status: done
depends_on: [06-guidance-docs]
agent: codex
fallback: claude
touches:
  - plans/adversarial-review-changes/records/review.md
  - SPEC.md
  - README.md
  - SECURITY.md
  - docs/feasibility.md
  - python/README.md
  - python/passphrase.py
  - scripts/check_feasibility.py
  - web/core.js
  - web/app.js
  - web/index.html
  - web/style.css
  - tests/test_generator.py
  - tests/test_selection.py
  - tests/test_truncation.py
  - tests/browser/core.spec.js
  - tests/browser/selection.spec.js
  - tests/browser/preset.spec.js
  - tests/browser/truncation.spec.js
  - tests/browser/truncation-page.spec.js
  - tests/browser/lifecycle.spec.js
  - plans/adversarial-review-changes/steps/07-independent-review.md
lane: none
gate: bash plans/adversarial-review-changes/acceptance/gate.sh 07
claimed_by: ""
claimed_at: ""
evidence: "2026-12-04: bash plans/adversarial-review-changes/acceptance/gate.sh 07 passed. All 12 review items pass. 60 Python tests and 107 browser tests pass. Corrected the scope of the eight-character truncation example and added a regression test."
---

# Review the result of the plan against 12 items and record each result

You are a reviewer. You did not write this code. Steps 01 to 06 changed the
scheme selection, added two schemes, a preset and a truncation analysis, and
updated the documents. The owner will use this page for all new passwords.
Find what is wrong. Do not confirm what you did not check.

Use `git diff main...HEAD` to see all changes of the plan. Read `SPEC.md`
first. It is the requirement.

## Rules for the review

- Check each item yourself. Read the code and run commands. The tests and the
  acceptance checks of the plan are not evidence for an item. They can have the
  same fault as the code.
- For items R01 and R06, write your own enumeration in a scratch file outside
  the repository, or in a `python3 -c` command. Do not copy code from
  `python/passphrase.py`, `web/core.js`, the tests or the folder
  `plans/adversarial-review-changes/acceptance/`.
- Use tiny synthetic word lists and controlled ranks. Never print or record a
  real generated passphrase.
- Result `pass` means: you checked the item and found no fault. Result `fail`
  means: you found a fault that is still there.

## Items

| Item | What must be true |
| --- | --- |
| R01 | Both runtimes select the scheme with the most outputs. On an equal count the earlier scheme wins. Below the floor the policy is unsupported. Your own enumeration on tiny lists agrees with `_select_scheme` and `selectScheme`. |
| R02 | There is one selection rule in each runtime. `generate`, `preflight`, the advice for an unsupported policy, the command line and the truncation analysis all use it. No second copy of the rule exists. |
| R03 | The entropy floor is never lowered. For an unsupported or malformed policy, both runtimes fail, the page deals nothing, and the command line prints no passphrase. |
| R04 | The rank mapping and the random draw did not change. Compare `_unrank`, `_randbelow`, `unrank`, `randBelow`, `browserDraw` and the body of `generate` with `main`. `tests/fixtures/parity.json` and `tests/fixtures/exhaustive.json` did not change. |
| R05 | For the policy 12 to 128 with a floor of 128, the outputs at the first rank, the last rank and a middle rank have ten words, nine symbols and two digits in both runtimes. Both formats are inside the length range. The compact value is the readable value without spaces. |
| R06 | The truncation analysis is correct. Your own enumeration on at least 20 tiny lists, for each limit and both formats, agrees with `_shared_prefix_count` and `sharedPrefixCount`. Include words with hyphens and symbol sets with a hyphen. The method in `SPEC.md` describes what the code does. |
| R07 | The truncation code refuses a word list with an ambiguous prefix parse when the symbol set has a hyphen. It does not refuse without a hyphen symbol. The real list passes the condition. |
| R08 | The truncation analysis and the preset read no random source and hold no secret. The page has no new storage, timer, network call, inline script, inline style or `innerHTML`. The CSP of the page and of the release did not change. |
| R09 | The secret lifecycle of `SPEC.md` still holds in the page. The High-security preset clears the secret and deals nothing. The truncation table comes from the settings only. Error text holds no secret. |
| R10 | Python and JavaScript agree: the same state, scheme and bits for each row of `tests/fixtures/preflight.json`, and the same truncation values for each row of `tests/fixtures/truncation.json`. Run both and compare. |
| R11 | The documents agree with the code. Reproduce each number in `SPEC.md`, `README.md`, `SECURITY.md` and `docs/feasibility.md` with a command. No document states the old rule. The owner decisions of 2026-12-04 are recorded as the plan gives them. |
| R12 | No existing test was removed or made weaker. List the test names on `main` and on `HEAD` for `tests/test_*.py` and `tests/browser/*.spec.js`. Each name on `main` is on `HEAD`. Read the diff of each changed test. The release self-test passes. |

## Change

- Write `plans/adversarial-review-changes/records/review.md` in this format:

  ```text
  # Review record

  reviewed-commit: <output of git rev-parse HEAD when you start>
  reviewer: <agent name and model>

  | Item | Result | Evidence |
  | --- | --- | --- |
  | R01 | pass | <what you ran or read, and the result> |
  | R02 | pass | <...> |
  ```

  One row for each item, R01 to R12. The evidence names the command or the
  file and function, and the result. Write it in one line, with no `|`
  character inside the text.
- If an item fails and the correction is small and inside `touches`: correct
  it. Add a test that fails without the correction. Run the gate. Then record
  the item as `pass` and say in the evidence what you found and corrected.
- If an item fails and you cannot correct it in this step: record it as
  `fail`, set `status: blocked` in this step file, and write the fault and the
  evidence under "Resume notes". The gate does not pass with a `fail` row.
  That is correct. Do not write `pass` to get through the gate.

## Do not change

- The folder `plans/adversarial-review-changes/acceptance/`.
- The frozen fixtures and `tests/fixtures/truncation.json`.
- Code that has no fault. This step is a review, not a rewrite.

## Already done by earlier steps

- 01 to 05: the code changes. 06: the documents.

## Done when

- The record has 12 rows with the result `pass` and with evidence.
- The gate passes.

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.

## Resume notes

(none)
