---
id: 04-truncation-browser-core
status: done
depends_on: [03-truncation-python]
touches:
  - web/core.js
  - tests/browser/truncation.spec.js
  - plans/adversarial-review-changes/steps/04-truncation-browser-core.md
lane: none
gate: bash plans/adversarial-review-changes/acceptance/gate.sh 04
claimed_by: ""
claimed_at: ""
evidence: "2026-12-04: bash plans/adversarial-review-changes/acceptance/gate.sh 04 passed. 97 browser tests passed (10 new in tests/browser/truncation.spec.js). check.mjs: ok 04 truncation analysis (browser core). The 144 real fixture values took about 0.2 s in Node."
---

# Port the truncation analysis to the browser core

Step 03 specified the truncation analysis in the section "Silent truncation"
of `SPEC.md` and added it to `python/passphrase.py`. This step adds the same
analysis to `web/core.js`. Both runtimes must give the same values. The page
does not change in this step.

## Read first

- `SPEC.md`, section "Silent truncation": the definitions, the method and the
  condition.
- `python/passphrase.py`: `_shared_prefix_count` and `truncation_bits`. They
  are the reference.
- `tests/fixtures/truncation.json`: the shared fixture from step 03.

## Change

- `web/core.js`:
  - `export const TRUNCATION_LIMITS = [8, 10, 12, 16, 20, 32, 64, 72];`
  - `export function sharedPrefixCount(words, count, digits, minimum, maximum, symbols, limit, format)`
    returns `M` as a BigInt, for an explicit scheme.
  - `export function truncationBits(words, { minimum, maximum, entropy, symbols = DEFAULT_SYMBOLS } = {}, limit, format)`
    returns the whole bits as a Number. It calls `selectPolicy`, so a
    malformed or unsupported policy throws `PolicyError` as today. Then it
    calls `sharedPrefixCount` for the selected scheme. The whole bits of
    `N / M` are `(N / M).toString(2).length - 1` with BigInt division.
  - Arguments: check `symbols` with `validateSymbols`. `limit` must pass
    `Number.isInteger` and be from 1 to 128. `format` must be `'readable'` or
    `'compact'`. A bad `limit` or `format` throws a plain `Error`. It must not
    be a `PolicyError`.
  - The condition: when the symbols have a hyphen and a list word has a hyphen
    whose left part is a list word, throw
    `new Error('truncation analysis needs an unambiguous prefix parse')`.
    Without a hyphen symbol, do not refuse.
  - Use exact BigInt arithmetic for counts, as the other functions do.
  - Speed: the page will ask for 16 values on each setting change. Group the
    words by their first `j` characters once for each word list, and keep the
    result (for example in a `WeakMap` with the word array as the key). Only
    the number of words of each length in a group has an effect, so keep only
    the distinct groups. The gate has a time limit.
  - These functions read no random source. They make no request.
- Browser tests, in the new file `tests/browser/truncation.spec.js`:
  - Every row of `tests/fixtures/truncation.json` (`real` and `tiny`) gives
    the same value in JavaScript.
  - A brute-force reference written in the test: it builds every output of a
    tiny case, cuts it and counts the groups. It shares no code with
    `web/core.js`. It agrees with `sharedPrefixCount` for the tiny cases.
  - The condition: a list with `a` and `a-b` and a hyphen symbol is refused.
    The same list without a hyphen symbol gives the count of the reference.
  - A bad `limit` or `format` throws an error that is not a `PolicyError`.
  - A limit of 128 keeps all bits. The compact format keeps at least as many
    bits as the readable format. A larger limit never keeps fewer bits.
  - No call of `crypto.getRandomValues`. The test "preflight does not call
    the random source" in `tests/browser/core.spec.js` shows the pattern.

## Facts

- The release build embeds `web/core.js` in the single file. The release
  self-test (`python3 scripts/verify_release.py --self-test`) checks the
  script text. It bans `fetch` of a non-local URL, `XMLHttpRequest`,
  `WebSocket`, `EventSource`, `sendBeacon` and dynamic import. Do not use them.
- The longest word of the real list has 9 characters. The words have 3 to 9
  characters.
- The plan author measured less than 0.1 second in Node for the 16 values of
  one policy, with the groups kept between calls.

## Do not change

- `tests/fixtures/truncation.json`. It is not in `touches`. If a JavaScript
  value differs from the fixture, the JavaScript is wrong.
- `selectPolicy`, `selectScheme`, `completions`, `unrank`, `randBelow` and
  `generate`. Call them. Do not copy their rules.
- `python/`, `web/app.js`, `web/index.html` and the documents.
- An existing test.
- The folder `plans/adversarial-review-changes/acceptance/`.

## Already done by earlier steps

- 01-scheme-selection: `selectPolicy` returns the scheme with the most outputs.
- 03-truncation-python: the specification, the Python reference and the fixture.

## Done when

- The gate passes.

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.

## Resume notes

(none) The step is done.
