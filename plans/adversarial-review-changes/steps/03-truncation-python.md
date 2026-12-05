---
id: 03-truncation-python
status: done
depends_on: [02-high-security-preset]
touches:
  - SPEC.md
  - python/passphrase.py
  - tests/test_truncation.py
  - tests/fixtures/truncation.json
  - plans/adversarial-review-changes/steps/03-truncation-python.md
lane: none
gate: bash plans/adversarial-review-changes/acceptance/gate.sh 03
claimed_by: ""
claimed_at: ""
evidence: "2026-12-04: bash plans/adversarial-review-changes/acceptance/gate.sh 03 passed (59 Python tests, 87 browser tests, check.py and check.mjs steps 01 to 03 ok). All known answers match without change."
---

# Specify the truncation analysis and add it to the Python reference

Some destinations keep only the first characters of a password. They do not
tell the user. The entropy figure of the page covers the full passphrase. This
step calculates the entropy that stays after such a cut. The calculation is
exact. It needs no randomness and holds no secret.

## Definitions

- An output has `count` words, `count - 1` gaps and `digits` digits. In the
  compact format a gap is one symbol. In the readable format a gap is one
  symbol and one space. The user saves one format for an account.
- A cut to `limit` keeps the first `limit` characters of the saved format. An
  output that is not longer than `limit` does not change.
- `N` is the number of valid outputs of the selected scheme. Each output has
  the probability `1 / N`.
- Put the outputs into groups. Two outputs are in the same group when they are
  equal after the cut. `M` is the size of the largest group.
- One guess of the attacker is correct with a probability of at most `M / N`.
  The min-entropy that stays is `log2(N / M)`. Report whole bits: the largest
  integer `b` with `M * 2**b <= N`. In Python this is
  `(N // M).bit_length() - 1`.

## The method for `M`

Do not enumerate the outputs. Use these facts. Let `step` be 2 for the
readable format and 1 for the compact format. Let `n` be the number of
symbols. Let `suffix(r, t)` be the function that `_completions` returns for
the scheme and the policy: the number of ways to choose `r` more words when
the words so far have the total length `t`.

The cut is at one of three kinds of places. Calculate a candidate for each
possible place. `M` is the largest candidate. If no output is valid, `M` is 0.

1. **In a word, at its start or at its end.** `k` whole words are before the
   cut (`0 <= k < count`). Their total length is `t`. Each has its whole gap
   after it. Then `j = limit - t - k * step` characters of the next word are
   before the cut, with `0 <= j <=` the length of the longest word. `t` must be
   a sum of `k` word lengths.
   The outputs of one group have the same `k` words, the same `k` symbols and
   the same `j` characters. The next word can be each list word that starts
   with these `j` characters. A word of exactly `j` characters is one of them.
   For a set `G` of all list words that have the same first `j` characters:

   `candidate = (sum of suffix(count - k - 1, t + len(w)) for w in G) * n ** (count - 1 - k) * 10 ** digits`

   Use the largest candidate of all sets `G`. With `j = 0` there is one set:
   all words. Only the word lengths in `G` have an effect. Two sets with the
   same number of words for each length give the same candidate.
2. **Readable format only: after the symbol of a gap and before its space.**
   `k` whole words are before the cut (`1 <= k < count`), with the total
   length `t`, with `k - 1` whole gaps and the symbol of gap `k`. Thus
   `limit == t + (k - 1) * 2 + 1`.

   `candidate = suffix(count - k, t) * n ** (count - 1 - k) * 10 ** digits`

3. **In the digits, or after the end.** All words are before the cut. Their
   total length `t` is valid (`suffix(0, t) == 1`). All gaps are before the
   cut. `seen = limit - t - (count - 1) * step` digits are before the cut,
   with `seen >= 1`.

   `candidate = 10 ** max(0, digits - seen)`

Capitalization does not change `M`. It changes the first letter of each word
in a one-to-one way. The functions have no capitalization argument.

