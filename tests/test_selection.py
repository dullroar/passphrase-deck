"""Scheme selection tests. The scheme with the most outputs wins.

The brute-force count shares no code with the counting code in
python/passphrase.py. The tests use tiny public word lists and controlled
ranks. No test prints a value.
"""
import importlib.util
import itertools
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('passphrase_selection', ROOT / 'python/passphrase.py')
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)

SYMBOL_POOL = '.,#$_!?'


def brute_force(words, count, digits, minimum, maximum, symbol_count):
    """Enumerate every output and return the number of distinct valid outputs."""
    symbols = SYMBOL_POOL[:symbol_count]
    seen = set()
    for chosen in itertools.product(words, repeat=count):
        for gaps in itertools.product(symbols, repeat=count - 1):
            for number in range(10 ** digits):
                readable = ''.join(word + gap + ' ' for word, gap in zip(chosen, gaps))
                readable += chosen[-1] + str(number).zfill(digits)
                compact = readable.replace(' ', '')
                if minimum <= len(compact) and len(readable) <= maximum:
                    seen.add(readable)
    return len(seen)


def brute_force_best(words, schemes, minimum, maximum, symbol_count):
    """Return (count, digits, outputs) of the largest count. The earlier scheme wins a tie."""
    best = None
    for count, digits in schemes:
        outputs = brute_force(words, count, digits, minimum, maximum, symbol_count)
        if best is None or outputs > best[2]:
            best = (count, digits, outputs)
    return best


TINY_CASES = (
    (('ab', 'acb', 'b'), ((1, 2), (2, 1), (3, 1)), 3, 9, 2),
    (('a', 'bb', 'ccc', 'dddd'), ((2, 1), (1, 2), (3, 1)), 4, 10, 1),
    (('aa', 'b', 'cab'), ((3, 1), (2, 2), (1, 3)), 5, 12, 3),
    (('ba', 'c', 'dcb', 'ad'), ((4, 1), (2, 1), (3, 1)), 6, 14, 2),
    (('a', 'b'), ((1, 1), (2, 1), (4, 1)), 1, 20, 2),
)


class SelectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.words = generator.load_words()

    def test_tiny_lists_select_the_largest_brute_force_count(self):
        for words, schemes, minimum, maximum, symbol_count in TINY_CASES:
            with self.subTest(words=words, schemes=schemes):
                want = brute_force_best(words, schemes, minimum, maximum, symbol_count)
                self.assertGreater(want[2], 0)
                got = generator._select_scheme(words, schemes, minimum, maximum, 1, symbol_count)
                self.assertIsNotNone(got)
                self.assertEqual(got[:3], want)
                self.assertTrue(callable(got[3]))
                # The returned suffix function belongs to the selected scheme.
                self.assertEqual(got[3](got[0], 0) * 10 ** got[1] *
                                 symbol_count ** (got[0] - 1), got[2])

    def test_equal_count_selects_the_earlier_scheme_in_both_orders(self):
        words = ('aa', 'ab', 'ac', 'ad', 'ae', 'ba', 'bb', 'bc', 'bd', 'be')
        first = brute_force(words, 1, 2, 1, 40, 1)
        second = brute_force(words, 2, 1, 1, 40, 1)
        self.assertEqual(first, second)
        got = generator._select_scheme(words, ((1, 2), (2, 1)), 1, 40, 1, 1)
        self.assertEqual(got[:3], (1, 2, first))
        got = generator._select_scheme(words, ((2, 1), (1, 2)), 1, 40, 1, 1)
        self.assertEqual(got[:3], (2, 1, first))

    def test_threshold_above_the_largest_count_gives_none(self):
        for words, schemes, minimum, maximum, symbol_count in TINY_CASES:
            with self.subTest(words=words, schemes=schemes):
                best = brute_force_best(words, schemes, minimum, maximum, symbol_count)[2]
                self.assertIsNotNone(generator._select_scheme(
                    words, schemes, minimum, maximum, best, symbol_count))
                self.assertIsNone(generator._select_scheme(
                    words, schemes, minimum, maximum, best + 1, symbol_count))
        # No scheme has an output.
        self.assertIsNone(generator._select_scheme(('abc',), ((2, 1),), 1, 4, 1, 1))

    def test_real_list_larger_maximum_never_gives_fewer_outputs(self):
        previous = 0
        symbol_count = len(generator.DEFAULT_SYMBOLS)
        for maximum in range(12, 129):
            got = generator._select_scheme(self.words, generator.SCHEMES, 12, maximum, 1,
                                           symbol_count)
            outputs = got[2] if got else 0
            self.assertGreaterEqual(outputs, previous, f'maximum {maximum}')
            previous = outputs

    def test_real_list_high_floor_selects_ten_words(self):
        count, digits, total, suffix = generator.select_policy(self.words, 12, 128, 128)
        self.assertEqual((count, digits), (10, 2))
        self.assertGreaterEqual(total, 1 << 128)
        symbols = generator.DEFAULT_SYMBOLS
        for rank in (0, total // 2, total - 1):
            readable, compact = generator._unrank(self.words, count, digits, rank, suffix,
                                                  False, symbols)
            parts = readable.split(' ')
            self.assertEqual(len(parts), 10)
            self.assertTrue(all(part[-1] in symbols for part in parts[:-1]))
            self.assertTrue(all(re.fullmatch(r'[a-z-]+', part[:-1]) for part in parts[:-1]))
            self.assertTrue(re.fullmatch(r'[a-z-]+[0-9]{2}', parts[-1]))
            self.assertEqual(compact, readable.replace(' ', ''))
            self.assertTrue(12 <= len(compact) <= 128)
            self.assertTrue(12 <= len(readable) <= 128)


if __name__ == '__main__':
    unittest.main()
