---
id: 05-truncation-page
status: done
depends_on: [04-truncation-browser-core]
touches:
  - SPEC.md
  - web/index.html
  - web/app.js
  - web/style.css
  - tests/browser/truncation-page.spec.js
  - plans/adversarial-review-changes/steps/05-truncation-page.md
lane: none
gate: bash plans/adversarial-review-changes/acceptance/gate.sh 05
claimed_by: ""
claimed_at: ""
evidence: "2026-12-04: bash plans/adversarial-review-changes/acceptance/gate.sh 05 passed (107 browser tests passed, including 10 new tests in truncation-page.spec.js; check.mjs: 05 truncation table (page) ok)."
---

# Show the truncation table in the page

Step 04 added `truncationBits` and `TRUNCATION_LIMITS` to `web/core.js`. This
step shows the values for the current settings in the page. The user then sees
the cost of a silent cut before a deal. The table holds no secret. It comes
from the settings only.

## Change

- `web/index.html`: add this block after the results section (after its
  closing `</section>` tag) and before the settings form:

  ```html
  <details id="truncation" hidden>
    <summary>If a site silently cuts the password</summary>
    <p class="hint">Some sites keep only the first characters of a password
      and do not tell you. The table gives the entropy that stays for the
      current settings. Each figure is a lower bound. Set the maximum length
      to the real limit of the site.</p>
    <table id="truncation-table">
      <thead><tr><th scope="col">Characters kept</th><th scope="col">Readable: bits left</th><th scope="col">Compact: bits left</th></tr></thead>
      <tbody></tbody>
    </table>
  </details>
  ```

  Do not put the block between the Deal button and the result cards. An
  existing test and the gate check that Tab goes from Deal to "Reveal
  readable".
- `web/app.js`: `refreshPolicy()` fills the table.
  - When the policy state is `valid`: remove the old rows. For each value of
    `TRUNCATION_LIMITS` that is less than the maximum-length setting, add one
    row, in the order of the list:

    ```html
    <tr data-limit="16"><td>16</td><td data-format="readable">31</td><td data-format="compact">37</td></tr>
    ```

    The two values come from `truncationBits(words, settings, limit, format)`.
    Then show the block (`hidden = false`) if it has a row.
  - When the state is not `valid`, or the word list is not loaded: remove the
    rows and hide the block (`hidden = true`).
  - Build the rows with DOM methods and `textContent`. Do not use `innerHTML`.
  - The table code reads no random source, keeps nothing in storage, starts no
    timer and makes no request.
- `web/style.css`: only if the table needs it (for example cell padding). The
  CSP permits no inline style.
- `SPEC.md`: in the section "Silent truncation", add a paragraph on the page.
  The page shows the table for a valid policy, for each limit below the
  maximum length. It hides the table for a policy that is not valid. The table
  comes from the settings only. It holds no secret and uses no randomness.
- Browser tests, in the new file `tests/browser/truncation-page.spec.js`:
  - Default settings: rows for the limits 8, 10, 12, 16 and 20, with the
    values below. No row for 32, because 32 is not less than the maximum.
  - After the High-security preset: rows for all eight limits, with the values
    below.
  - An unsupported policy and a malformed policy: no rows, block hidden.
  - A change of the capitalization does not change the values.
  - The setting changes make no call of `crypto.getRandomValues`.
  - The `summary` opens the block from the keyboard. The table has three
    header cells with `scope="col"`.
  - The existing lifecycle tests still pass without a change.

## Known answers

Each cell is `readable / compact`.

| Settings | 8 | 10 | 12 | 16 | 20 | 32 | 64 | 72 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Default (12 to 32, floor 64) | 15 / 16 | 19 / 21 | 24 / 26 | 31 / 37 | 41 / 47 | no row | no row | no row |
| High-security preset (12 to 128, floor 128) | 11 / 11 | 15 / 15 | 18 / 19 | 23 / 26 | 28 / 31 | 47 / 51 | 91 / 100 | 104 / 114 |
| High-security preset with the symbols `_` | 11 / 11 | 12 / 12 | 15 / 17 | 20 / 23 | 25 / 25 | 38 / 43 | 77 / 84 | 88 / 94 |
| 12 to 48, floor 80 | 17 / 20 | 21 / 25 | 25 / 30 | 34 / 40 | 43 / 50 | 69 / 82 | no row | no row |

## Facts

- The single-file release takes the page from `web/`. The release self-test
  and the tests of the packaged page (`single.spec.js`, `offline.spec.js`)
  must still pass. They run in the gate.
- The page shows the status of the policy in `#policy-status`. Do not change
  its text.

## Do not change

- `web/core.js`, the Python code and the fixtures.
- The secret lifecycle. The table must not read or show a secret.
- An existing test. The plan author ran the old tests against a correct
  implementation: no old test fails when the block is after the results.
- The folder `plans/adversarial-review-changes/acceptance/`.

## Already done by earlier steps

- 02-high-security-preset: the button `#preset-high`.
- 04-truncation-browser-core: `truncationBits` and `TRUNCATION_LIMITS`.

## Done when

- The gate passes.

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.

## Resume notes

(none)
