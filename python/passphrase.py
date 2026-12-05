#!/usr/bin/env python3
"""Generate a passphrase pair using the policy in SPEC.md."""
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import itertools
from pathlib import Path
import re
import secrets
import string
import sys

WORDLIST = Path(__file__).resolve().parent.parent / 'data' / 'eff_large_wordlist.txt'
DIGEST = 'addd35536511597a02fa0a9ff1e5284677b8883b83e986e43f15a3db996b903e'
SCHEMES = ((4, 6), (6, 2), (8, 2), (10, 2))
DEFAULT_SYMBOLS = '.,#$_!?'
ALLOWED_SYMBOLS = frozenset(string.punctuation)
MAX_SYMBOLS = 32
TRUNCATION_LIMITS = (8, 10, 12, 16, 20, 32, 64, 72)


class PolicyError(ValueError):
    @property
    def code(self):
        """Return the error code. The bounds error has no prefix in its text."""
        head = str(self).split(':', 1)[0]
        return head if head in ('SYMBOLS_INVALID', 'POLICY_UNSUPPORTED') else 'POLICY_INVALID'


class RandomLimitError(RuntimeError):
    pass


def validate_symbols(symbols):
    """Return the symbols as a tuple. Reject the whole set on any bad symbol."""
    if not isinstance(symbols, str) or not 1 <= len(symbols) <= MAX_SYMBOLS:
        raise PolicyError(f'SYMBOLS_INVALID: use 1 to {MAX_SYMBOLS} symbols')
    seen = set()
    for position, char in enumerate(symbols, 1):
        if char not in ALLOWED_SYMBOLS:
            raise PolicyError(f'SYMBOLS_INVALID: symbol {position} (U+{ord(char):04X}) '
                              'is not an allowed punctuation character')
        if char in seen:
            raise PolicyError(f'SYMBOLS_INVALID: symbol {position} (U+{ord(char):04X}) '
                              'is repeated')
        seen.add(char)
    return tuple(symbols)


def load_words(path=WORDLIST):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError('wordlist verification failed')
    lines = raw.decode('ascii').splitlines(keepends=True)
    if len(lines) != 7776:
        raise ValueError('wordlist verification failed')
    words = []
    for line, code in zip(lines, itertools.product('123456', repeat=5)):
        match = re.fullmatch(r'([1-6]{5})\t([a-z-]+)\n', line)
        if not match or match.group(1) != ''.join(code):
            raise ValueError('wordlist verification failed')
        words.append(match.group(2))
    if len(set(words)) != 7776:
        raise ValueError('wordlist verification failed')
    return tuple(words)


def _completions(words, count, digits, minimum, maximum):
    lengths = Counter(map(len, words))

    @lru_cache(maxsize=None)
    def suffix(remaining, length):
        if not remaining:
            return int(minimum <= length + digits + count - 1 and
                       length + digits + 2 * (count - 1) <= maximum)
        return sum(quantity * suffix(remaining - 1, length + size)
                   for size, quantity in lengths.items())

    return suffix


def _select_scheme(words, schemes, minimum, maximum, threshold, symbol_count):
    """Return (count, digits, outputs, suffix) for the scheme with the most outputs.

    On an equal count, the earlier scheme wins. Return None when the largest
    count is below threshold.
    """
    best = None
    for count, digits in schemes:
        suffix = _completions(words, count, digits, minimum, maximum)
        outputs = suffix(count, 0) * 10 ** digits * symbol_count ** (count - 1)
        if best is None or outputs > best[2]:
            best = (count, digits, outputs, suffix)
    if best is None or best[2] < threshold:
        return None
    return best


def select_policy(words, minimum, maximum, entropy, symbols=DEFAULT_SYMBOLS):
    if (any(type(value) is not int for value in (minimum, maximum, entropy)) or
            not 1 <= minimum <= maximum <= 128 or not 64 <= entropy <= 128):
        raise PolicyError('invalid policy bounds')
    symbol_count = len(validate_symbols(symbols))
    selected = _select_scheme(words, SCHEMES, minimum, maximum, 1 << entropy, symbol_count)
    if selected is None:
        raise PolicyError('POLICY_UNSUPPORTED: increase maximum or lower entropy target')
    return selected


