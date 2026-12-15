# Audit record

base-commit: 004e5d33780af0a0dae03edf0b416aa844199f14
python-version: 3.12.3
suite-command: python3 scripts/verify_wordlist.py && python3 -m unittest discover -v -s tests -p 'test_*.py' && (cd tests/browser && npm ci && npx --no-install playwright install chromium && npm audit --audit-level=high && npm test) && python3 scripts/verify_release.py --self-test && python3 scripts/check_context.py
id-format: unittest-verbose
runs: 3
ci-command: context.yml: python3 scripts/secret_guard.py --tracked
ci-command: context.yml: python3 scripts/secret_guard.py --range "$BASE_SHA..$HEAD_SHA"
ci-command: context.yml: python3 scripts/plan_preflight.py --all
ci-command: context.yml: python3 -m venv "$RUNNER_TEMP/controls-venv"
ci-command: context.yml: . "$RUNNER_TEMP/controls-venv/bin/activate"
ci-command: context.yml: sh scripts/controls-requirements.txt
ci-command: context.yml: echo "$RUNNER_TEMP/controls-venv/bin" >> "$GITHUB_PATH"
ci-command: context.yml: python3 -m deterministic_controls check --root . --profile ci --format json --report "$RUNNER_TEMP/controls.json"
ci-command: test.yml: python3 scripts/verify_wordlist.py
ci-command: test.yml: python3 -m unittest discover -s tests -p 'test_*.py'
ci-command: test.yml: npm ci
ci-command: test.yml: npx --no-install playwright install --with-deps chromium
ci-command: test.yml: npm audit --audit-level=high
ci-command: test.yml: npm test
ci-command: test.yml: python3 scripts/verify_release.py --self-test
ci-command: test.yml: python3 scripts/check_context.py
run-1-seconds: 25.4
run-1-exit: 0
run-1-ids: 72
run-1-id-hash: 5c437a209d485040
run-2-seconds: 25.7
run-2-exit: 0
run-2-ids: 72
run-2-id-hash: 5c437a209d485040
run-3-seconds: 25.5
run-3-exit: 0
run-3-ids: 72
run-3-id-hash: 5c437a209d485040
report-split: no
median-seconds: 25.5
ids-equal: yes
result: pass

## Notes

- Host change: `npx --no-install playwright install --with-deps chromium` needs `sudo`. It failed on the host (a password is required). The audit used `npx --no-install playwright install chromium` and the system libraries that are already present. The first audit with `--with-deps` failed in all three runs (exit 1). The second audit passed.
- The audit IDs are the 72 unittest IDs. The 107 Playwright tests are not in the ID list, because the tool reads unittest-verbose output only. They ran and passed in each run.
- Hosted CI runs the `context.yml` commands (secret guard, plan preflight, pinned controls profile). The suite command does not include them, except `scripts/check_context.py`. The controls profile needs a pinned install that the host run did not do.
- The median time of the suite is 25.5 seconds.