At the same limit, `M` for the compact format is not larger than `M` for the
readable format. The first `limit` compact characters fix the first `limit`
readable characters. Thus the compact format keeps at least as many bits. A
larger limit never keeps fewer bits.

## The condition for the method

The method assumes that a cut value splits into words and symbols in one way
only. A symbol that is not a hyphen cannot be in a word, so it always splits
the value. With a hyphen in the symbol set, a cut value can split in two ways
only if a list word has a hyphen and the part before that hyphen is a list
word. Example: `a` and `a-b`. Then the cut value `a-b` is the word `a-b`, and
also the word `a`, the symbol `-` and the start of a word.

The EFF list does not have such a word. Its hyphenated words are `drop-down`,
`felt-tip`, `t-shirt` and `yo-yo`. `drop`, `felt`, `t` and `yo` are not list
words.

The code must check this condition when the symbol set has a hyphen. If the
list fails it, raise `ValueError('truncation analysis needs an unambiguous prefix parse')`.
Without a hyphen in the symbol set, the method is exact for every list, and
the code must not refuse.

## Change

- `python/passphrase.py`:
  - `TRUNCATION_LIMITS = (8, 10, 12, 16, 20, 32, 64, 72)`.
  - `_shared_prefix_count(words, count, digits, minimum, maximum, symbols, limit, fmt)`
    returns `M` as an integer, for an explicit scheme. Tests use it with tiny
    word lists.
  - `truncation_bits(words, minimum, maximum, entropy, symbols, limit, fmt)`
    returns the whole bits that stay. It calls `select_policy`, so a malformed
    or unsupported policy raises `PolicyError` as today. Then it calls
    `_shared_prefix_count` for the selected scheme.
  - Arguments: check `symbols` with `validate_symbols`. `limit` must have the
    type `int` (not `bool`) and be from 1 to 128. `fmt` must be `'readable'`
    or `'compact'`. A bad `limit` or `fmt` raises `ValueError`. It must not be
    a `PolicyError`.
  - These functions read no random source.
  - Command line: add `--truncation`. With it, the program prints the table
    for the policy options and returns 0. It makes no passphrase. It ignores
    `--count` and `--capitalize`. The exact output for the default policy is:

    ```text
    scheme: 4 words, 6 digits, 73 bits
    limit readable compact
    8 15 16
    10 19 21
    12 24 26
    16 31 37
    20 41 47
    32 73 73
    64 73 73
    72 73 73
    ```

    There is one line for each value of `TRUNCATION_LIMITS`. With a malformed
    or unsupported policy, the program prints the error on stderr as today,
    prints nothing on stdout and returns 1.
- `SPEC.md`: add the section `## Silent truncation`, after "Policy preflight".
  Give the definitions, the method, the condition and the limits. State what
  the figure is: a lower bound on the entropy for a cut to the first `limit`
  characters. State what it does not cover: a destination that changes the
  password in another way (for example, it ignores case or removes symbols).
  Say why the limits are 8, 10, 12, 16, 20, 32, 64 and 72: old password
  systems keep 8 characters, 10 to 20 are common old limits of sites, 32 and
  64 are common limits today, and bcrypt reads only 72 bytes.
- `tests/fixtures/truncation.json`: a public fixture for the browser port in
  the next step. Use this format:

  ```json
  {
    "limits": [8, 10, 12, 16, 20, 32, 64, 72],
    "real": [
      {"minimum": 12, "maximum": 32, "entropy": 64, "symbols": ".,#$_!?",
       "rows": [[8, 15, 16], [10, 19, 21]]}
    ],
    "tiny": [
      {"words": ["a", "ba"], "count": 2, "digits": 1, "minimum": 4, "maximum": 9, "symbols": ".-",
       "rows": [[1, "readable", 0], [1, "compact", 0]]}
    ]
  }
  ```

  The numbers in this example are placeholders, except the first two `real`
  rows. A `real` row is `[limit, readable bits, compact bits]`. A `tiny` row is
  `[limit, format, M]`.
  - `real`: one entry for each policy of `truncation_real` in
    `plans/adversarial-review-changes/acceptance/known-answers.json`, with a
    row for each limit. Calculate the values with your code. The gate compares
    them with the known answers.
  - `tiny`: at least 6 cases. Build them in the test file with a brute-force
    enumeration and a fixed seed, as `tests/test_exhaustive.py` builds its
    fixture. Use an environment variable `UPDATE_TRUNCATION=1` to write the
    file. Each case has rows for both formats and for every limit from 1 to
    `maximum + 2`. Each case has at least one valid output. At least one
    case has a hyphen in the symbols. At least one case has a word with a
    hyphen. At least one row has `1 < M < N`. A case has at most 20000
    outputs before the length rules. Each word list must meet the condition
    above when the symbols have a hyphen.
