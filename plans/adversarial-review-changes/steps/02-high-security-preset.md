---
id: 02-high-security-preset
status: done
depends_on: [01-scheme-selection]
touches:
  - SPEC.md
  - README.md
  - web/index.html
  - web/app.js
  - web/style.css
  - tests/browser/lifecycle.spec.js
  - tests/browser/preset.spec.js
  - plans/adversarial-review-changes/steps/02-high-security-preset.md
lane: none
gate: bash plans/adversarial-review-changes/acceptance/gate.sh 02
claimed_by: ""
claimed_at: ""
evidence: "2026-12-04: bash plans/adversarial-review-changes/acceptance/gate.sh 02 passed (87 browser tests passed, release self-test passed, acceptance checks 01 and 02 passed)."
---

# Add the high-security preset to the page

The page has one preset today: the restrictive-site preset. It turns
capitalization on. A review asked for a second preset for sites that accept
long passwords: no length restriction and a floor of 128 bits. Step 01 made
that floor possible.

## Change

- `web/index.html`: add one button in the settings form, directly after the
  paragraph of the restrictive-site preset:

  ```html
  <p><button type="button" id="preset-high">High-security preset (128 bits, maximum length 128)</button></p>
  ```

- `web/app.js`: on a click of `#preset-high`:
  1. Set the value of `#maximum` to `128` and the value of `#entropy` to `128`.
  2. Change no other setting. The minimum, the capitalization and the symbols stay.
  3. Clear the passphrase with `endSecret`. The status message says that the
     preset is on, that the old passphrase is cleared, and that a new deal is
     necessary.
  4. Call `refreshPolicy()`.

  The preset does not deal. It does not read the random source. A script
  change of an input value sends no `input` event, so call the functions
  directly. The handler of `#symbols-reset` shows the pattern.
- `SPEC.md`: describe both presets in one short paragraph with the heading
  text or the sentence "High-security preset". The restrictive-site preset
  turns capitalization on and changes nothing else. The High-security preset
  sets the maximum length to 128 and the entropy floor to 128 and changes
  nothing else. Each preset clears the secret and deals nothing. Add a row for
  the presets to the event table in "Secret lifecycle" if it has none.
- `README.md`: in "Compatibility mode" or directly after it, add two or three
  sentences on the High-security preset. Give the command-line form:
  `python3 python/passphrase.py --max 128 --entropy 128`.
- Browser tests, in the new file `tests/browser/preset.spec.js`:
  - The preset sets the maximum to 128 and the floor to 128. The minimum, the
    capitalization and the symbols do not change.
  - The preset clears the secret and deals nothing. Also add `#preset-high`
    to the list of changes in the test "a change to each generation setting
    clears the secret" of `tests/browser/lifecycle.spec.js`.
  - The preset makes no call of `crypto.getRandomValues`.
  - After the preset, the policy status says "Policy valid", "10 words,
    2 digits" and "161 bits". With the symbol set `_` it says "135 bits".
  - A deal after the preset gives ten words, nine symbols and two digits. The
    readable value has at most 128 characters. Compare booleans only, so that
    a failure prints no secret.
  - The button has an accessible name and works from the keyboard.

## Facts

- With the default symbols, the preset selects ten words and two digits. The
  count gives 161 bits. A compact value has 41 to 101 characters. A readable
  value has 50 to 110 characters.
- With one symbol and the default minimum of 12, the preset gives 135 bits.
  Thus the preset is valid for every valid symbol set at the default minimum.
  A high minimum can make the policy unsupported. The policy status then says
  so, and Deal stays off. This is correct behavior.
- The single-file release takes the page from `web/`. The release self-test
  (`python3 scripts/verify_release.py --self-test`) must still pass. The page
  must keep its CSP: no inline script, no inline style, no inline handler.

## Do not change

- The restrictive-site preset and its id `preset`.
- The order of the controls from the Deal button to the result cards. An
  existing test checks the keyboard order.
- `web/core.js`, the Python code and the fixtures.
- An existing test, except the list of changes named above. The plan author
  ran the old tests against a correct implementation: no old test fails.
- The folder `plans/adversarial-review-changes/acceptance/`.

## Already done by earlier steps

- 01-scheme-selection: the policy `12, 128, 128` is valid and selects ten words.

## Done when

- The gate passes.

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.

## Resume notes

(none)
