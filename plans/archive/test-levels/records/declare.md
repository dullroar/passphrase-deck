---
gist: "Read me when: you need the proof that the full test level of this repository is declared, passes and matches the audit."
---

# Declare record

runner-commit: 866c80f162ca8697a345dbeb5933a33c8434e8ce
checked-head: 5dfa198ec051a6b72e3b334ec00f56a86a51644f
validator: ok
full-level: passed
ids-equal-to-audit: yes
verdict: fresh

## Commands

- `python3 -I <runner>/lib/levels.py validate test-levels.toml` printed `levels: ok test-levels.toml`.
- `python3 -I <runner>/lib/checkpoint.py check . test-levels <scratch>/rt/test-levels <head> --level full` ended with `CHECK PASSED`. Total time 25.4 s.
  - verify_wordlist 0.0 s, unittest 13.2 s, `npm ci` 0.5 s, playwright install 0.5 s, `npm audit` 0.5 s, `npm test` 9.2 s, release self-test 1.1 s, check_context 0.4 s.
- `python3 -I <runner>/lib/suite_ids.py compare <audit IDs> <check IDs>` exited 0: 72 IDs before, 77 after. The 5 new IDs are the tests of `tests/test_levels_parity.py`. No ID is missing.
- `python3 -I <runner>/lib/evidence.py status . test-levels <scratch>/rt/test-levels` printed `verdict fresh`.

## Known differences from the hosted workflow

- A step with `working-directory` becomes `cd <dir> && <command>`.
- `unittest discover` has `-v` for the ID list.
- `playwright install --with-deps chromium` is `playwright install chromium` on the host, because `--with-deps` needs `sudo`.

## Skipped checks

- Hosted CI on the exact head: not run here. Next check: read the hosted `test` workflow result for the final head.
- `context.yml` commands (secret guard, plan preflight, pinned controls profile): not in the full level. They are a separate workflow, and the controls profile needs a pinned install. Next check: the hosted `context` workflow.
- `--with-deps` system packages: not tested on the host. Next check: the hosted `test` workflow.
- The 107 Playwright tests are not in the ID list. The tool reads unittest output only. They ran and passed.
- The report record commit is after the checked head. The record file does not change the tested code. The driver runs acceptance on the plan head again.
