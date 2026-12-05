---
id: 06-guidance-docs
status: done
depends_on: [05-truncation-page]
touches:
  - README.md
  - SECURITY.md
  - SPEC.md
  - docs/feasibility.md
  - python/README.md
  - plans/adversarial-review-changes/steps/06-guidance-docs.md
lane: none
gate: bash plans/adversarial-review-changes/acceptance/gate.sh 06
claimed_by: ""
claimed_at: ""
evidence: "2026-12-04: bash plans/adversarial-review-changes/acceptance/gate.sh 06 -> gate passed: step 06 (59 unit tests OK, 107 browser tests passed, checks 01-06 ok). Numbers reproduced with scripts/check_feasibility.py, passphrase.py --truncation, and passphrase.py --truncation --max 128 --entropy 128. SPEC.md needed no change."
---

# Record the decisions and the guidance from the review in the documents

Steps 01 to 05 changed the code and `SPEC.md`. This step makes the other
documents agree with the code. It also records two owner decisions and the
user guidance from the review of 2026-12-04. Change documents only. Change no
code and no test.

Reproduce each number before you write it. Use these commands:

```sh
python3 scripts/check_feasibility.py
python3 python/passphrase.py --truncation
python3 python/passphrase.py --truncation --max 128 --entropy 128
```

In the three tables that the gate reads, write plain numbers: no thousands
separator, no unit and no bold text in a cell.

## Change

### `docs/feasibility.md`

- Correct the text for the new rule: four schemes, and the scheme with the
  most outputs wins. Keep the word-length table. Keep the counts of the
  four-word and six-word schemes, but say which scheme a policy selects now.
- Add the table "Selected scheme by policy" for the default symbols:

  | Minimum | Maximum | Floor | Words | Digits | Bits |
  | --- | --- | --- | --- | --- | --- |
  | 12 | 32 | 64 | 4 | 6 | 73 |
  | 12 | 48 | 80 | 8 | 2 | 105 |
  | 12 | 64 | 64 | 10 | 2 | 138 |
  | 12 | 128 | 128 | 10 | 2 | 161 |

- Add the table "Smallest maximum length for a floor" (minimum 12):

  | Floor | Default symbols | One symbol |
  | --- | --- | --- |
  | 64 | 27 | 32 |
  | 80 | 37 | 46 |
  | 96 | 45 | 55 |
  | 112 | 52 | 64 |
  | 128 | 59 | 77 |

- Add the section "Silent truncation" with this table. "Default" is 12 to 32
  characters with a floor of 64. "Preset" is the High-security preset: 12 to
  128 characters with a floor of 128. Both use the default symbols.

  | Characters kept | Default: readable | Default: compact | Preset: readable | Preset: compact |
  | --- | --- | --- | --- | --- |
  | 8 | 15 | 16 | 11 | 11 |
  | 10 | 19 | 21 | 15 | 15 |
  | 12 | 24 | 26 | 18 | 19 |
  | 16 | 31 | 37 | 23 | 26 |
  | 20 | 41 | 47 | 28 | 31 |
  | 32 | 73 | 73 | 47 | 51 |
  | 64 | 73 | 73 | 91 | 100 |
  | 72 | 73 | 73 | 104 | 114 |

  Say what the table shows. A passphrase of words has few bits in each
  character. A cut to 8 characters leaves 11 to 16 bits. A longer passphrase
  does not help against a cut: the preset keeps fewer bits at 8 characters
  than the default. Refer to `SPEC.md` for the method.

### `SECURITY.md`

- Add `## Silent truncation`. Some sites keep only the first characters and
  do not say so. bcrypt reads only 72 bytes. The entropy figure covers the
  full passphrase. Tell the user what to do:
  1. Set the maximum length to the real limit of the site. Then the page makes
     no value that the site must cut.
  2. To test a site that states no limit: set the password, then try to sign
     in to your own account with the last character removed. If the site
     accepts it, the site cuts the password.
  3. Read the table in the page, or run `--truncation`, to see the cost.
  The figure does not cover other changes by a site, for example a site that
  ignores case or removes symbols.
