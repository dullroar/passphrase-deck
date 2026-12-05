// Truncation analysis tests. See "Silent truncation" in SPEC.md.
// The brute-force reference shares no code with web/core.js.
// The tests use public fixtures and tiny public word lists. No test prints a value.
import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  DEFAULT_SYMBOLS, PolicyError, TRUNCATION_LIMITS, parseWordlist, preflight,
  sharedPrefixCount, truncationBits,
} from '../../web/core.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const repo = path.resolve(here, '../..');
const words = parseWordlist(readFileSync(path.join(repo, 'web/eff_large_wordlist.txt'), 'ascii'));
const fixture = JSON.parse(readFileSync(path.join(repo, 'tests/fixtures/truncation.json'), 'utf8'));
const policyOf = ({ minimum, maximum, entropy, symbols }) => ({ minimum, maximum, entropy, symbols });

// Every ordered selection of `size` items from `items`.
function* product(items, size) {
  if (size === 0) { yield []; return; }
  for (const head of items) {
    for (const tail of product(items, size - 1)) yield [head, ...tail];
  }
}

// Build every valid output of the scheme in the format. Each output is one
// choice of words, symbols and digits.
function allOutputs(list, count, digits, minimum, maximum, symbols, format) {
  const out = [];
  for (const chosen of product(list, count)) {
    for (const gaps of product(symbols.split(''), count - 1)) {
      for (let number = 0; number < 10 ** digits; number += 1) {
        let readable = '';
        for (let i = 0; i < count - 1; i += 1) readable += `${chosen[i]}${gaps[i]} `;
        readable += chosen[count - 1] + String(number).padStart(digits, '0');
        const compact = readable.replaceAll(' ', '');
        if (minimum <= compact.length && readable.length <= maximum) {
          out.push(format === 'readable' ? readable : compact);
        }
      }
    }
  }
  return out;
}

// Cut every output to `limit` characters. Return the size of the largest group.
function bruteForceShared(list, count, digits, minimum, maximum, symbols, limit, format) {
  const groups = new Map();
  for (const value of allOutputs(list, count, digits, minimum, maximum, symbols, format)) {
    const cut = value.slice(0, limit);
    groups.set(cut, (groups.get(cut) || 0) + 1);
  }
  let best = 0;
  for (const size of groups.values()) best = Math.max(best, size);
  return BigInt(best);
}

// The longest output of a tiny case, in characters.
function longestOutput(c) {
  return Math.max(0, ...allOutputs(c.words, c.count, c.digits, c.minimum, c.maximum, c.symbols, 'readable')
    .map((value) => value.length));
}

const ownTiny = [
  { words: ['ab', 'abc', 'b', 'ba'], count: 2, digits: 1, minimum: 1, maximum: 12, symbols: '.#' },
  { words: ['a', 'bb', 'ccc'], count: 3, digits: 1, minimum: 4, maximum: 14, symbols: '_' },
  { words: ['ab', 'ac', 'b', 'bca'], count: 2, digits: 2, minimum: 6, maximum: 10, symbols: '!' },
  { words: ['x-y', 'xy', 'y'], count: 2, digits: 1, minimum: 1, maximum: 12, symbols: '.-' },
  { words: ['ab', 'b'], count: 1, digits: 3, minimum: 2, maximum: 6, symbols: '#' },
];

test('the limits are the documented limits', () => {
  expect(TRUNCATION_LIMITS).toEqual([8, 10, 12, 16, 20, 32, 64, 72]);
  expect(fixture.limits).toEqual(TRUNCATION_LIMITS);
});

test('every real row of the shared fixture gives the same value as Python', () => {
  let rows = 0;
  for (const policy of fixture.real) {
    for (const [limit, readable, compact] of policy.rows) {
      expect(truncationBits(words, policyOf(policy), limit, 'readable')).toBe(readable);
      expect(truncationBits(words, policyOf(policy), limit, 'compact')).toBe(compact);
      rows += 1;
    }
  }
  expect(rows > 0).toBe(true);
});

test('every tiny row of the shared fixture gives the same value as Python', () => {
  let rows = 0;
  for (const c of fixture.tiny) {
    for (const [limit, format, shared] of c.rows) {
      const got = sharedPrefixCount(c.words, c.count, c.digits, c.minimum, c.maximum, c.symbols, limit, format);
      expect(typeof got).toBe('bigint');
      expect(got).toBe(BigInt(shared));
      rows += 1;
    }
  }
  expect(rows > 0).toBe(true);
});

test('the method agrees with a brute-force enumeration on tiny lists', () => {
  const cases = [...fixture.tiny, ...ownTiny];
  for (const c of cases) {
    const top = longestOutput(c) + 2;
    for (const format of ['readable', 'compact']) {
      for (let limit = 1; limit <= top; limit += 1) {
        const want = bruteForceShared(c.words, c.count, c.digits, c.minimum, c.maximum, c.symbols, limit, format);
        expect(sharedPrefixCount(c.words, c.count, c.digits, c.minimum, c.maximum, c.symbols, limit, format))
          .toBe(want);
      }
    }
  }
});

