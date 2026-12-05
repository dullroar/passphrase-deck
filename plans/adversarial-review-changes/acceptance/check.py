#!/usr/bin/env python3
"""Acceptance checks of plan adversarial-review-changes (Python reference and documents).

Usage: check.py <step number>

It runs the checks of the given step and of every earlier step. The plan owns
this file. A step must not change it. It prints no generated passphrase.
Exit code 0 means that all checks passed.
"""
from collections import Counter
import contextlib
import hashlib
import importlib.util
import io
import itertools
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PLAN = HERE.parent
KNOWN = json.loads((HERE / 'known-answers.json').read_text(encoding='utf-8'))
DEFAULT = '.,#$_!?'


def find_root():
    for folder in HERE.parents:
        if (folder / 'python' / 'passphrase.py').is_file() and (folder / 'web' / 'core.js').is_file():
            return folder
    raise SystemExit('check.py: cannot find the repository root')


ROOT = find_root()
PASSED = []


class Failure(Exception):
    pass


def need(condition, message):
    if not condition:
        raise Failure(message)


def load_generator():
    spec = importlib.util.spec_from_file_location('passphrase_under_check', ROOT / 'python' / 'passphrase.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def text(relative):
    path = ROOT / relative
    need(path.is_file(), f'{relative} is missing')
    return path.read_text(encoding='utf-8')


def has_row(document, cells):
    """True if a Markdown table row has exactly these cells, in this order, at its start."""
    pattern = r'^\|' + ''.join(r'\s*' + re.escape(str(cell)) + r'\s*\|' for cell in cells)
    return re.search(pattern, document, re.MULTILINE) is not None


# ---------------------------------------------------------------------------
# References that share no code with python/passphrase.py.

def count_tuples(lengths, count, digits, minimum, maximum):
    """Count the valid ordered word tuples with a forward sum over total lengths."""
    totals = {0: 1}
    for _ in range(count):
        following = Counter()
        for total, ways in totals.items():
            for size, quantity in lengths.items():
                following[total + size] += ways * quantity
        totals = following
    return sum(ways for total, ways in totals.items()
               if minimum <= total + digits + count - 1 and total + digits + 2 * (count - 1) <= maximum)


def enumerate_outputs(words, count, digits, minimum, maximum, symbols):
    """Yield every valid (readable, compact) pair of a tiny word list."""
    for chosen in itertools.product(words, repeat=count):
        for gaps in itertools.product(symbols, repeat=count - 1):
            for number in range(10 ** digits):
                readable = ''.join(word + gap + ' ' for word, gap in zip(chosen, gaps))
                readable += chosen[-1] + str(number).zfill(digits)
                compact = readable.replace(' ', '')
                if minimum <= len(compact) and len(readable) <= maximum:
                    yield readable, compact


def enumerate_shared(words, count, digits, minimum, maximum, symbols, limit, fmt):
    """Return the largest number of valid outputs that share their first `limit` characters."""
    seen = Counter()
    for readable, compact in enumerate_outputs(words, count, digits, minimum, maximum, symbols):
        seen[(readable if fmt == 'readable' else compact)[:limit]] += 1
    return max(seen.values()) if seen else 0


# The smallest maximum length that meets a floor, with minimum 12: (floor, default symbols, one symbol).
SMALLEST_MAXIMUM = ((64, 27, 32), (80, 37, 46), (96, 45, 55), (112, 52, 64), (128, 59, 77))

# Text of the old rule (two schemes, the first that meets the floor wins). No document may keep it.
STALE_TEXT = ('four words with six digits, then six words with two digits',
              'neither supported scheme', 'first scheme with at least')


# ---------------------------------------------------------------------------
# Step 01: four schemes, and the scheme with the most outputs wins.

def step01():
    gen = load_generator()
    words = gen.load_words()
    lengths = Counter(map(len, words))
    schemes = [tuple(pair) for pair in KNOWN['schemes']]

    need([tuple(pair) for pair in gen.SCHEMES] == schemes,
         'python: SCHEMES must be (4, 6), (6, 2), (8, 2), (10, 2) in this order')
    need(hasattr(gen, '_select_scheme'), 'python: _select_scheme is missing')

    # The counting function keeps its old results.
    need(gen._completions(words, 4, 6, 12, 32)(4, 0) == 36742626714313,
         'python: the four-word count for 12 to 32 characters changed')
    need(gen._completions(words, 6, 2, 12, 48)(6, 0) * 100 == 1767490168328080038268500,
         'python: the six-word count for 12 to 48 characters changed')

    # Tiny lists: the answer comes from an enumeration of every output.
    for case in KNOWN['selection_tiny']:
        got = gen._select_scheme(case['words'], [tuple(pair) for pair in case['schemes']],
                                 case['minimum'], case['maximum'], int(case['threshold']),
                                 case['symbol_count'])
        want = case['expect']
        if want is None:
            need(got is None, f'python: _select_scheme must return None for {case}')
        else:
            need(got is not None and (got[0], got[1], str(got[2])) ==
                 (want['count'], want['digits'], want['outputs']),
                 f'python: _select_scheme gives the wrong scheme for {case}')
            need(callable(got[3]), 'python: _select_scheme must return the suffix function as item 4')

    # Real list: known answers.
    for row in KNOWN['selection_real']:
        args = (row['minimum'], row['maximum'], row['entropy'], row['symbols'])
        label = f'{args[0]}-{args[1]}, {args[2]} bits, {len(args[3])} symbols'
        flight = gen.preflight(words, *args)
        if row['state'] == 'valid':
            count, digits, outputs, _ = gen.select_policy(words, *args)
            need((count, digits, str(outputs)) == (row['count'], row['digits'], row['outputs']),
                 f'python: select_policy is wrong for {label}')
            need({k: flight.get(k) for k in ('state', 'count', 'digits', 'bits')} ==
                 {'state': 'valid', 'count': row['count'], 'digits': row['digits'], 'bits': row['bits']},
                 f'python: preflight is wrong for {label}')
        else:
            try:
                gen.select_policy(words, *args)
            except gen.PolicyError as exc:
                need(exc.code == 'POLICY_UNSUPPORTED', f'python: wrong error code for {label}')
            else:
                raise Failure(f'python: select_policy must reject {label}')
            need(flight.get('state') == 'unsupported' and flight.get('code') == 'POLICY_UNSUPPORTED',
                 f'python: preflight must report unsupported for {label}')

    # Real list: for every maximum the selected scheme has the most outputs. A separate count proves it.
    previous = 0
    for maximum in range(12, 129):
        counts = [count_tuples(lengths, c, d, 12, maximum) * 10 ** d * 7 ** (c - 1) for c, d in schemes]
        best = max(counts)
        got = gen._select_scheme(words, schemes, 12, maximum, 1, 7)
        if best == 0:
            need(got is None, f'python: no scheme has an output at maximum {maximum}')
            continue
        need(got is not None and got[2] == best and (got[0], got[1]) == schemes[counts.index(best)],
             f'python: the selected scheme is not the strongest at maximum {maximum}')
        need(best >= previous, f'python: a larger maximum gives fewer outputs at {maximum}')
        previous = best
    previous = None
    for minimum in range(1, 129):
        got = gen._select_scheme(words, schemes, minimum, 128, 1, 7)
        outputs = got[2] if got else 0
        need(previous is None or outputs <= previous,
             f'python: a larger minimum gives more outputs at {minimum}')
        previous = outputs

    for floor, with_default, with_one in SMALLEST_MAXIMUM:
        for symbols, smallest in ((DEFAULT, with_default), ('_', with_one)):
            need(gen.preflight(words, 12, smallest, floor, symbols)['state'] == 'valid' and
                 gen.preflight(words, 12, smallest - 1, floor, symbols)['state'] == 'unsupported',
                 f'python: the smallest maximum for {floor} bits with {len(symbols)} symbols must be {smallest}')

    # The rank mapping did not change. The frozen public fixtures prove it.
    for name, digest in KNOWN['frozen_fixtures'].items():
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        need(actual == digest, f'{name} changed. This plan does not change the rank mapping.')
    exhaustive = json.loads(text('tests/fixtures/exhaustive.json'))
    for case in exhaustive['cases']:
        suffix = gen._completions(case['words'], case['word_count'], case['digits'],
                                  case['minimum'], case['maximum'])
        total = (suffix(case['word_count'], 0) * 10 ** case['digits'] *
                 len(case['symbols']) ** (case['word_count'] - 1))
        need(total == case['total'] == len(case['outputs']), 'python: an exhaustive fixture total changed')
        for rank, pair in enumerate(case['outputs']):
            got = gen._unrank(case['words'], case['word_count'], case['digits'], rank, suffix,
                              False, case['symbols'])
            need(list(got) == pair, 'python: the rank mapping changed')

    # The shared preflight table holds every known answer, so the browser tests check them too.
    table = json.loads(text('tests/fixtures/preflight.json'))
    for settings in KNOWN['preflight_settings_to_keep']:
        need(sum(case['settings'] == settings for case in table) == 1,
             f'tests/fixtures/preflight.json: keep exactly one row for the old settings {settings}')
    need({case['expect']['state'] for case in table} == {'malformed', 'unsupported', 'valid'},
         'tests/fixtures/preflight.json must keep all three states')
    for row in KNOWN['selection_real']:
        settings = {k: row[k] for k in ('minimum', 'maximum', 'entropy', 'symbols')}
        if row['state'] == 'valid':
            expect = {'state': 'valid', 'count': row['count'], 'digits': row['digits'], 'bits': row['bits']}
        else:
            expect = {'state': 'unsupported', 'code': 'POLICY_UNSUPPORTED'}
        matches = [case for case in table if case['settings'] == settings]
        need(len(matches) == 1 and matches[0]['expect'] == expect,
             f'tests/fixtures/preflight.json needs exactly one row for {settings} with {expect}')

    # The feasibility script keeps its own count and reports the new rule.
    source = text('scripts/check_feasibility.py')
    need('passphrase' not in source.replace('passphrases', ''),
         'scripts/check_feasibility.py must keep its own count. It must not import python/passphrase.py.')
    run = subprocess.run([sys.executable, 'scripts/check_feasibility.py'], cwd=ROOT,
                         capture_output=True, text=True, check=False)
    need(run.returncode == 0, 'scripts/check_feasibility.py failed')
    for line in ('12-32, 64 bits: 4 words, 6 digits; 36742626714313 word tuples;',
                 '12-48, 80 bits: 8 words, 2 digits;',
                 '12-128, 128 bits: 10 words, 2 digits;',
                 '12-12, 80 bits: impossible for supported schemes'):
        need(line in run.stdout, f'scripts/check_feasibility.py must print a line that starts with: {line}')

    # The specification states the four schemes and the new rule.
    spec = text('SPEC.md')
    for cells in ((1, 4, 6), (2, 6, 2), (3, 8, 2), (4, 10, 2)):
        need(has_row(spec, cells), f'SPEC.md needs the scheme table row | {cells[0]} | {cells[1]} | {cells[2]} |')
    flat = ' '.join(spec.split())
    for stale in STALE_TEXT:
        need(stale not in flat, f'SPEC.md still has the old text: "{stale}"')
    PASSED.append('01 scheme selection (python, fixtures, feasibility script, SPEC.md)')


# ---------------------------------------------------------------------------
# Step 02: the high-security preset. The browser checks are in check.mjs.

def step02():
    spec = ' '.join(text('SPEC.md').split())
    need('High-security preset' in spec, 'SPEC.md must describe the High-security preset')
    PASSED.append('02 high-security preset (SPEC.md)')


# ---------------------------------------------------------------------------
# Step 03: the truncation analysis in the Python reference.

def step03():
    gen = load_generator()
    words = gen.load_words()
    limits = KNOWN['truncation_limits']
    need(list(getattr(gen, 'TRUNCATION_LIMITS', ())) == limits,
         f'python: TRUNCATION_LIMITS must be {limits}')
    need(hasattr(gen, '_shared_prefix_count') and hasattr(gen, 'truncation_bits'),
         'python: _shared_prefix_count and truncation_bits are needed')

    # Tiny lists: every value comes from an enumeration of every output.
    for case in KNOWN['truncation_tiny']:
        base = (case['words'], case['count'], case['digits'], case['minimum'], case['maximum'],
                case['symbols'])
        for limit, fmt, shared in case['rows']:
            got = gen._shared_prefix_count(*base, limit, fmt)
            need(got == shared, f'python: _shared_prefix_count is wrong for {base}, limit {limit}, {fmt}')

    # A list with an ambiguous prefix parse. With a hyphen symbol the function must refuse.
    amb = KNOWN['ambiguous_prefix']
    base = (amb['words'], amb['count'], amb['digits'], amb['minimum'], amb['maximum'])
    for fmt in ('readable', 'compact'):
        try:
            gen._shared_prefix_count(*base, amb['refuse_symbols'], 5, fmt)
        except gen.PolicyError:
            raise Failure('python: the ambiguous-prefix refusal must be a ValueError, not a PolicyError')
        except ValueError:
            pass
        else:
            raise Failure('python: _shared_prefix_count must refuse an ambiguous prefix parse')
    for limit, fmt, shared in amb['accept_rows']:
        need(gen._shared_prefix_count(*base, amb['accept_symbols'], limit, fmt) == shared,
             'python: without a hyphen symbol the ambiguous list must still give the exact count')

    # The real list has an unambiguous prefix parse. The analysis relies on this fact.
    known = set(words)
    need(not any(word[:i] in known for word in words for i, char in enumerate(word) if char == '-'),
         'the word list has a hyphenated word whose left part is a list word')

    # Real list: known answers. No random source is read.
    def forbidden(*_args, **_kwargs):
        raise Failure('python: the truncation analysis called the random source')

    saved = (gen.secrets.token_bytes, gen._randbelow)
    gen.secrets.token_bytes, gen._randbelow = forbidden, forbidden
    try:
        for policy in KNOWN['truncation_real']:
            args = (policy['minimum'], policy['maximum'], policy['entropy'], policy['symbols'])
            for limit, readable, compact in policy['rows']:
                got = (gen.truncation_bits(words, *args, limit, 'readable'),
                       gen.truncation_bits(words, *args, limit, 'compact'))
                need(got == (readable, compact),
                     f'python: truncation_bits is wrong for {args[:3]}, {len(args[3])} symbols, limit {limit}')
        # A limit that cuts nothing keeps all bits.
        need(gen.truncation_bits(words, 12, 32, 64, DEFAULT, 128, 'readable') ==
             gen.preflight(words, 12, 32, 64, DEFAULT)['bits'],
             'python: a limit above the longest output must keep all bits')
        for limit in (0, 129, -1, 8.0, True, '8', None):
            try:
                gen.truncation_bits(words, 12, 32, 64, DEFAULT, limit, 'readable')
            except gen.PolicyError:
                raise Failure('python: a bad limit must raise ValueError, not PolicyError')
            except ValueError:
                continue
            raise Failure(f'python: truncation_bits must reject the limit {limit!r}')
        for fmt in ('Readable', '', None, 'both'):
            try:
                gen.truncation_bits(words, 12, 32, 64, DEFAULT, 16, fmt)
            except gen.PolicyError:
                raise Failure('python: a bad format must raise ValueError, not PolicyError')
            except ValueError:
                continue
            raise Failure(f'python: truncation_bits must reject the format {fmt!r}')
        try:
            gen.truncation_bits(words, 12, 14, 64, DEFAULT, 8, 'compact')
        except gen.PolicyError as exc:
            need(exc.code == 'POLICY_UNSUPPORTED', 'python: an unsupported policy keeps its error code')
        else:
            raise Failure('python: truncation_bits must reject an unsupported policy')

        # The command line prints the table and makes no passphrase.
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = gen.main(['--truncation'])
        default = next(p for p in KNOWN['truncation_real']
                       if (p['minimum'], p['maximum'], p['entropy'], p['symbols']) == (12, 32, 64, DEFAULT))
        expected = ['scheme: 4 words, 6 digits, 73 bits', 'limit readable compact']
        expected += [' '.join(map(str, row)) for row in default['rows']]
        need(code == 0 and out.getvalue().splitlines() == expected and err.getvalue() == '',
             'python: --truncation must print the scheme line, the header and one line for each limit')
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = gen.main(['--truncation', '--max', '128', '--entropy', '128', '--symbols', '_'])
        need(code == 0 and out.getvalue().splitlines()[0] == 'scheme: 10 words, 2 digits, 135 bits'
             and out.getvalue().splitlines()[-1] == '72 88 94',
             'python: --truncation must follow the policy options')
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = gen.main(['--truncation', '--max', '14'])
        need(code == 1 and out.getvalue() == '' and 'POLICY_UNSUPPORTED' in err.getvalue(),
             'python: --truncation with an unsupported policy must fail and print nothing on stdout')
    finally:
        gen.secrets.token_bytes, gen._randbelow = saved

    # The shared fixture for the browser port is correct.
    fixture = json.loads(text('tests/fixtures/truncation.json'))
    need(fixture.get('limits') == limits, 'tests/fixtures/truncation.json: "limits" is wrong')
    real = {(p['minimum'], p['maximum'], p['entropy'], p['symbols']): p['rows'] for p in fixture.get('real', [])}
    for policy in KNOWN['truncation_real']:
        key = (policy['minimum'], policy['maximum'], policy['entropy'], policy['symbols'])
        need(real.get(key) == policy['rows'],
             f'tests/fixtures/truncation.json: "real" needs the known rows for {key[:3]}, {len(key[3])} symbols')
    tiny = fixture.get('tiny', [])
    need(len(tiny) >= 6, 'tests/fixtures/truncation.json: "tiny" needs at least 6 cases')
    hyphen_symbol = hyphen_word = partial = False
    for case in tiny:
        base = (case['words'], case['count'], case['digits'], case['minimum'], case['maximum'],
                case['symbols'])
        need(len(case['words']) ** case['count'] * len(case['symbols']) ** (case['count'] - 1)
             * 10 ** case['digits'] <= 20000, 'tests/fixtures/truncation.json: a tiny case is too large')
        total = sum(1 for _ in enumerate_outputs(*base))
        need(total > 0 and {fmt for _, fmt, _ in case['rows']} == {'readable', 'compact'}
             and len(case['rows']) >= 2 * case['maximum'],
             'tests/fixtures/truncation.json: each tiny case needs both formats and every limit from 1 to the maximum')
        for limit, fmt, shared in case['rows']:
            need(shared == enumerate_shared(*base, limit, fmt),
                 'tests/fixtures/truncation.json: a tiny row does not match the enumeration')
            partial = partial or 1 < shared < total
        hyphen_symbol = hyphen_symbol or '-' in case['symbols']
        hyphen_word = hyphen_word or any('-' in word for word in case['words'])
    need(hyphen_symbol and hyphen_word and partial,
         'tests/fixtures/truncation.json: "tiny" needs a hyphen symbol, a hyphenated word and partial cuts')

    spec = text('SPEC.md')
    need(re.search(r'^## Silent truncation\s*$', spec, re.MULTILINE), 'SPEC.md needs the section "## Silent truncation"')
    PASSED.append('03 truncation analysis (python, command line, fixture, SPEC.md)')


# ---------------------------------------------------------------------------
# Steps 04 and 05: the browser core and the page. The checks are in check.mjs.

def step04():
    PASSED.append('04 no Python check (see check.mjs)')


def step05():
    PASSED.append('05 no Python check (see check.mjs)')


# ---------------------------------------------------------------------------
# Step 06: the documents.

def step06():
    feasibility = text('docs/feasibility.md')
    for cells in ((12, 32, 64, 4, 6, 73), (12, 48, 80, 8, 2, 105), (12, 64, 64, 10, 2, 138),
                  (12, 128, 128, 10, 2, 161)):
        need(has_row(feasibility, cells),
             'docs/feasibility.md needs the policy table row | ' + ' | '.join(map(str, cells)) + ' |')
    for cells in SMALLEST_MAXIMUM:
        need(has_row(feasibility, cells),
             'docs/feasibility.md needs the floor table row | ' + ' | '.join(map(str, cells)) + ' |')
    default = next(p for p in KNOWN['truncation_real']
                   if (p['minimum'], p['maximum'], p['entropy'], p['symbols']) == (12, 32, 64, DEFAULT))
    preset = next(p for p in KNOWN['truncation_real']
                  if (p['minimum'], p['maximum'], p['entropy'], p['symbols']) == (12, 128, 128, DEFAULT))
    for row_default, row_preset in zip(default['rows'], preset['rows']):
        cells = row_default + row_preset[1:]
        need(has_row(feasibility, cells),
             'docs/feasibility.md needs the truncation table row | ' + ' | '.join(map(str, cells)) + ' |')
    security = text('SECURITY.md')
    for heading in ('## Silent truncation', '## Hosted page: owner decision', '## Clipboard'):
        need(re.search('^' + re.escape(heading) + r'\s*$', security, re.MULTILINE),
             f'SECURITY.md needs the section "{heading}"')
    need('2026-12-04' in security, 'SECURITY.md must give the date of the owner decision (2026-12-04)')
    readme = text('README.md')
    for heading in ('## Choose an entropy floor', '## If a site cuts the password'):
        need(re.search('^' + re.escape(heading) + r'\s*$', readme, re.MULTILINE),
             f'README.md needs the section "{heading}"')
    need('High-security preset' in readme, 'README.md must describe the High-security preset')
    need('--truncation' in text('python/README.md'), 'python/README.md must describe --truncation')
    for name in ('README.md', 'SECURITY.md', 'SPEC.md', 'docs/feasibility.md'):
        flat = ' '.join(text(name).split())
        for stale in STALE_TEXT:
            need(stale not in flat, f'{name} still has the old text: "{stale}"')
    PASSED.append('06 documents')


# ---------------------------------------------------------------------------
# Step 07: the independent review record.

REVIEW_ITEMS = ('R01', 'R02', 'R03', 'R04', 'R05', 'R06', 'R07', 'R08', 'R09', 'R10', 'R11', 'R12')


def step07():
    path = PLAN / 'records' / 'review.md'
    need(path.is_file(), 'records/review.md is missing')
    record = path.read_text(encoding='utf-8')
    need(re.search(r'^reviewed-commit: [0-9a-f]{40}\s*$', record, re.MULTILINE),
         'records/review.md needs the line "reviewed-commit: <40-character Git revision>"')
    need(re.search(r'^reviewer: \S.*$', record, re.MULTILINE),
         'records/review.md needs the line "reviewer: <agent and model>"')
    for item in REVIEW_ITEMS:
        match = re.search(r'^\|\s*' + item + r'\s*\|\s*(\w+)\s*\|\s*(.*?)\s*\|\s*$', record, re.MULTILINE)
        need(match is not None, f'records/review.md needs one table row for {item}')
        need(match.group(1) == 'pass', f'records/review.md: {item} is "{match.group(1)}". Every item must be "pass".')
        need(len(match.group(2)) >= 20, f'records/review.md: {item} needs evidence (what you ran or read, and the result)')
    PASSED.append('07 independent review record')


STEPS = [step01, step02, step03, step04, step05, step06, step07]


def main(argv):
    if len(argv) != 1 or not re.fullmatch(r'0[1-7]', argv[0]):
        print(__doc__)
        return 2
    try:
        for check in STEPS[:int(argv[0])]:
            check()
    except Failure as failure:
        for line in PASSED:
            print(f'ok   {line}')
        print(f'FAIL {failure}')
        return 1
    for line in PASSED:
        print(f'ok   {line}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
