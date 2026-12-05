"""Tests of the truncation analysis ("Silent truncation" in SPEC.md).

The brute-force reference below builds every output, cuts it and counts the
groups. It shares no code with python/passphrase.py. The fixture
tests/fixtures/truncation.json holds the public result for the browser tests.
To rewrite the fixture after a deliberate change, set UPDATE_TRUNCATION=1.
"""
from collections import Counter
import contextlib
import importlib.util
import io
import itertools
import json
import os
from pathlib import Path
import random
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'tests/fixtures/truncation.json'
spec = importlib.util.spec_from_file_location('passphrase_truncation', ROOT / 'python/passphrase.py')
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)

DEFAULT = '.,#$_!?'
LIMITS = [8, 10, 12, 16, 20, 32, 64, 72]
FIXTURE_SEED = 20261204
RANDOM_SEED = 20261205
MAX_BEFORE_RULES = 20000

# The policies of the "real" part of the fixture: (minimum, maximum, entropy, symbols).
REAL_POLICIES = (
    (12, 32, 64, DEFAULT),
    (12, 32, 64, '_'),
    (12, 32, 64, '-'),
    (12, 32, 64, '!"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~'),
    (12, 48, 80, DEFAULT),
    (12, 64, 64, DEFAULT),
    (12, 128, 128, DEFAULT),
    (12, 128, 128, '_'),
    (12, 128, 128, '.-'),
)

# Known answers on the real list: policy -> rows of [limit, readable bits, compact bits].
KNOWN = {
    (12, 32, 64, DEFAULT): [[8, 15, 16], [10, 19, 21], [12, 24, 26], [16, 31, 37],
                            [20, 41, 47], [32, 73, 73], [64, 73, 73], [72, 73, 73]],
    (12, 32, 64, '_'): [[8, 12, 14], [10, 16, 18], [12, 21, 23], [16, 26, 31],
                        [20, 33, 38], [32, 64, 64], [64, 64, 64], [72, 64, 64]],
    (12, 48, 80, DEFAULT): [[8, 17, 20], [10, 21, 25], [12, 25, 30], [16, 34, 40],
                            [20, 43, 50], [32, 69, 82], [64, 105, 105], [72, 105, 105]],
    (12, 128, 128, DEFAULT): [[8, 11, 11], [10, 15, 15], [12, 18, 19], [16, 23, 26],
                              [20, 28, 31], [32, 47, 51], [64, 91, 100], [72, 104, 114]],
    (12, 128, 128, '_'): [[8, 11, 11], [10, 12, 12], [12, 15, 17], [16, 20, 23],
                          [20, 25, 25], [32, 38, 43], [64, 77, 84], [72, 88, 94]],
}

DEFAULT_TABLE = """scheme: 4 words, 6 digits, 73 bits
limit readable compact
8 15 16
10 19 21
12 24 26
16 31 37
20 41 47
32 73 73
64 73 73
72 73 73
"""


def brute_outputs(words, count, digits, minimum, maximum, symbols, capitalize=False):
    """Return every valid (readable, compact) pair, built from scratch."""
    found = []
    for chosen in itertools.product(words, repeat=count):
        shown = [w[:1].upper() + w[1:] if capitalize else w for w in chosen]
        for gaps in itertools.product(symbols, repeat=count - 1):
            for number in range(10 ** digits):
                readable = ''.join(w + g + ' ' for w, g in zip(shown, gaps))
                readable += shown[-1] + (str(number).zfill(digits) if digits else '')
                compact = readable.replace(' ', '')
                if minimum <= len(compact) and len(readable) <= maximum:
                    found.append((readable, compact))
    return found


def brute_shared(outputs, limit, fmt):
    """Return the size of the largest group of outputs with equal first limit characters."""
    index = 0 if fmt == 'readable' else 1
    groups = Counter(pair[index][:limit] for pair in outputs)
    return max(groups.values()) if groups else 0


def ambiguous(words, symbols):
    """Return True when a hyphen symbol lets a cut value split in two ways."""
    known = set(words)
    return '-' in symbols and any(
        word[:i] in known for word in words for i, char in enumerate(word) if char == '-')


