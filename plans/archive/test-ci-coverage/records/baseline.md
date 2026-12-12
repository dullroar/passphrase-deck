# Baseline: test and CI coverage

Measured tree: `06fea11726aece8d4a0fb059839322d346982cf0`. The plan text names an older baseline. Local environment: Linux WSL2 x86-64, Python 3.12.3, Node 24.15.0, npm 12.2.2. Hosted `test/product` uses Ubuntu 24.04, Python 3.12 and Node 22; local timings are not hosted timings. Browser dependencies pin Playwright, playwright and playwright-core 1.65.1 in lockfile v3. The browser config runs one implicit Chromium project. The server uses `127.0.0.1:4173`; it cannot reuse an existing server.

## Python collection inventory

Command: `python3 -m unittest discover -s tests -p 'test_*.py' -v` at repository root. The 72 IDs below match the passing verbose runner output exactly. Loops within a test are not separate unittest IDs. The exact loop inputs and subtests remain in the cited source tests. No skip decorators or calls were found in the Python suite.

```text
test_exhaustive.ExhaustiveRankTests.test_cases_are_nontrivial
test_exhaustive.ExhaustiveRankTests.test_every_rank_matches_brute_force
test_exhaustive.ExhaustiveRankTests.test_outputs_split_back
test_exhaustive.ExhaustiveRankTests.test_length_limits_remove_exactly_the_expected_outputs
test_exhaustive.ExhaustiveRankTests.test_capitalization_keeps_count_and_distinctness
test_exhaustive.ExhaustiveRankTests.test_rank_outside_the_range_fails
test_exhaustive.ExhaustiveRankTests.test_fixture_matches_python
test_exhaustive.RandomBoundaryTests.test_largest_accepted_and_first_rejected_value
test_exhaustive.RandomBoundaryTests.test_draw_limit
test_exhaustive.RandomBoundaryTests.test_bad_source_and_bound
test_generator.GeneratorTests.test_wordlist_validation
test_generator.GeneratorTests.test_policy_and_bounds
test_generator.GeneratorTests.test_vectors_and_exhaustive_rank_mapping
test_generator.GeneratorTests.test_symbol_set_vectors_and_exhaustive_rank_mapping
test_generator.GeneratorTests.test_symbol_validation
test_generator.GeneratorTests.test_symbol_count_sets_entropy_and_one_symbol_matches_old_counts
test_generator.GeneratorTests.test_symbols_in_real_output
test_generator.GeneratorTests.test_cli_symbols
test_generator.GeneratorTests.test_real_list_rank_boundaries
test_generator.GeneratorTests.test_capitalize_option
test_generator.GeneratorTests.test_unbiased_rejection_and_limit
test_generator.GeneratorTests.test_production_source_and_lengths
test_generator.GeneratorTests.test_cli_controlled_and_errors
test_hyphen.HyphenTests.test_hyphen_is_an_allowed_symbol
test_hyphen.HyphenTests.test_limit_equals_allowed_characters
test_hyphen.HyphenTests.test_real_list_with_hyphen_is_uniquely_decodable
test_hyphen.HyphenTests.test_digits_and_other_symbols_cannot_join_the_parse
test_hyphen.HyphenTests.test_detector_agrees_with_brute_force_on_small_lists
test_hyphen.HyphenTests.test_brute_force_on_real_hyphenated_words_and_their_parts
test_plan_preflight.PreflightCliTests.test_clean_and_done_fixtures_pass
test_plan_preflight.PreflightCliTests.test_overlap_fails_with_gate_of_one_member
test_plan_preflight.PreflightCliTests.test_lane_fails_with_gate_of_independent_step
test_plan_preflight.PreflightCliTests.test_note_is_counted_but_visible_only_on_request
test_plan_preflight.PreflightCliTests.test_all_checks_only_active_folders_with_steps
test_plan_preflight.PreflightCliTests.test_bad_input_exits_two
test_plan_preflight.GraphTests.test_segment_overlap
test_plan_preflight.GraphTests.test_block_inline_and_quoted_values_parse_the_same
test_plan_preflight.GraphTests.test_transitively_ordered_pairs_are_ignored
test_plan_preflight.GraphTests.test_ancestor_of_only_one_member_cannot_witness_a_conflict
test_plan_preflight.GraphTests.test_done_or_unknown_dependencies_do_not_connect_live_steps
test_plan_preflight.GraphTests.test_dependency_cycle_gets_a_diagnostic
test_preflight.PreflightTests.test_table_has_all_three_states
test_preflight.PreflightTests.test_table_results
test_preflight.PreflightTests.test_valid_bits_meet_the_floor
test_preflight.PreflightTests.test_preflight_matches_select_policy
test_preflight.PreflightTests.test_preflight_does_not_call_the_random_source
test_release.SingleFileTest.test_script_opts_out_of_rocket_loader
test_release.SingleFileTest.test_multi_line_import_is_removed
test_release.ProductionNeedsManifestTest.test_production_refuses_to_run_without_manifest
test_selection.SelectionTests.test_tiny_lists_select_the_largest_brute_force_count
test_selection.SelectionTests.test_equal_count_selects_the_earlier_scheme_in_both_orders
test_selection.SelectionTests.test_threshold_above_the_largest_count_gives_none
test_selection.SelectionTests.test_real_list_larger_maximum_never_gives_fewer_outputs
test_selection.SelectionTests.test_real_list_high_floor_selects_ten_words
test_truncation.TinyListTests.test_random_lists_match_the_reference
test_truncation.TinyListTests.test_capitalization_does_not_change_the_count
test_truncation.TinyListTests.test_no_valid_output_gives_zero
test_truncation.TinyListTests.test_ambiguous_prefix_parse_is_refused
test_truncation.TinyListTests.test_ambiguous_list_without_hyphen_symbol_is_exact
test_truncation.RealListTests.test_limits
test_truncation.RealListTests.test_real_list_meets_the_condition
test_truncation.RealListTests.test_known_answers
test_truncation.RealListTests.test_large_limit_keeps_all_bits
test_truncation.RealListTests.test_compact_keeps_more_and_larger_limits_keep_more
test_truncation.RealListTests.test_bad_limit_or_format_is_a_value_error
test_truncation.RealListTests.test_bad_policy_is_a_policy_error
test_truncation.RealListTests.test_no_random_source
test_truncation.RealListTests.test_fixture_matches_python
test_truncation.DocumentationTests.test_eight_character_example_names_its_policies
test_truncation.CommandLineTests.test_default_table
test_truncation.CommandLineTests.test_options_are_used_and_count_and_capitalize_are_ignored
test_truncation.CommandLineTests.test_error_path
```

