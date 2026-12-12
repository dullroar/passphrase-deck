# Reuse decision

Use the measured no-change option permitted by the goal. The data below ranks the scoped repeat candidates by an upper bound on their observed total inclusive time. A full elimination is not possible where calls cover independent inputs or validation. No cache, assertion, fixture or pipeline change is made.

| Candidate | Observed counts and time | Decision |
| --- | --- | --- |
| Python real wordlist loads across five instrumented modules | 21 calls, about 53–55 ms total per full run; includes invalid-input tests and CLI paths, excludes subprocesses. | Retain. Some calls check different input or boundaries. A cache would need content, replacement, missing-file and validation-change detection plus mutation isolation. The ceiling includes work that cannot be shared. |
| JS truncation reference `allOutputs` | 317 calls, 16.70–17.39 ms per focused run. | Retain. Reuse could preserve all assertions but saves at most this measured total and adds reference state and isolation concerns. |
| Python `make_fixture_cases` | Two calls, 8.5–8.7 ms total. | Retain. The 240 separate fixed-seed cases and real fixture checks remain independent. |
| Python exhaustive `unrank_all` | 37 calls, 7.0–7.3 ms total. | Retain all rank, format, capitalization, fixture order and out-of-range assertions. |
| JS exhaustive `unrankAll` | 24 calls, 4.0–4.9 ms total; `bruteForce` 18 calls, 1.3–1.4 ms. | Retain independent JS computation and brute-force oracle. |

`make_cases` costs 0.226–0.235 s once, mostly seeded selection and its brute-force calls. It is not repeated setup eligible for caching in the run. Python `python_fixture` costs 3.12–3.32 s once and verifies production real-policy results, known answers and the fixture. Replacing it with the expected fixture would remove its independent check. Browser packaging, server and contexts test distinct file, server and offline boundaries. Their full gate totals do not isolate a safe reusable cost; no exact same end-to-end state was established. JSON fixtures are already read once in their relevant Python module or class and once per JS module evaluation; separate Playwright workers remain separate processes. Retain pinned browser dependencies, real Chromium, npm audit, release self-test, storage and lifecycle checks.

Three full baseline gates took 23.40, 22.56 and 22.24 seconds on the same local environment. There is no implementation change to measure as an after optimization. A later full candidate gate must still run and report its own times; these values are not candidate timing evidence. See [baseline](baseline.md) for commands, environment, measurements and their limits.

## Scratch negative probes

A scratch copy changed only the numeric `total` of the first synthetic exhaustive fixture case and ran `test_exhaustive.ExhaustiveRankTests.test_fixture_matches_python`. The test exited 1 with `FAIL` and `AssertionError` at its retained fixture equality. A second scratch copy changed one numeric expected bit count in the first real truncation fixture row and ran `test_truncation.RealListTests.test_fixture_matches_python`; it also exited 1 with `FAIL` and `AssertionError` at fixture equality. The probe runner captured assertion output and reported only the test identity, exit status and failure classification; it did not print fixture outputs. The probes show the retained Python checks detect these two specific mismatches, not that every possible mutation is detected. The tracked fixtures, tests, app and protected gates were never modified. The full unmodified baseline passed all three runs.
