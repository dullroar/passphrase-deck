# Adversarial review changes

## Ralph loop prompt

> Read `AGENTS.md`, this file, [plan.md](./plan.md), and the assigned step.
> Work in the assigned worktree and branch. Change only files in the step's
> `touches`. Never change a file in `plans/adversarial-review-changes/acceptance/`.
> Keep all earlier gates, the wordlist, the rank mapping and the random draw
> rule. Run the step's `gate`. Do not weaken or delete the gate. Do not remove
> or weaken an existing test, except where the step names the change.
> When the gate passes, set `status: done`, record the command, the date and
> the result in `evidence`, then commit. If you cannot finish, keep
> `status: in_progress` and write "Resume notes". If you are blocked, set
> `status: blocked` and write the reason. Do not guess. Use public test
> fixtures and controlled random streams. Keep real generated passphrases out
> of chat, logs, prompts and evidence. Do not deploy. Write in Simplified
> Technical English.

## Goal

An external adversarial review of Passphrase Deck (2026-12-04) assumed an
attacker who knows the code, the wordlist, the settings and old passphrases.
It found the generation design sound under that assumption. It proposed
changes that give more strength and that show one risk the page did not show.
This plan makes those changes:

1. Select the scheme with the most outputs, not the first scheme that meets
   the floor.
2. Add an eight-word scheme and a ten-word scheme, so that a floor of 128 bits
   is possible.
3. Add a high-security preset to the page.
4. Calculate the entropy that stays when a destination silently truncates the
   password. Show it in the page, in the command line and in the documents.
5. Record the decisions and the user guidance from the review in the documents.

The owner uses the page for all new passwords. A wrong number is worse than no
number. Each step has known answers that the plan author calculated and
checked before the plan started.

## Done when

- `SCHEMES` holds four schemes in both runtimes: 4 words with 6 digits, then
  6, 8 and 10 words with 2 digits each.
- Both runtimes select the scheme with the most outputs. On an equal count the
  earlier scheme wins. Python and JavaScript agree on every row of the shared
  tables.
- The default policy (12 to 32 characters, 64 bits) gives the same scheme and
  the same output count as before this plan.
- A policy of 12 to 128 characters with a floor of 128 bits is valid.
- The page has a high-security preset. It sets the maximum length to 128 and
  the floor to 128. It deals nothing.
- Both runtimes calculate the bits that stay after a cut to 8, 10, 12, 16, 20,
  32, 64 and 72 characters. The values equal a brute-force enumeration on tiny
  word lists.
- The page shows these values for the current settings. The command line
  prints them with `--truncation`.
- `SPEC.md`, `README.md`, `SECURITY.md` and `docs/feasibility.md` state the
  new rules, the decisions and the guidance.
- An independent review step records a result for each of its 12 items.
- `bash plans/adversarial-review-changes/acceptance/gate.sh 07` passes.
- Every step is `done` with gate evidence.

## Out of scope

- The integrity of the hosted page. The owner decided on 2026-12-04 to use the
  hosted page as the normal workflow, to accept this risk, and to keep tight
  control of the host. Step 06 records the decision. No step changes the
  delivery design.
- A clipboard timer or a clipboard clear. The decision of 2026-11-24 stays:
  the page does not clear the clipboard. Step 06 adds advice only.
- The wordlist file, the rank mapping, the random draw rule, the position of
  the digits, the symbol rules and the error codes.
- Deployment and release. The owner does that with `docs/release.md` after
  this plan is merged.