## Fixture provenance and assertion ownership

| Input | Provenance and current checks | Reuse boundary |
| --- | --- | --- |
| `parity.json` | Three fixed rank vectors plus `symbol_set` vectors. Python tests compare ranks and enumerate the tiny input space; `core.spec.js` compares JavaScript vectors to the same fixture. | Python `GeneratorTests.setUpClass` and JS `core.spec.js` each parse once per module evaluation. Targeted fixed ordering is distinct from unordered exhaustive set equality. |
| `exhaustive.json` | Six deterministic synthetic cases generated with seed 20260101 by `test_exhaustive.py`; Python regenerates all rank outputs and checks exact fixture equality. JavaScript checks each rank in fixture order and against its independent brute-force enumeration. Both independently test split, bounds, capitalization and random boundaries. | The Python fixture is read once for the parity assertion. `make_cases` builds cases once per class, but `unrank_all` and brute force are called repeatedly by different tests. JS reads once per module evaluation and repeats `unrankAll` and `bruteForce` in separate tests. |
| `truncation.json` | Python generates nine real-policy and eight tiny-list entries, checks known answers, bounds and ambiguous-prefix properties, then compares the fixture. JavaScript checks every real and tiny row and performs its own tiny brute-force checks. | Python reads once in the matching test; JS parses once in `truncation.spec.js`. Update requires `UPDATE_TRUNCATION=1`. |
| `preflight.json` | 37 shared cases; Python checks all three states, expected fields, entropy floor, selection agreement and absence of random calls. JS checks the shared expected fields and no random calls. | Python reads once at module import; JS reads once in `core.spec.js`. |

