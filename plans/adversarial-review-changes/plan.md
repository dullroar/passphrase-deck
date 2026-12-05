---
gist: "Read me when: you work on the changes from the adversarial review of 2026-12-04 (strongest scheme, eight-word and ten-word schemes, high-security preset, truncation analysis)."
---

# Adversarial review changes

This file is the high-level plan. The detail is in `steps/`.

## Approach

The review found no fault in the mathematics. It found that the generator can
give more strength than it gives today, and that the user cannot see what a
silent cut of the password costs. Each step makes one change in both
runtimes, with tests, and updates `SPEC.md` in the same step.

The steps run in order. They share `SPEC.md`, the core files and the tests.

### Decisions

1. **Four schemes.** The schemes, in fixed order, are 4 words with 6 digits,
   6 words with 2 digits, 8 words with 2 digits, and 10 words with 2 digits.
   The new schemes have two digits, as the six-word scheme has. Many sites
   need a digit, and two digits are easy to type. With no length limit, eight
   words give 128 bits only with six or more symbols. Ten words give 135 bits
   with one symbol. Thus ten words make a floor of 128 bits possible for every
   valid symbol set.
2. **The scheme with the most outputs wins.** On an equal count, the earlier
   scheme wins. The old rule took the first scheme that met the floor. With
   the old rule, a maximum of 37 gave 81 bits and a maximum of 48 gave 80
   bits (default symbols, floor of 80). With the new rule, a larger maximum
   never gives fewer outputs.
3. **The maximum length is the main control.** This is a result of decision 2.
   A result now uses the length that the maximum permits. The default policy
   (12 to 32 characters) does not change: four words, six digits, 73 bits.
   Above a maximum of 34, results are longer and stronger than before. For
   example, 12 to 48 characters gave four words and 80 bits. It now gives
   eight short words and 105 bits. The policy status shows the scheme and the
   bits before a deal. A user who wants a shorter result lowers the maximum.
4. **The high-security preset** sets the maximum length to 128 and the floor
   to 128. It changes no other setting and deals nothing. With the default
   symbols it gives ten words, two digits and 161 bits.
5. **Truncation is measured as min-entropy.** Some destinations keep only the
   first characters of a password and do not say so. For a limit, the outputs
   that share their first characters are one group for the attacker. `M` is
   the size of the largest group. `N` is the number of outputs. One guess is
   correct with a probability of at most `M / N`. The page reports the whole
   bits of `log2(N / M)`. This is a lower bound. It is exact, not an estimate.
   Step 03 gives the method.
6. **The limits** are 8, 10, 12, 16, 20, 32, 64 and 72 characters. Old
   password systems keep 8 characters. 10 to 20 are common old limits of
   sites. 32 and 64 are common limits today. bcrypt reads only 72 bytes.

### Review findings that this plan does not adopt

- **A verified offline copy as the primary workflow.** The owner uses the
  hosted page, accepts the risk and controls the host (decision of
  2026-12-04). The offline copy stays as the alternative.
- **A clipboard clear.** A page cannot clear the clipboard history of the
  operating system or a synchronized clipboard. The decision of 2026-11-24
  stays. Step 06 adds advice.
- **Digits at the start.** The review noted that a cut removes the digits
  first. A change of the format is not in the proposals. The truncation table
  shows the cost.
- **Account recovery, phishing and endpoint compromise.** These are outside
  the application. The documents already state them.

### Plan-owned acceptance checks

The folder `acceptance/` holds the gate and its data:

| File | Purpose |
| --- | --- |
| `acceptance/gate.sh` | The gate of every step. It runs the standing checks of the repository, then `check.py` and `check.mjs`. |
| `acceptance/check.py` | Checks of the Python reference, the fixtures and the documents. |
| `acceptance/check.mjs` | Checks of the browser core and of the page in Chromium. |
| `acceptance/known-answers.json` | The known answers. Tiny-list values come from an enumeration of every output. |

A gate checks its own step and every earlier step. No step has these files in
its `touches`, so the driver rejects a step that changes them. The plan author
ran the checks before the plan started: they fail on the old code, they pass
on a correct implementation, and they found each of ten deliberate faults.

The steps still add permanent tests in `tests/`. The acceptance checks stay in
the plan folder and move to the archive with it. No permanent test reads them.

## Steps

| Step | Goal | Depends on |
| --- | --- | --- |
| [01-scheme-selection](steps/01-scheme-selection.md) | Four schemes. The scheme with the most outputs wins. | none |
| [02-high-security-preset](steps/02-high-security-preset.md) | Add the high-security preset to the page. | 01 |
| [03-truncation-python](steps/03-truncation-python.md) | Specify the truncation analysis. Add it to the Python reference and the command line. | 02 |
| [04-truncation-browser-core](steps/04-truncation-browser-core.md) | Port the truncation analysis to the browser core. | 03 |
| [05-truncation-page](steps/05-truncation-page.md) | Show the truncation table in the page. | 04 |
| [06-guidance-docs](steps/06-guidance-docs.md) | Record the decisions and the guidance in the documents. | 05 |
| [07-independent-review](steps/07-independent-review.md) | A different agent reviews the result against 12 items and records each result. | 06 |

## Parallelism

None. The steps share `SPEC.md`, the core files and the tests.

## Risks

- **A step changes a test to get a pass.** The gate has its own known answers
  and its own enumeration. It also proves that the rank mapping did not change
  (two frozen fixtures and their SHA-256 sums).
- **The truncation method is wrong for a word list where a prefix splits two
  ways.** The method needs an unambiguous prefix parse. The code must refuse a
  list that does not have it when the symbol set has a hyphen. The real list
  has it, and a permanent test proves that.
- **The page becomes slow.** The table needs 16 values for each setting
  change. The browser core must build its prefix table once for each word
  list. The plan author measured less than 0.1 second for the 16 values.
- **A known answer is wrong.** Then a correct step cannot pass. The step must
  stop as `blocked` and give the reason. It must not change the check.
- **Step 07 names the agent `codex`.** If that agent is not installed, the
  driver uses the fallback `claude`. The review is then less independent.