def before_rules(words, count, digits, symbols):
    return len(words) ** count * len(symbols) ** (count - 1) * 10 ** digits


def random_words(rng, alphabet, hyphen):
    size = rng.randint(2, 5)
    words = set()
    while len(words) < size:
        word = ''.join(rng.choice(alphabet) for _ in range(rng.randint(1, 4)))
        if hyphen and rng.random() < 0.4 and len(word) < 4:
            cut = rng.randint(0, len(word))
            word = word[:cut] + '-' + word[cut:]
        words.add(word)
    return sorted(words)


def random_case(rng, limit_total, hyphen_symbol, hyphen_word, digits_low=1):
    """Return one random tiny case that meets the condition of the method, or None."""
    words = random_words(rng, 'ab', hyphen_word)
    count = rng.randint(1, 3)
    digits = rng.randint(digits_low, 2)
    symbols = ''.join(rng.sample('.,#', rng.randint(1, 2)))
    if hyphen_symbol:
        symbols += '-'
    if before_rules(words, count, digits, symbols) > limit_total or ambiguous(words, symbols):
        return None
    shortest = count * min(map(len, words)) + digits + count - 1
    minimum = rng.randint(1, shortest + 3)
    maximum = rng.randint(minimum, minimum + 10)
    return {'words': words, 'count': count, 'digits': digits, 'minimum': minimum,
            'maximum': maximum, 'symbols': symbols}


def case_args(case):
    return (case['words'], case['count'], case['digits'], case['minimum'], case['maximum'],
            case['symbols'])


def make_fixture_cases():
    """Build the tiny cases of the fixture from a fixed seed. Rows come from the reference."""
    rng = random.Random(FIXTURE_SEED)
    cases = []
    while len(cases) < 8:
        position = len(cases)
        case = random_case(rng, 2000, hyphen_symbol=position % 2 == 0,
                           hyphen_word=position < 4)
        if case is None:
            continue
        if position < 4 and not any('-' in word for word in case['words']):
            continue
        outputs = brute_outputs(*case_args(case))
        if not outputs:
            continue
        rows = [[limit, fmt, brute_shared(outputs, limit, fmt)]
                for fmt in ('readable', 'compact') for limit in range(1, case['maximum'] + 3)]
        if not any(1 < shared < len(outputs) for _, _, shared in rows):
            continue
        cases.append(dict(case, rows=rows))
    return cases


def python_fixture(words):
    real = []
    for policy in REAL_POLICIES:
        rows = [[limit, generator.truncation_bits(words, *policy, limit, 'readable'),
                 generator.truncation_bits(words, *policy, limit, 'compact')]
                for limit in LIMITS]
        minimum, maximum, entropy, symbols = policy
        real.append({'minimum': minimum, 'maximum': maximum, 'entropy': entropy,
                     'symbols': symbols, 'rows': rows})
    return {'limits': LIMITS, 'real': real, 'tiny': make_fixture_cases()}


