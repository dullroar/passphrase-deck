---
id: 05-production-verification
status: retired
depends_on: [04-offline-release, 04a-single-file-release, 04b-symbol-set]
touches:
  - docs/release-evidence.json
  - docs/README.md
  - plans/build-passphrase-deck/steps/05-production-verification.md
lane: none
gate: python3 scripts/verify_release.py --production https://dullroar.com/passphrase.html --evidence docs/release-evidence.json --manifest "$RALPH_WORK/release/release-manifest.json" && python3 scripts/check_context.py && git diff --check
evidence: "2026-12-04: The owner closed the archived plan without running this gate. No acceptance evidence was recorded for independent review, real-phone checks, or the deployed artifact."
---

# Verify the reviewed release on the production host

The owner retired this step as part of the [archive decision](../plan.md#archive-decision).
The instructions below record the original gate. Use the
[release guide](../../../../docs/release.md) for future verification.

Start after the [operator handoff](../plan.md#operator-handoff-before-step-05).
Use sanitized operator evidence in `docs/release-evidence.json`. It must
identify the candidate revision and checksums, independent review date
and disposition, real iOS Safari and Android Chrome results, offline
mode and installation behavior, and the deployed artifact. Associate
all results with the same candidate. Use roles or approved references for
reviewers. Keep credentials, personal information, and generated values out
of the record.

Run the read-only production verifier prepared in steps 04 and 04a. It
must fail on missing evidence, unresolved findings, failed device checks, a
TLS failure, missing required response headers, external runtime origins,
an inline block that the meta CSP hash does not cover, or a byte mismatch.
Verify the actual hosted `passphrase.html` bytes against the reviewed
release manifest and test that generation and copy issue no network
requests after asset load. Document any platform limits and the
verified offline path. Changes to the candidate go back through the
affected gates and review before deployment.

Record the exact command, result, date, revision, and release checksums.
When review, real phone checks, publication authorization, or production
verification is missing, record what is needed and keep the gate open.