def preflight(words, minimum, maximum, entropy, symbols=DEFAULT_SYMBOLS):
    """Check the settings. Read no random source. Hold no secret.

    Return a dict. State "valid" has count, digits and bits (the exact whole
    bits of the output count). The other states have code and message.
    """
    try:
        count, digits, outputs, _ = select_policy(words, minimum, maximum, entropy, symbols)
    except PolicyError as exc:
        state = 'unsupported' if exc.code == 'POLICY_UNSUPPORTED' else 'malformed'
        return {'state': state, 'code': exc.code, 'message': str(exc)}
    return {'state': 'valid', 'count': count, 'digits': digits,
            'bits': outputs.bit_length() - 1}


def _check_truncation_args(symbols, limit, fmt):
    """Return the symbols as a tuple. Raise ValueError on a bad limit or format."""
    symbols = validate_symbols(symbols)
    if type(limit) is not int or not 1 <= limit <= 128:
        raise ValueError('truncation limit must be an integer from 1 to 128')
    if not isinstance(fmt, str) or fmt not in ('readable', 'compact'):
        raise ValueError("truncation format must be 'readable' or 'compact'")
    return symbols


def _prefix_profiles(words, j):
    """Return the distinct length profiles of the sets of words with equal first j characters.

    A profile is a tuple of (length, number of words) pairs.
    """
    groups = {}
    for word in words:
        if len(word) >= j:
            groups.setdefault(word[:j], Counter())[len(word)] += 1
    return {tuple(sorted(group.items())) for group in groups.values()}


def _shared_prefix_count(words, count, digits, minimum, maximum, symbols, limit, fmt):
    """Return M: the size of the largest group of valid outputs with equal first limit characters.

    See "Silent truncation" in SPEC.md. Read no random source. Hold no secret.
    """
    symbols = _check_truncation_args(symbols, limit, fmt)
    if '-' in symbols:
        known = set(words)
        if any(word[:i] in known for word in words for i, char in enumerate(word) if char == '-'):
            raise ValueError('truncation analysis needs an unambiguous prefix parse')
    suffix = _completions(words, count, digits, minimum, maximum)
    n = len(symbols)
    step = 2 if fmt == 'readable' else 1
    lengths = sorted(set(map(len, words)))
    longest = lengths[-1] if lengths else 0
    profiles = {}
    best = 0
    reach = {0}  # every total length of k words
    for k in range(count):
        tail = n ** (count - 1 - k) * 10 ** digits
        for t in reach:
            # 1. The cut is in word k + 1, after j of its characters.
            j = limit - t - k * step
            if 0 <= j <= longest:
                if j not in profiles:
                    profiles[j] = _prefix_profiles(words, j)
                for profile in profiles[j]:
                    shared = sum(quantity * suffix(count - k - 1, t + size)
                                 for size, quantity in profile)
                    best = max(best, shared * tail)
            # 2. Readable format: the cut is after the symbol of gap k, before its space.
            if step == 2 and k >= 1 and limit == t + (k - 1) * 2 + 1:
                best = max(best, suffix(count - k, t) * tail)
        reach = {t + size for t in reach for size in lengths}
    # 3. The cut is in the digits, or after the end.
    for t in reach:
        seen = limit - t - (count - 1) * step
        if seen >= 1 and suffix(0, t):
            best = max(best, 10 ** max(0, digits - seen))
    return best


