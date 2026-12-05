---
id: 01-scheme-selection
status: done
depends_on: []
touches:
  - SPEC.md
  - python/passphrase.py
  - web/core.js
  - scripts/check_feasibility.py
  - tests/test_generator.py
  - tests/test_selection.py
  - tests/browser/core.spec.js
  - tests/browser/selection.spec.js
  - tests/fixtures/preflight.json
  - plans/adversarial-review-changes/steps/01-scheme-selection.md
lane: none
gate: bash plans/adversarial-review-changes/acceptance/gate.sh 01
claimed_by: ""
claimed_at: ""
evidence: "2026-12-04: bash plans/adversarial-review-changes/acceptance/gate.sh 01 passed (42 Python tests, 80 browser tests, check.py and check.mjs step 01 ok)."
---

# Add the eight-word and ten-word schemes, and select the scheme with the most outputs

Today the generator has two schemes in a fixed order: four words with six
digits, then six words with two digits. It selects the first scheme that meets
the entropy floor. A review found two faults:

- A larger maximum length can give a weaker result. With the default symbols
  and a floor of 80 bits, a maximum of 37 gives 81 bits. A maximum of 48 gives
  80 bits.
- The settings accept a floor of 128 bits, but no scheme can meet it.

## The new rule

1. The schemes, in fixed order, are:

   | Order | Words | Digits |
   | --- | --- | --- |
   | 1 | 4 | 6 |
   | 2 | 6 | 2 |
   | 3 | 8 | 2 |
   | 4 | 10 | 2 |

2. For each scheme, count the outputs as today: the valid ordered word
   tuples, times 10 to the digit count, times the symbol count raised to
   `count - 1`.
3. Select the scheme with the largest count. If two schemes have the same
   count, select the earlier scheme in the fixed order.
4. If the largest count is below 2 raised to the floor, the policy is
   unsupported. The error is `POLICY_UNSUPPORTED`, as today.

Nothing else changes. Validation, error codes, messages, the rank mapping, the
random draw and the formats stay as they are.

## Change

- `python/passphrase.py`:
  - `SCHEMES = ((4, 6), (6, 2), (8, 2), (10, 2))`.
  - Add `_select_scheme(words, schemes, minimum, maximum, threshold, symbol_count)`.
    It applies steps 2 and 3 to `schemes`. It returns
    `(count, digits, outputs, suffix)` for the selected scheme. It returns
    `None` when the largest count is below `threshold`. `suffix` is the
    function from `_completions` for that scheme.
  - `select_policy` validates as today. Then it calls `_select_scheme` with
    `SCHEMES` and `1 << entropy`. On `None` it raises the same
    `POLICY_UNSUPPORTED` error as today.
- `web/core.js`:
  - `SCHEMES = [[4, 6], [6, 2], [8, 2], [10, 2]]`.
  - Export `selectScheme(words, schemes, minimum, maximum, threshold, symbolCount)`.
    `threshold` is a BigInt. It returns `{ count, digits, outputs, suffix }`
    or `null`, with the same rule.
  - `trySelect` calls `selectScheme` with `SCHEMES` and `1n << BigInt(entropy)`.
    `selectPolicy`, `suggest`, `preflight` and `generate` then use the new
    rule. Make no second copy of the rule.
- `scripts/check_feasibility.py`: keep its own count. Do not import
  `python/passphrase.py`. Use the four schemes. `choose` returns the scheme
  with the largest count, or `None` below the floor. Print the policies
  (12, 32, 64), (12, 48, 80), (12, 128, 128) and (12, 12, 80), in this order,
  in the line format of today. Update the assertions at the end: `12, 48, 80`
  now selects `(8, 2)`. Add an assertion that `12, 128, 128` selects
  `(10, 2)`. This script counts with one symbol.
- `SPEC.md`:
  - Rewrite the paragraph in "Policy and formats" that names the schemes and
    the selection. Put the scheme table above into it, with the same three
    columns. State rules 2, 3 and 4.
  - Add a dated note: "Design decision (2026-12-04, owner): ..." with the two
    faults above as the reason.
  - Correct each other sentence that states the old rule. Examples: "Reject a
    policy if neither supported scheme meets it", and the "Status" section.
    In "Policy preflight", the scheme order does not change, but the selected
    scheme can.
  - State this result: a larger maximum never gives fewer outputs. A result
    uses the length that the maximum permits.
