# Review record

reviewed-commit: e4382ea8863d0c5f3c69412263a29e2e17c8bffc
reviewer: Codex (GPT-6)

Review date: 2026-12-04. The review covers steps 01 to 06 and the small
documentation correction below. The commands ran from the repository root.
All draws used for the independent checks had controlled input. No command
printed a passphrase. The standing tests and the plan gate are separate from
the evidence for the items.

| Item | Result | Evidence |
| --- | --- | --- |
| R01 | pass | `python3 /tmp/passphrase-review-07.py` and `node /tmp/passphrase-review-07.mjs`: 218 independent tuple-count cases agree with `_select_scheme` and `selectScheme`. Cases cover the four real schemes, smaller schemes, two tie orders, the exact threshold, a higher threshold and zero outputs. |
| R02 | pass | Read `python/passphrase.py` and `web/core.js`; searched their selection calls with `rg -n`. `_select_scheme` and `selectScheme` each hold one selection rule. Generation, preflight, CLI and truncation call `select_policy` or `selectPolicy`. JavaScript advice calls `trySelect`, which calls the same selector. Python advice is fixed text and selects nothing. |
| R03 | pass | The Python and JavaScript scratch checks reject every invalid policy in the preflight table with the random source set to throw. Both CLI modes return nonzero and empty stdout for these policies. The independent Chromium check forces Deal events for unsupported and malformed settings: no draw, no secret, no table rows. The configured floor stays at 128. |
| R04 | pass | The Python scratch check compares ASTs for `_unrank`, `_randbelow` and `generate` with `main`; all match. The JavaScript scratch check compares whole function text for `unrank`, `randBelow`, `browserDraw` and `generate`; all match. Both frozen fixture files equal the bytes on `main`. |
| R05 | pass | Both scratch checks decode ranks 0, N divided by 2 and N minus 1 for minimum 12, maximum 128 and floor 128, with both case settings. Each output has ten words, nine gap symbols and two digits. Both lengths are in range. Compact equals readable without spaces. SHA-256 values of the controlled pairs agree across runtimes. |
| R06 | pass | Independent exhaustive construction on 25 distinct tiny lists gives 2,800 exact largest-group counts per runtime. Both formats and every required limit agree with `_shared_prefix_count` and `sharedPrefixCount`; extra limits cover word, gap, space, digit and end boundaries. Lists include hyphenated words and hyphen symbols. Read the three candidate cases in `SPEC.md` against both implementations; the suffix weights, reachable lengths and symbol and digit factors agree. |
| R07 | pass | Both scratch checks reject `a`, `a-b`, `bb` with `!-` in both formats. The independent enumeration accepts this list with `!` and agrees at every tested cut. A separate check of all 7,776 real words finds four hyphenated words and no list word before a hyphen. Both runtimes accept the real list with `-`. |
| R08 | pass | Scratch checks replace random sources with errors during truncation and preflight. The independent page check counts draws, storage calls and requests: preset and setting changes add no draw; storage calls stay zero; later requests stay zero. Read the source diff: no added timer, network call, inline script, inline style or HTML string sink. Source CSP, release CSP builder and verifier, and the release guide CSP section match `main`. |
| R09 | pass | `node /tmp/passphrase-review-07-page.mjs` checks all setting controls, both presets, symbol reset, hidden tab, pagehide and persisted pageshow. Each clears the visible values and disables Reveal and Copy. The High-security preset deals nothing. The table stays equal across deals. Failed copy keeps the secret and omits exception text; failed deal clears the secret and shows a fixed error. Read `clearSecrets`, `render`, `deal`, `copy` and the lifecycle handlers against `SPEC.md`. |
| R10 | pass | Both runtimes run independently on all 37 preflight rows, nine real truncation policies and eight tiny truncation cases. The JavaScript scratch check compares the actual results with the Python scratch output: all states, error codes, schemes, bits and prefix-group counts agree. Messages are excluded because the runtimes use different advice text. |
| R11 | pass | `python3 /tmp/passphrase-review-07-docs.py` reproduces the length histogram, output counts, decimal bits, selected schemes, smallest maxima, old-rule examples, guess times and both CLI tables. Read all four documents and the owner decisions against the plan. Corrected the unqualified 11-to-16-bit claim in three documents; the scope is now the default and preset examples. `DocumentationTests.test_eight_character_example_names_its_policies` fails on both old guidance documents and passes on the correction. |
| R12 | pass | `python3 /tmp/passphrase-review-07-inventory.py` lists test names in scratch JSON, including the file and server cases: all 112 names on `main` remain among the 167 current names. Read every changed test diff. Existing changes extend coverage or update the intended scheme result; the old six-word output count still has an assertion. `python3 scripts/verify_release.py --self-test`: all checks passed. |