`UPDATE_EXHAUSTIVE=1` and `UPDATE_TRUNCATION=1` rewrite their respective fixtures. Normal baseline commands do not set these variables. Do not place generated outputs or secrets in logs or records. `core.spec.js` also invokes isolated Python once with three real policies, four deterministic ranks and two capitalization settings, then compares 24 outputs in memory with JS. This is cross-implementation parity, not a duplicate of tiny synthetic checks.

Candidate only: reuse immutable generated results per case within each implementation, preserving every assertion, all ranks, capitalization, split, bounds, fixed-order fixture equality and independent brute-force references. Do not replace exhaustive runs with sampled ranks. The targeted parity and exhaustive fixtures overlap in purpose but have different cases and ordering guarantees; remove no vector without an explicit coverage map. Wordlist corrupt-input checks and randomness rejection/limit tests deliberately repeat validation and must continue to exercise their own inputs. Any caching must preserve change detection and test isolation.

## Setup and release paths

Five Python classes load and validate the real wordlist in `setUpClass`: generator, hyphen, preflight, selection and truncation. The documentation test loads it again. Each `load_words` reads bytes, computes SHA-256 and parses records; CLI tests and the isolated browser parity subprocess can invoke additional loads. Mutation tests deliberately validate corrupt inputs and must not be cached as valid. `verify_wordlist.py` is an independent CI invocation and checks the pinned input. These are static caller counts, not measured total runtime calls.

`core.spec.js`, `selection.spec.js` and `truncation.spec.js` each parse the web wordlist at module evaluation; Playwright collection and workers may evaluate files in separate processes. `core.spec.js` separately checks web/data equality and digest. `offline.spec.js` and `single.spec.js` each run `package_release.py` in a `beforeAll` hook for their own release layout; single-file tests also start a loopback server. Hooks can run again on worker restart. Browser page tests use Playwright's isolated page/context fixtures; offline and single-file tests create their own contexts. Keep that isolation, offline routing, storage checks, live browser behavior, CSP checks and release format distinctions.

`verify_release.py --self-test` builds twice and tests checks using temporary outputs; `tests/test_release.py` also tests release behavior. Preserve both. The checked-in workflows have no deployment job. Do not infer historical deployment success or trigger publishing from this baseline.

## Cases and skip conditions

Python subtests are in `test_generator.py` (invalid policies and symbols), `test_selection.py` (tiny word lists and schemes), `test_plan_preflight.py` (fixture names, malformed CLI inputs, path overlaps and graph relations), and `test_truncation.py` (documentation paths). Other loops exercise all inputs within a single ID, including six exhaustive cases, 37 preflight rows, truncation rows and random boundaries. Their actual values are in the tracked fixtures and tests, which are the source of truth.

The default local browser suite has no unconditional skip. `offline.spec.js` skips the corrupt local-copy test only when `DECK_SITE_URL` is set, because it needs a local copy. `single.spec.js` expands two tests for both `file` and `server`; hosted mode is separately selected and has different setup. The default gate must not set `DECK_SITE_URL`. Exact browser case IDs and execution results require Playwright collection and are recorded separately when available.

### Additional repeated work candidates