def truncation_bits(words, minimum, maximum, entropy, symbols, limit, fmt):
    """Return the whole bits of min-entropy that stay after a cut to the first limit characters."""
    _check_truncation_args(symbols, limit, fmt)
    count, digits, outputs, _ = select_policy(words, minimum, maximum, entropy, symbols)
    shared = _shared_prefix_count(words, count, digits, minimum, maximum, symbols, limit, fmt)
    return (outputs // shared).bit_length() - 1


def _unrank(words, count, digits, rank, suffix, capitalize=False, symbols='_'):
    symbols = validate_symbols(symbols)
    quotient, digit_rank = divmod(rank, 10 ** digits)
    tuple_rank, symbol_rank = divmod(quotient, len(symbols) ** (count - 1))
    gaps = []
    for _ in range(count - 1):
        symbol_rank, index = divmod(symbol_rank, len(symbols))
        gaps.append(symbols[index])
    gaps.reverse()
    selected = []
    length = 0
    for remaining in range(count - 1, -1, -1):
        for word in words:
            weight = suffix(remaining, length + len(word))
            if tuple_rank < weight:
                selected.append(word)
                length += len(word)
                break
            tuple_rank -= weight
        else:
            raise ValueError('rank outside valid range')
    if tuple_rank:
        raise ValueError('rank outside valid range')
    if capitalize:
        selected = [word[0].upper() + word[1:] for word in selected]
    readable = ''.join(word + gap + ' ' for word, gap in zip(selected, gaps))
    readable += selected[-1] + str(digit_rank).zfill(digits)
    return readable, readable.replace(' ', '')


def _randbelow(n, draw):
    if type(n) is not int or n <= 0:
        raise ValueError('invalid random bound')
    size = max(1, (n.bit_length() + 7) // 8)
    source_range = 1 << (8 * size)
    limit = source_range - source_range % n
    for _ in range(128):
        raw = draw(size)
        if not isinstance(raw, bytes) or len(raw) != size:
            raise ValueError('random source failure')
        value = int.from_bytes(raw, 'big')
        if value < limit:
            return value % n
    raise RandomLimitError('RANDOM_LIMIT')


def generate(words, minimum=12, maximum=32, entropy=64, capitalize=False,
             symbols=DEFAULT_SYMBOLS):
    count, digits, outputs, suffix = select_policy(words, minimum, maximum, entropy, symbols)
    rank = _randbelow(outputs, secrets.token_bytes)
    return _unrank(words, count, digits, rank, suffix, capitalize, symbols)


def _print_truncation(args):
    """Print the truncation table for the policy options. Return the exit code."""
    try:
        words = load_words()
        policy = (args.minimum, args.maximum, args.entropy, args.symbols)
        count, digits, outputs, _ = select_policy(words, *policy)
        lines = [f'scheme: {count} words, {digits} digits, {outputs.bit_length() - 1} bits',
                 'limit readable compact']
        for limit in TRUNCATION_LIMITS:
            lines.append(f'{limit} {truncation_bits(words, *policy, limit, "readable")} '
                         f'{truncation_bits(words, *policy, limit, "compact")}')
    except (OSError, UnicodeError, ValueError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 1
    print('\n'.join(lines))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description='Generate a local passphrase in two formats.')
    parser.add_argument('--min', dest='minimum', type=int, default=12)
    parser.add_argument('--max', dest='maximum', type=int, default=32)
    parser.add_argument('--entropy', type=int, default=64)
    parser.add_argument('--capitalize', action='store_true',
                        help='capitalize the first letter of each word')
    parser.add_argument('--symbols', default=DEFAULT_SYMBOLS,
                        help='separator symbols, 1 to 32 distinct punctuation characters')
    parser.add_argument('--count', type=int, default=1, help='number of pairs (1–1000)')
    parser.add_argument('--truncation', action='store_true',
                        help='print the bits that stay after a cut to each limit; make no passphrase')
    args = parser.parse_args(argv)
    if args.truncation:
        return _print_truncation(args)
    if not 1 <= args.count <= 1000:
        parser.error('--count must be between 1 and 1000')
    try:
        words = load_words()
        select_policy(words, args.minimum, args.maximum, args.entropy, args.symbols)
        for _ in range(args.count):
            readable, compact = generate(words, args.minimum, args.maximum, args.entropy,
                                           args.capitalize, args.symbols)
            print(readable)
            print(compact)
    except (OSError, UnicodeError, ValueError, RandomLimitError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