def run_main(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = generator.main(argv)
    return code, out.getvalue(), err.getvalue()


class TinyListTests(unittest.TestCase):
    def test_random_lists_match_the_reference(self):
        rng = random.Random(RANDOM_SEED)
        checked = 0
        hyphen_symbol = hyphen_word = partial = False
        while checked < 240:
            case = random_case(rng, 1500, hyphen_symbol=rng.random() < 0.5,
                               hyphen_word=rng.random() < 0.6, digits_low=0)
            if case is None:
                continue
            outputs = brute_outputs(*case_args(case))
            for fmt in ('readable', 'compact'):
                for limit in range(1, case['maximum'] + 3):
                    expected = brute_shared(outputs, limit, fmt)
                    got = generator._shared_prefix_count(*case_args(case), limit, fmt)
                    self.assertEqual(got, expected, (case, limit, fmt))
                    partial = partial or 1 < expected < len(outputs)
            hyphen_symbol = hyphen_symbol or '-' in case['symbols']
            hyphen_word = hyphen_word or any('-' in word for word in case['words'])
            checked += 1
        self.assertTrue(hyphen_symbol and hyphen_word and partial)

    def test_capitalization_does_not_change_the_count(self):
        for case in make_fixture_cases():
            plain = brute_outputs(*case_args(case))
            capital = brute_outputs(*case_args(case), capitalize=True)
            for fmt in ('readable', 'compact'):
                for limit in range(1, case['maximum'] + 3):
                    self.assertEqual(brute_shared(capital, limit, fmt),
                                     brute_shared(plain, limit, fmt))

    def test_no_valid_output_gives_zero(self):
        self.assertEqual(generator._shared_prefix_count(['ab'], 2, 1, 50, 60, '.', 3, 'compact'), 0)

    def test_ambiguous_prefix_parse_is_refused(self):
        words = ['a', 'a-b', 'ba']
        for fmt in ('readable', 'compact'):
            with self.assertRaises(ValueError) as caught:
                generator._shared_prefix_count(words, 2, 1, 1, 12, '-.', 5, fmt)
            self.assertNotIsInstance(caught.exception, generator.PolicyError)
            self.assertEqual(str(caught.exception),
                             'truncation analysis needs an unambiguous prefix parse')

    def test_ambiguous_list_without_hyphen_symbol_is_exact(self):
        args = (['a', 'a-b', 'ba'], 2, 1, 1, 12, '.,')
        outputs = brute_outputs(*args)
        for fmt in ('readable', 'compact'):
            for limit in range(1, 15):
                self.assertEqual(generator._shared_prefix_count(*args, limit, fmt),
                                 brute_shared(outputs, limit, fmt))


class RealListTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.words = generator.load_words()

    def test_limits(self):
        self.assertEqual(list(generator.TRUNCATION_LIMITS), LIMITS)

    def test_real_list_meets_the_condition(self):
        self.assertFalse(ambiguous(self.words, '-'))
        hyphenated = sorted(word for word in self.words if '-' in word)
        self.assertEqual(hyphenated, ['drop-down', 'felt-tip', 't-shirt', 'yo-yo'])

    def test_known_answers(self):
        for policy, rows in KNOWN.items():
            for limit, readable, compact in rows:
                got = (generator.truncation_bits(self.words, *policy, limit, 'readable'),
                       generator.truncation_bits(self.words, *policy, limit, 'compact'))
                self.assertEqual(got, (readable, compact), (policy, limit))

    def test_large_limit_keeps_all_bits(self):
        for policy in ((12, 32, 64, DEFAULT), (12, 128, 128, '_')):
            bits = generator.preflight(self.words, *policy)['bits']
            for fmt in ('readable', 'compact'):
                self.assertEqual(generator.truncation_bits(self.words, *policy, 128, fmt), bits)

    def test_compact_keeps_more_and_larger_limits_keep_more(self):
        for policy in ((12, 32, 64, DEFAULT), (12, 48, 80, '-')):
            previous = (-1, -1)
            for limit in (1, 4, 8, 9, 13, 17, 24, 33, 49):
                readable = generator.truncation_bits(self.words, *policy, limit, 'readable')
                compact = generator.truncation_bits(self.words, *policy, limit, 'compact')
                self.assertLessEqual(readable, compact, (policy, limit))
                self.assertGreaterEqual(readable, previous[0])
                self.assertGreaterEqual(compact, previous[1])
                previous = (readable, compact)

    def test_bad_limit_or_format_is_a_value_error(self):
        for limit in (0, 129, -1, 8.0, True, '8', None):
            with self.assertRaises(ValueError) as caught:
                generator.truncation_bits(self.words, 12, 32, 64, DEFAULT, limit, 'readable')
            self.assertNotIsInstance(caught.exception, generator.PolicyError)
        for fmt in ('Readable', '', None, 'both', ['readable']):
            with self.assertRaises(ValueError) as caught:
                generator.truncation_bits(self.words, 12, 32, 64, DEFAULT, 16, fmt)
            self.assertNotIsInstance(caught.exception, generator.PolicyError)

    def test_bad_policy_is_a_policy_error(self):
        with self.assertRaises(generator.PolicyError) as caught:
            generator.truncation_bits(self.words, 12, 14, 64, DEFAULT, 8, 'compact')
        self.assertEqual(caught.exception.code, 'POLICY_UNSUPPORTED')
        with self.assertRaises(generator.PolicyError) as caught:
            generator.truncation_bits(self.words, 12, 32, 64, 'a', 8, 'compact')
        self.assertEqual(caught.exception.code, 'SYMBOLS_INVALID')

    def test_no_random_source(self):
        def forbidden(*_args, **_kwargs):
            raise AssertionError('the truncation analysis called the random source')

        with mock.patch.object(generator.secrets, 'token_bytes', forbidden), \
                mock.patch.object(generator, '_randbelow', forbidden):
            generator.truncation_bits(self.words, 12, 128, 128, DEFAULT, 20, 'readable')
            generator._shared_prefix_count(['a', 'ba'], 2, 1, 1, 9, '.', 3, 'compact')
            code, out, _ = run_main(['--truncation'])
        self.assertEqual((code, out), (0, DEFAULT_TABLE))

    def test_fixture_matches_python(self):
        data = python_fixture(self.words)
        if os.environ.get('UPDATE_TRUNCATION') == '1':
            FIXTURE.write_text(json.dumps(data, separators=(',', ':')) + '\n')
        self.assertEqual(json.loads(FIXTURE.read_text()), data)
        for policy in data['real']:
            key = (policy['minimum'], policy['maximum'], policy['entropy'], policy['symbols'])
            if key in KNOWN:
                self.assertEqual(policy['rows'], KNOWN[key])
        for case in data['tiny']:
            self.assertLessEqual(before_rules(case['words'], case['count'], case['digits'],
                                              case['symbols']), MAX_BEFORE_RULES)
            self.assertFalse(ambiguous(case['words'], case['symbols']))
            for limit, fmt, shared in case['rows']:
                self.assertEqual(generator._shared_prefix_count(*case_args(case), limit, fmt),
                                 shared)
        self.assertGreaterEqual(len(data['tiny']), 6)
        self.assertTrue(any('-' in case['symbols'] for case in data['tiny']))
        self.assertTrue(any('-' in word for case in data['tiny'] for word in case['words']))


class DocumentationTests(unittest.TestCase):
    def test_eight_character_example_names_its_policies(self):
        words = generator.load_words()
        examples = [generator.truncation_bits(words, 12, maximum, floor, DEFAULT, 8, fmt)
                    for maximum, floor in ((32, 64), (128, 128))
                    for fmt in ('readable', 'compact')]
        self.assertEqual((min(examples), max(examples)), (11, 16))
        # This policy is a counterexample to an unqualified 11-to-16-bit claim.
        for fmt in ('readable', 'compact'):
            self.assertGreater(generator.truncation_bits(words, 12, 48, 80, DEFAULT, 8, fmt), 16)
        for name in ('README.md', 'SECURITY.md'):
            paragraphs = (ROOT / name).read_text().split('\n\n')
            example = next(text for text in paragraphs if '11 to 16' in text)
            with self.subTest(document=name):
                self.assertIn('default symbols', example)
                self.assertIn('default policy', example)
                self.assertIn('High-security preset', example)


class CommandLineTests(unittest.TestCase):
    def test_default_table(self):
        self.assertEqual(run_main(['--truncation']), (0, DEFAULT_TABLE, ''))

    def test_options_are_used_and_count_and_capitalize_are_ignored(self):
        code, out, err = run_main(['--truncation', '--max', '128', '--entropy', '128',
                                   '--symbols', '_', '--count', '0', '--capitalize'])
        lines = out.splitlines()
        self.assertEqual((code, err), (0, ''))
        self.assertEqual(lines[0], 'scheme: 10 words, 2 digits, 135 bits')
        self.assertEqual(lines[1], 'limit readable compact')
        self.assertEqual(len(lines), 2 + len(LIMITS))
        self.assertEqual(lines[-1], '72 88 94')

    def test_error_path(self):
        code, out, err = run_main(['--truncation', '--max', '14'])
        self.assertEqual((code, out), (1, ''))
        self.assertIn('POLICY_UNSUPPORTED', err)
        code, out, err = run_main(['--truncation', '--min', '0'])
        self.assertEqual((code, out), (1, ''))
        self.assertIn('invalid policy bounds', err)


if __name__ == '__main__':
    unittest.main()