- Python exhaustive runs `unrank_all` for each fixed case in several named tests, separately for plain and capitalized output. Reuse plain and capitalized results only within the test process, while keeping the independent brute-force checks and each assertion. The out-of-range test must still call the error path. Fixture regeneration must work when its test runs alone.
- Browser exhaustive repeats `unrankAll` for the same fixed cases across named tests. A worker-scoped immutable result can reduce work, but must not share mutable state between tests or replace the JS brute-force oracle or Python fixture comparison. Collection and worker evaluations are separate.
- Browser truncation `bruteForceShared` enumerates `allOutputs` for every limit and format in its tiny-case checks. Enumerate once per case and format and calculate each prefix group separately. Keep every `sharedPrefixCount` call and assertion, including the ambiguity tests. This is a test oracle optimization, not a production cache.
- Python truncation calls `make_fixture_cases()` in the capitalization and fixture tests; its separate 240 fixed-seed randomized cases test different inputs. Five known real-policy answer sets also appear in the nine generated fixture policies. Preserve both assertion sources and all random cases.

## Instrumented repeat measurements

On the local environment named above, three full Python discovery runs instrumented the named functions. All 72 tests passed each time. Timers are inclusive; do not add nested measurements. They include deliberate checks and are upper bounds, not projected savings.

| Function | Calls per run | Inclusive time, seconds, three runs |
| --- | ---: | --- |
| `test_exhaustive.make_cases` | 1 | 0.229, 0.226, 0.235 |
| `test_exhaustive.brute_force` | 57 | 0.226, 0.223, 0.232 |
| `test_exhaustive.unrank_all` | 37 | 0.0070, 0.0073, 0.0073 |
| `test_truncation.make_fixture_cases` | 2 | 0.0085, 0.0087, 0.0086 |
| `test_truncation.python_fixture` | 1 | 3.117, 3.322, 3.236 |

The expensive exhaustive brute-force calls occur mainly during the one-time seeded case selection and are included in `make_cases`. Do not replace this selection with preselected cases merely to improve timing. The fixture function exercises production truncation computations and independent fixture equality, so its duration is not a reusable setup measurement. Across generator, hyphen, preflight, selection and truncation modules, instrumented Python wordlist loads were 21 calls per run; elapsed totals for those separate modules were about 0.053–0.055 seconds. These include intentional invalid inputs and calls through CLI paths, so they are not all eligible for reuse. Calls in separate subprocesses are not included.

Three focused Playwright runs used an instrumented scratch copy of the two pure JavaScript test files, one worker, and a scratch config without the web server. Each run passed 19 tests. They did not launch or test a browser. The normal configuration could not bind its loopback server in the restricted profiling sandbox (`EPERM`); this focused profile is not a substitute for the full browser gate.

| Function | Calls per run | Inclusive time, milliseconds, three runs |
| --- | ---: | --- |
| `unrankAll` | 24 | 4.91, 4.07, 3.99 |
| `bruteForce` | 18 | 1.29, 1.42, 1.35 |
| `allOutputs` | 317 | 16.70, 16.86, 17.39 |

The possible savings from the measured test-only reuse candidates are below these totals. A cache adds isolation and invalidation concerns for very little gain. Recommend a measured no-change decision for those candidates. Keep the end-to-end page states: static inspection found no exact duplicate whose removal preserves isolated offline, storage, CSP, release layout and browser behavior. Raw instrumented logs and scratch scripts remain outside the repository in the execution scratch directory.


## Full local gates

Three complete warm local runs passed wordlist verification, 72 Python tests, all 107 existing Chromium tests, release self-test, context checks and plan preflight. Wall times were 23.40, 22.56 and 22.24 s. Python suite times were 12.589, 12.598 and 12.504 s. Playwright reported 8.9, 8.2 and 7.9 s. Each used the stock commands and ten local browser workers. Locked Playwright package versions were checked against the installed dependencies and the local Chromium 1255 revision. A separate `npm audit --audit-level=high` reported zero vulnerabilities. The timing excludes browser installation and network audit. The raw local gate results name the exact commands, IDs and outputs.

## Exact hosted baseline

