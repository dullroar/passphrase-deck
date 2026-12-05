#!/usr/bin/env bash
# Gate of plan adversarial-review-changes. Usage: bash gate.sh <step number 01 to 07>
#
# It runs the standing repository checks. Then it runs the acceptance checks of
# the plan for this step and for every earlier step. The plan owns this file and
# the files next to it. A step must not change them.
set -euo pipefail

step="${1:?usage: bash gate.sh <step number 01 to 07>}"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$(git -C "$here" rev-parse --show-toplevel)"

python3 scripts/verify_wordlist.py
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/check_feasibility.py
(cd tests/browser && npm ci && npx --no-install playwright install chromium && npm test)
python3 scripts/verify_release.py --self-test
python3 scripts/check_context.py
git diff --check
python3 "$here/check.py" "$step"
node "$here/check.mjs" "$step"
echo "gate passed: step $step"