- `tests/test_truncation.py` (new):
  - A brute-force reference that builds every output, cuts it and counts the
    groups. It shares no code with `python/passphrase.py`.
  - Many random tiny lists with a fixed seed (at least 200), each limit and
    both formats: `_shared_prefix_count` equals the reference. Include words
    with hyphens and symbol sets with a hyphen.
  - The reference gives the same `M` with capitalized words.
  - The condition: a list with `a` and `a-b` and a hyphen symbol is refused
    with `ValueError`. The same list without a hyphen symbol gives the exact
    count. The real list meets the condition.
  - Real list: the known answers below. A limit of 128 keeps all bits. The
    compact format keeps at least as many bits as the readable format. A
    larger limit never keeps fewer bits.
  - A bad `limit` or `fmt` raises `ValueError`, not `PolicyError`.
  - No call of the random source: patch `secrets.token_bytes` and
    `_randbelow` so that a call fails the test.
  - The command line: the exact output above, the options, and the error path.
  - The fixture equals what Python calculates.

## Known answers (real list)

Each cell is `readable / compact`, in whole bits.

| Policy | Scheme, bits | 8 | 10 | 12 | 16 | 20 | 32 | 64 | 72 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 12 to 32, floor 64, default symbols | 4 words, 73 | 15 / 16 | 19 / 21 | 24 / 26 | 31 / 37 | 41 / 47 | 73 / 73 | 73 / 73 | 73 / 73 |
| 12 to 32, floor 64, symbols `_` | 4 words, 64 | 12 / 14 | 16 / 18 | 21 / 23 | 26 / 31 | 33 / 38 | 64 / 64 | 64 / 64 | 64 / 64 |
| 12 to 48, floor 80, default symbols | 8 words, 105 | 17 / 20 | 21 / 25 | 25 / 30 | 34 / 40 | 43 / 50 | 69 / 82 | 105 / 105 | 105 / 105 |
| 12 to 128, floor 128, default symbols | 10 words, 161 | 11 / 11 | 15 / 15 | 18 / 19 | 23 / 26 | 28 / 31 | 47 / 51 | 91 / 100 | 104 / 114 |
| 12 to 128, floor 128, symbols `_` | 10 words, 135 | 11 / 11 | 12 / 12 | 15 / 17 | 20 / 23 | 25 / 25 | 38 / 43 | 77 / 84 | 88 / 94 |

The file `known-answers.json` has more policies (`truncation_real`) and 36
tiny cases with every limit (`truncation_tiny`). The tiny values come from an
enumeration of every output.

## Do not change

- `select_policy`, `_select_scheme`, `_completions`, `_unrank`, `_randbelow`
  and `generate`. Call them. Do not copy their rules.
- The frozen fixtures `tests/fixtures/parity.json` and `tests/fixtures/exhaustive.json`.
- `web/` and the browser tests. Step 04 ports the analysis.
- An existing test.
- The folder `plans/adversarial-review-changes/acceptance/`.

## Already done by earlier steps

- 01-scheme-selection: `select_policy` returns the scheme with the most outputs. Four schemes.
- 02-high-security-preset: the page preset. This step does not use it.

## Done when

- The gate passes.

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.
If a known answer looks wrong, set `status: blocked` and give the numbers. Do not change the check.

## Resume notes

(none)