## Independent calculations

The scratch files are review work files outside Git. They import the subject
functions only to compare a result. They use no test helper or acceptance
helper as an oracle. These are the inputs and methods needed to repeat them.

- Selection uses the lists `a, bb`; `ax, ay, long`; and `aa-b, aa-c`.
  For each list it uses the four real schemes and the schemes `(1, 1)`,
  `(2, 1)`, `(3, 0)`. Bounds are `(1, 128)`, `(8, 17)`, `(20, 28)` and
  `(1, 1)`. Symbol counts are 1, 2 and 7. It enumerates all ordered word
  tuples. It formats the tuple with one fixed symbol and the right digit
  length, then checks both string lengths. The valid tuple count is scaled
  by all symbol choices and digit choices. It checks thresholds 1, the
  largest positive count and that count plus 1. A separate tie uses `a, b`,
  five symbols and schemes `(1, 1)` and `(2, 0)`. Each has 20 outputs. The
  first scheme wins in either order.
- Truncation uses all 20 three-word combinations of
  `a, aa, ab, b, ba, bb`, in that order. It adds `ax-b, ax-c, b`;
  `ab-c, ab-d, z`; `-a, bb, bc`; `a-, bb, bc`; and `a, a-b, bb`.
  For the zero-based list index `i`, word count is `2 + i % 2`. Digit count
  is 2 when `i % 3 == 0`, and 1 otherwise. Symbols cycle through `!-`, `-`
  and `!`; the final ambiguous list uses only `!`.
- Each truncation list has two length ranges: `(1, 40)` and
  `(c + d + c - 1 + i % 3, c * 2 + d + 2 * (c - 1))`, where `c` is the
  word count and `d` is the digit count. It constructs every tuple, gap
  choice and digit string. It keeps an output only if both formatted lengths
  are in range. For each format it counts equal cut strings with a `Counter`.
  Its largest count is the oracle for `M`. An empty set gives zero.
  Limits are 1 through 25, plus 32, 64 and 72. Thus the count of comparisons
  is 25 lists times 2 ranges times 2 formats times 28 limits, or 2,800.
- For real-list documentation counts, a separate polynomial calculation
  raises the word-length histogram to powers 1 through 10. Each coefficient
  counts tuples with that total word length. The length bounds choose the
  coefficients to sum. Symbol and digit factors then give the output count.
  This calculation does not call `_completions` or a runtime selector.
- The test inventory uses Python AST class and method names and JavaScript
  `test` names. It expands both templates for the file and server cases.
  The complete sorted lists are in
  `/tmp/passphrase-review-07-test-names.json`. None of the 112 old names is
  missing. The review also reads the assertions, since names alone do not
  prove test strength.

The `main` reference used for direct comparisons was
`283f12f2eab3f8fd1d794b866cddcc7e876d9de7`. The plan diff used
`git diff main...HEAD`, whose base was
`3869d713cec8380ed2b6a02367b95210dac7d58c`. The later license change on
`main` does not change the selection, sampling, truncation, tests or CSP.

## Correction

The previous guidance said that a cut to eight characters leaves 11 to 16
bits without stating the settings. The policy `(12, 48, 80)` with default
symbols is a counterexample: it keeps 17 readable bits and 20 compact bits.
The default and High-security preset examples do give the stated 11 to 16
range. `README.md` and `SECURITY.md` now name those policies and the default
symbols. `docs/feasibility.md` now states that the range applies to its table.
All three state that other settings can give different values.

The added regression checks the numerical examples and their scope in both
guidance documents. The review ran it against the original document text in
memory and saw two failures. It then ran against the corrected text and
passed. No generator code needed a correction.

## Limits of this review

The independent page check ran in Chromium with controlled zero bytes. It
did not test a live host or a real phone. No release was deployed. Those
checks remain part of the release procedure.

## Gate

`bash plans/adversarial-review-changes/acceptance/gate.sh 07` passed on
2026-12-04. It ran 60 Python tests and 107 browser tests. The wordlist,
feasibility, release self-test, context, whitespace and all seven acceptance
steps also passed.