Ruleset 27999582 protects `main` and requires successful `context` and `product` jobs with strict up-to-date status checks. The exact baseline passed the context and product runs. The context run uploaded a nonempty `controls-report` artifact of 507 bytes. Hosted product used Node 22.23.5, passed 72 Python and 107 Chromium tests, passed the same dependency audit and completed release self-test. The PR-only range scan is skipped during a branch push. Context, product and their upload and self-test steps have no publication stage. No live deployment or dispatch was triggered. [Context run](https://github.com/dullroar/passphrase-deck/actions/runs/49005991738), [product run](https://github.com/dullroar/passphrase-deck/actions/runs/49005991787)

The Actions job API reports approximate timings at one-second resolution. The context job took 10 s. Checkout took 1 s, pinned controls installation 5 s and artifact upload 1 s. The product job took 105 s. Checkout and Node setup took about 1 s each, Python tests 40 s, browser setup 25 s, browser tests 23 s, release self-test 3 s and context checks 8 s. Wordlist verification and audit each took less than one reported second. The team retained the raw jobs, artifacts and logs for exact evidence.

## Browser collection

`npm exec --offline -- playwright test --list --reporter=list` in `tests/browser` reported these 107 IDs in 10 files. The list omits source positions to keep the mnemonic IDs stable across line edits.

```text
app.spec.js › starts hidden with both formats and one-secret wording
app.spec.js › reveal and hide remove the secret from the DOM
app.spec.js › copy writes the chosen format to the clipboard
app.spec.js › copy denial is reported accurately
app.spec.js › deal another pair replaces the secret and hides it again
app.spec.js › keyboard use works for deal, reveal, and copy
app.spec.js › accessibility semantics expose names, states, and live regions
app.spec.js › settings expose length, entropy, capitalization, and symbols
app.spec.js › the symbol set is used, and a single symbol repeats
app.spec.js › a bad symbol set stops the deal and shows no passphrase
app.spec.js › a hyphen is an allowed separator symbol
app.spec.js › the reset control restores the default symbols by keyboard
app.spec.js › markup-like symbols show as text
app.spec.js › capitalization off by default gives lowercase words
app.spec.js › an infeasible policy shows a suggestion and no secret
app.spec.js › a disabled deal button shows a visible error next to it
app.spec.js › invalid input shows an error and keeps the floor
app.spec.js › layout is side by side on wide screens and stacked on phones
app.spec.js › no network request during deal or copy and no storage of secrets
app.spec.js › every load request is same origin and CSP blocks outside origins
app.spec.js › reload discards the secret and keeps nothing
app.spec.js › a corrupt word list stops generation
core.spec.js › web wordlist is identical to the pinned data file and digest
core.spec.js › wordlist parser rejects malformed input
core.spec.js › fixture vectors match the Python reference
core.spec.js › real wordlist ranks match Python, with and without capitalization
core.spec.js › capitalization changes only first letters and keeps lengths
core.spec.js › both formats meet length bounds at extreme ranks
core.spec.js › randBelow rejects biased values and bad input
core.spec.js › randBelow uses multi-byte draws for large bounds
core.spec.js › policy accepts documented policies
core.spec.js › policy rejects invalid input
core.spec.js › unsupported policy suggests a feasible change without lowering the floor first
core.spec.js › symbol set vectors match the Python fixture
core.spec.js › symbol count sets the output count
core.spec.js › symbol validation accepts good sets and rejects the whole set on a bad symbol
core.spec.js › preflight matches the shared table, so it matches Python
core.spec.js › preflight does not call the random source
exhaustive.spec.js › fixture holds several tiny cases
exhaustive.spec.js › every rank matches the brute force and the Python fixture
exhaustive.spec.js › outputs meet the length rules and split back
exhaustive.spec.js › length limits remove exactly the expected outputs
exhaustive.spec.js › capitalization keeps the count and the distinctness
exhaustive.spec.js › a rank outside the range fails
exhaustive.spec.js › random draw at its boundaries
exhaustive.spec.js › RANDOM_LIMIT after 128 draws returns no secret
exhaustive.spec.js › bad bound or bad source fails
lifecycle.spec.js › a change to each generation setting clears the secret
lifecycle.spec.js › an invalid setting clears the secret and does not deal
lifecycle.spec.js › a new deal clears the old secret first
lifecycle.spec.js › a failed deal leaves no secret
lifecycle.spec.js › a hidden tab clears the secret
lifecycle.spec.js › a visible tab does not clear the secret
lifecycle.spec.js › pagehide clears the secret
lifecycle.spec.js › pageshow with persisted true clears the secret
lifecycle.spec.js › pageshow with persisted false keeps the secret
lifecycle.spec.js › a copy failure keeps the secret and says so
lifecycle.spec.js › copy does not clear the clipboard or the secret
lifecycle.spec.js › logs and errors never hold a secret
lifecycle.spec.js › the notice says choosing a result lowers the strength
lifecycle.spec.js › the policy status names each state in words and gates Deal
lifecycle.spec.js › preflight makes no random call in the page
offline.spec.js › the packaged copy deals with the network off
offline.spec.js › copy works or fails clearly when the browser blocks the clipboard
offline.spec.js › generation and copy make no request after load
offline.spec.js › the packaged page has a strict policy and no outside origin
offline.spec.js › the packaged layout refuses a corrupt word list
preset.spec.js › the preset sets only the maximum and the floor
preset.spec.js › the preset keeps the other settings that the user changed
preset.spec.js › the preset clears the secret and deals nothing
preset.spec.js › the preset makes no random call
preset.spec.js › the policy status shows ten words and the bits after the preset
preset.spec.js › a deal after the preset gives ten words, nine symbols and two digits
preset.spec.js › the button has an accessible name and works from the keyboard
selection.spec.js › tiny lists select the largest brute-force count
selection.spec.js › equal count selects the earlier scheme in both orders
selection.spec.js › a threshold above the largest count gives null
selection.spec.js › real list: a larger maximum never gives fewer outputs
selection.spec.js › real list: 12 to 128 characters with a floor of 128 bits selects ten words
single.spec.js › passphrase.html deals from a file with the network blocked
single.spec.js › passphrase.html deals from a server with the network blocked
single.spec.js › passphrase.html makes no request after load
single.spec.js › copy fails clearly when the browser blocks the clipboard
single.spec.js › passphrase.html has a hash policy and loads nothing else
single.spec.js › the policy blocks an injected inline script and style from a file
single.spec.js › the policy blocks an injected inline script and style from a server
single.spec.js › passphrase.html refuses a corrupt word list
truncation-page.spec.js › the default settings show the limits below the maximum length
truncation-page.spec.js › the high-security preset shows all eight limits
truncation-page.spec.js › a maximum of 48 with a floor of 80 shows six limits
truncation-page.spec.js › a policy that is not valid hides the block and has no rows
truncation-page.spec.js › a bad symbol set hides the block
truncation-page.spec.js › capitalization does not change the values
truncation-page.spec.js › setting changes make no random call
truncation-page.spec.js › the summary opens the block from the keyboard
truncation-page.spec.js › the table has three column header cells
truncation-page.spec.js › the table holds no secret
truncation.spec.js › the limits are the documented limits
truncation.spec.js › every real row of the shared fixture gives the same value as Python
truncation.spec.js › every tiny row of the shared fixture gives the same value as Python
truncation.spec.js › the method agrees with a brute-force enumeration on tiny lists
truncation.spec.js › an ambiguous prefix parse is refused only with a hyphen symbol
truncation.spec.js › the real list has an unambiguous prefix parse with a hyphen symbol
truncation.spec.js › a bad limit or format throws an error that is not a PolicyError
truncation.spec.js › a bad policy or symbol set throws PolicyError
truncation.spec.js › limit 128 keeps all bits, compact keeps at least as much, a larger limit never keeps less
truncation.spec.js › the truncation analysis does not call the random source
```