- `tests/fixtures/preflight.json` (shared by both runtimes):
  - Keep one row for each of the 18 settings that are there now.
  - Two rows change their expectation. `12, 48, 80` with the default symbols
    becomes valid with 8 words, 2 digits, 105 bits. `1, 128, 128` with the
    default symbols becomes valid with 10 words, 2 digits, 161 bits.
  - Add one row for each entry of `selection_real` in
    `plans/adversarial-review-changes/acceptance/known-answers.json` that the
    table does not have. Use the row format of the table. A valid row has
    `state`, `count`, `digits`, `bits`. An unsupported row has `state` and
    `code`. Do not copy the `outputs` key.
- Existing tests: one assertion changes. In
  `tests/test_generator.py::test_policy_and_bounds`, the policy
  `12, 48, 80, '_'` no longer selects six words. Keep the six-word count with a
  direct call: `_completions(words, 6, 2, 12, 48)(6, 0) * 100` equals
  `1767490168328080038268500`. Add the new result of `select_policy` for this
  policy (see the known answers below).
- New permanent tests, in the new files `tests/test_selection.py` and
  `tests/browser/selection.spec.js`:
  - Tiny word lists. Write a brute-force count in the test. It must share no
    code with the counting code. For several tiny lists and scheme lists, the
    selected scheme has the largest brute-force count. A list with two
    schemes of equal count selects the earlier one, in both orders. A
    threshold above the largest count gives `None` or `null`.
  - Real list. With minimum 12 and the default symbols, the output count never
    falls when the maximum rises from 12 to 128.
  - Real list. `12, 128, 128` is valid and selects ten words. The outputs at
    the first rank, the last rank and a middle rank have ten words, nine
    symbols and two digits. Both formats are inside the length range. Use
    `_unrank` and `unrank` with these controlled ranks. Do not print a value.
- In `tests/browser/core.spec.js`, add `12, 128, 128` to the policies of the
  test that compares real-list ranks between Python and JavaScript.

## Known answers (real list)

The symbol set is the default `.,#$_!?` unless the row says `_`.

| Minimum | Maximum | Floor | Symbols | Result |
| --- | --- | --- | --- | --- |
| 12 | 32 | 64 | default | 4 words, 6 digits, 73 bits. Outputs: 36742626714313000000 × 343. No change. |
| 12 | 32 | 64 | `_` | 4 words, 6 digits, 64 bits. Outputs: 36742626714313000000. No change. |
| 12 | 34 | 64 | default | 4 words, 6 digits, 75 bits |
| 12 | 35 | 64 | default | 6 words, 2 digits, 77 bits |
| 12 | 37 | 80 | default | 6 words, 2 digits, 81 bits |
| 12 | 43 | 64 | default | 8 words, 2 digits, 91 bits |
| 12 | 48 | 80 | default | 8 words, 2 digits, 105 bits |
| 12 | 48 | 80 | `_` | 8 words, 2 digits, 85 bits. Outputs: 49359581451032606173404900. |
| 12 | 55 | 64 | default | 10 words, 2 digits, 117 bits |
| 12 | 128 | 128 | default | 10 words, 2 digits, 161 bits |
| 12 | 128 | 128 | `_` | 10 words, 2 digits, 135 bits. Outputs: 80828127746476406064313960045653629337600. |
| 12 | 51 | 128 | default | unsupported |
| 102 | 128 | 64 | default | unsupported. The longest compact value has 101 characters. |
| 12 | 32 | 128 | `.` | unsupported |

The file `known-answers.json` has the full list, with the exact output counts.

## Do not change

- `tests/fixtures/parity.json` and `tests/fixtures/exhaustive.json`. The gate
  compares their SHA-256 sums.
- `_completions`, `_unrank`, `_randbelow`, `generate` in Python, and
  `completions`, `unrank`, `randBelow`, `browserDraw`, `generate` in
  JavaScript, except that selection now goes through the new function.
- The wordlist, the symbol rules, the error codes and the error messages.
- An existing test, except the one assertion and the one policy list named
  above. `touches` names each test file that this step can change. The plan
  author ran the old tests against a correct implementation: no other old
  test fails. If another old test fails, your code is wrong.
- `docs/feasibility.md`. Step 06 updates it.
- The folder `plans/adversarial-review-changes/acceptance/`.

## Done when

- The gate passes.
- Python and JavaScript give the same state, scheme and bits for each row of
  `tests/fixtures/preflight.json`.

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.
If a known answer looks wrong, set `status: blocked` and give the numbers. Do not change the check.

## Resume notes

(none)