- Add `## Hosted page: owner decision`. Write this decision: on 2026-12-04 the
  owner decided to use the hosted page as the normal workflow. The owner
  accepts the risk that someone replaces the hosted code. The owner keeps
  tight control of the host and of the deployment path. The review of
  2026-12-04 advised a verified offline copy as the primary workflow. The
  owner did not adopt that advice. The verified offline copy stays the
  recommended path for a user who does not control the host. Keep the
  existing "Delivered artifact" section.
- Add `## Clipboard`. The page does not clear the clipboard (decision of
  2026-11-24). A page cannot clear the clipboard history of the operating
  system or a clipboard that synchronizes between devices. Advice: turn off
  clipboard history and clipboard synchronization on the device where you
  generate. Paste the value into the password manager at once. Then clear the
  clipboard yourself.
- Add one short paragraph near the top: the strength does not depend on a
  secret design. An attacker who knows the code, the wordlist, the settings
  and old passphrases gains nothing, because each deal is independent and
  uniform. The review of 2026-12-04 tested this assumption.
- Keep "Choosing a result lowers strength". Add one sentence: take the first
  deal.

### `README.md`

- Add `## Choose an entropy floor` with this guidance from the review:

  | Account | Floor |
  | --- | --- |
  | Shopping and other low-value sites | 64 to 80 bits |
  | Social media | 80 bits or more |
  | Banking and financial accounts | 96 bits or more |
  | Primary email | 96 to 128 bits |
  | Code hosting and infrastructure administration | 96 to 128 bits |
  | Master password of a password manager | 128 bits |

  Then explain the controls in a few sentences:
  - The generator selects the scheme with the most outputs that the length
    range permits. A larger maximum gives a longer and stronger passphrase.
    The floor only refuses a policy that is too weak.
  - The policy status shows the words, the digits and the bits before a deal.
  - The High-security preset sets the maximum length to 128 and the floor to
    128. With the default symbols it gives ten words and 161 bits.
  - Refer to the table "Smallest maximum length for a floor" in
    `docs/feasibility.md`.
  - Use a passkey or a hardware security key where a site supports it.
  Give this scale for the floors. It assumes an attacker who knows everything
  but the secret and makes 10 to the power 12 guesses each second. This is a
  very pessimistic assumption for a site that stores passwords correctly. The
  average time to find the passphrase is: 64 bits, 107 days. The default
  policy (73 bits), 200 years. 80 bits, 19,000 years. 96 bits, 1.3 billion
  years.
- Add `## If a site cuts the password`: three or four sentences and a link to
  the "Silent truncation" section of `SECURITY.md`. Name the table in the page
  and the option `--truncation`.
- Correct each sentence that the new rule makes wrong. Read "Compatibility
  mode" and "Password-manager workflow" with care.

### `python/README.md`

- Describe `--truncation`: it prints the scheme and one line for each limit,
  and it makes no passphrase.

### `SPEC.md`

- Change it only if a sentence still states the old rule or disagrees with
  the code. Steps 01, 02, 03 and 05 wrote its new sections.

## Do not change

- Code, tests, fixtures, the page.
- The meaning of an existing decision. Add the new decisions. Do not rewrite
  the old ones.
- The folder `plans/adversarial-review-changes/acceptance/`.

## Already done by earlier steps

- 01-scheme-selection: four schemes, and the scheme with the most outputs wins.
- 02-high-security-preset: the preset button in the page.
- 03-truncation-python: `--truncation` and the section "Silent truncation" of `SPEC.md`.
- 05-truncation-page: the truncation table in the page.

## Done when

- The gate passes.
- No document states the old rule (two schemes, the first that meets the floor).
- Each number in the documents equals the output of the commands above.

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.

## Resume notes

(none)