test('an ambiguous prefix parse is refused only with a hyphen symbol', () => {
  const list = ['a', 'a-b', 'b'];
  for (const format of ['readable', 'compact']) {
    for (const symbols of ['-', '.-']) {
      let error = null;
      try { sharedPrefixCount(list, 2, 1, 1, 12, symbols, 5, format); } catch (e) { error = e; }
      expect(error instanceof Error && !(error instanceof PolicyError)).toBe(true);
      expect(error.message).toBe('truncation analysis needs an unambiguous prefix parse');
    }
    for (const symbols of ['.', '#.']) {
      for (let limit = 1; limit <= 12; limit += 1) {
        expect(sharedPrefixCount(list, 2, 1, 1, 12, symbols, limit, format))
          .toBe(bruteForceShared(list, 2, 1, 1, 12, symbols, limit, format));
      }
    }
  }
});

test('the real list has an unambiguous prefix parse with a hyphen symbol', () => {
  expect(sharedPrefixCount(words, 4, 6, 12, 32, '-', 16, 'readable') > 0n).toBe(true);
});

test('a bad limit or format throws an error that is not a PolicyError', () => {
  const policy = { minimum: 12, maximum: 32, entropy: 64, symbols: DEFAULT_SYMBOLS };
  const isPlain = (call) => {
    try { call(); } catch (e) { return e instanceof Error && !(e instanceof PolicyError); }
    return false;
  };
  for (const limit of [0, 129, -1, 8.5, '8', null, undefined, NaN, true, 8n]) {
    expect(isPlain(() => truncationBits(words, policy, limit, 'readable'))).toBe(true);
    expect(isPlain(() => sharedPrefixCount(words, 4, 6, 12, 32, DEFAULT_SYMBOLS, limit, 'readable'))).toBe(true);
  }
  for (const format of ['Readable', '', null, undefined, 'both', 1]) {
    expect(isPlain(() => truncationBits(words, policy, 16, format))).toBe(true);
    expect(isPlain(() => sharedPrefixCount(words, 4, 6, 12, 32, DEFAULT_SYMBOLS, 16, format))).toBe(true);
  }
});

test('a bad policy or symbol set throws PolicyError', () => {
  const codeOf = (policy) => {
    try { truncationBits(words, policy, 16, 'compact'); } catch (e) { return e instanceof PolicyError ? e.code : ''; }
    return 'none';
  };
  expect(codeOf({ minimum: 12, maximum: 14, entropy: 64 })).toBe('POLICY_UNSUPPORTED');
  expect(codeOf({ minimum: 12, maximum: 129, entropy: 64 })).toBe('POLICY_INVALID');
  expect(codeOf({ minimum: 12, maximum: 32, entropy: 64, symbols: 'a' })).toBe('SYMBOLS_INVALID');
});

test('limit 128 keeps all bits, compact keeps at least as much, a larger limit never keeps less', () => {
  const policies = [
    { minimum: 12, maximum: 32, entropy: 64, symbols: DEFAULT_SYMBOLS },
    { minimum: 12, maximum: 48, entropy: 80, symbols: DEFAULT_SYMBOLS },
    { minimum: 12, maximum: 128, entropy: 128, symbols: '.-' },
  ];
  for (const policy of policies) {
    const full = preflight(words, policy).bits;
    expect(truncationBits(words, policy, 128, 'readable')).toBe(full);
    expect(truncationBits(words, policy, 128, 'compact')).toBe(full);
    let previous = { readable: -1, compact: -1 };
    for (let limit = 1; limit <= 128; limit += 1) {
      const readable = truncationBits(words, policy, limit, 'readable');
      const compact = truncationBits(words, policy, limit, 'compact');
      expect(compact >= readable).toBe(true);
      expect(readable >= previous.readable && compact >= previous.compact).toBe(true);
      expect(compact <= full).toBe(true);
      previous = { readable, compact };
    }
  }
});

test('the truncation analysis does not call the random source', () => {
  const original = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(globalThis.crypto), 'getRandomValues');
  let calls = 0;
  Object.defineProperty(globalThis.crypto, 'getRandomValues', {
    configurable: true,
    value: () => { calls += 1; throw new Error('random source called'); },
  });
  try {
    for (const policy of fixture.real) {
      for (const limit of TRUNCATION_LIMITS) {
        truncationBits(words, policyOf(policy), limit, 'readable');
        truncationBits(words, policyOf(policy), limit, 'compact');
      }
    }
    for (const c of fixture.tiny) {
      sharedPrefixCount(c.words, c.count, c.digits, c.minimum, c.maximum, c.symbols, 4, 'compact');
    }
  } finally {
    delete globalThis.crypto.getRandomValues;
  }
  expect(original !== undefined).toBe(true);
  expect(calls).toBe(0);
});
