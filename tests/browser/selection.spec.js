// Scheme selection tests. The scheme with the most outputs wins.
// The brute-force count shares no code with the counting code in web/core.js.
// The tests use tiny public word lists and controlled ranks. No test prints a value.
import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  DEFAULT_SYMBOLS, SCHEMES, parseWordlist, selectPolicy, selectScheme, unrank,
} from '../../web/core.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const repo = path.resolve(here, '../..');
const words = parseWordlist(readFileSync(path.join(repo, 'web/eff_large_wordlist.txt'), 'ascii'));
const SYMBOL_POOL = '.,#$_!?';

// Every ordered selection of `size` items from `items`.
function* product(items, size) {
  if (size === 0) { yield []; return; }
  for (const head of items) {
    for (const tail of product(items, size - 1)) yield [head, ...tail];
  }
}

// Enumerate every output and return the number of distinct valid outputs.
function bruteForce(list, count, digits, minimum, maximum, symbolCount) {
  const symbols = SYMBOL_POOL.slice(0, symbolCount).split('');
  const seen = new Set();
  for (const chosen of product(list, count)) {
    for (const gaps of product(symbols, count - 1)) {
      for (let number = 0; number < 10 ** digits; number += 1) {
        let readable = '';
        for (let i = 0; i < count - 1; i += 1) readable += `${chosen[i]}${gaps[i]} `;
        readable += chosen[count - 1] + String(number).padStart(digits, '0');
        const compact = readable.replaceAll(' ', '');
        if (minimum <= compact.length && readable.length <= maximum) seen.add(readable);
      }
    }
  }
  return BigInt(seen.size);
}

// The largest brute-force count. The earlier scheme wins a tie.
function bruteForceBest(list, schemes, minimum, maximum, symbolCount) {
  let best = null;
  for (const [count, digits] of schemes) {
    const outputs = bruteForce(list, count, digits, minimum, maximum, symbolCount);
    if (best === null || outputs > best.outputs) best = { count, digits, outputs };
  }
  return best;
}

const tinyCases = [
  [['ab', 'acb', 'b'], [[1, 2], [2, 1], [3, 1]], 3, 9, 2],
  [['a', 'bb', 'ccc', 'dddd'], [[2, 1], [1, 2], [3, 1]], 4, 10, 1],
  [['aa', 'b', 'cab'], [[3, 1], [2, 2], [1, 3]], 5, 12, 3],
  [['ba', 'c', 'dcb', 'ad'], [[4, 1], [2, 1], [3, 1]], 6, 14, 2],
  [['a', 'b'], [[1, 1], [2, 1], [4, 1]], 1, 20, 2],
];

test('tiny lists select the largest brute-force count', () => {
  for (const [list, schemes, minimum, maximum, symbolCount] of tinyCases) {
    const want = bruteForceBest(list, schemes, minimum, maximum, symbolCount);
    expect(want.outputs > 0n).toBe(true);
    const got = selectScheme(list, schemes, minimum, maximum, 1n, symbolCount);
    expect(got).not.toBeNull();
    expect({ count: got.count, digits: got.digits, outputs: got.outputs }).toEqual(want);
    expect(typeof got.suffix).toBe('function');
    expect(got.suffix(got.count, 0) * 10n ** BigInt(got.digits) *
      BigInt(symbolCount) ** BigInt(got.count - 1)).toBe(got.outputs);
  }
});

test('equal count selects the earlier scheme in both orders', () => {
  const list = ['aa', 'ab', 'ac', 'ad', 'ae', 'ba', 'bb', 'bc', 'bd', 'be'];
  const first = bruteForce(list, 1, 2, 1, 40, 1);
  expect(bruteForce(list, 2, 1, 1, 40, 1)).toBe(first);
  let got = selectScheme(list, [[1, 2], [2, 1]], 1, 40, 1n, 1);
  expect([got.count, got.digits, got.outputs]).toEqual([1, 2, first]);
  got = selectScheme(list, [[2, 1], [1, 2]], 1, 40, 1n, 1);
  expect([got.count, got.digits, got.outputs]).toEqual([2, 1, first]);
});

test('a threshold above the largest count gives null', () => {
  for (const [list, schemes, minimum, maximum, symbolCount] of tinyCases) {
    const best = bruteForceBest(list, schemes, minimum, maximum, symbolCount).outputs;
    expect(selectScheme(list, schemes, minimum, maximum, best, symbolCount)).not.toBeNull();
    expect(selectScheme(list, schemes, minimum, maximum, best + 1n, symbolCount)).toBeNull();
  }
  expect(selectScheme(['abc'], [[2, 1]], 1, 4, 1n, 1)).toBeNull();
});

test('real list: a larger maximum never gives fewer outputs', () => {
  let previous = 0n;
  for (let maximum = 12; maximum <= 128; maximum += 1) {
    const got = selectScheme(words, SCHEMES, 12, maximum, 1n, DEFAULT_SYMBOLS.length);
    const outputs = got ? got.outputs : 0n;
    expect(outputs >= previous).toBe(true);
    previous = outputs;
  }
});

test('real list: 12 to 128 characters with a floor of 128 bits selects ten words', () => {
  const { count, digits, outputs, suffix } = selectPolicy(words, 12, 128, 128);
  expect([count, digits]).toEqual([10, 2]);
  expect(outputs >= 1n << 128n).toBe(true);
  for (const rank of [0n, outputs / 2n, outputs - 1n]) {
    const o = unrank(words, count, digits, rank, suffix, false, DEFAULT_SYMBOLS);
    const parts = o.readable.split(' ');
    expect(parts.length).toBe(10);
    expect(parts.slice(0, -1).every((p) => DEFAULT_SYMBOLS.includes(p.at(-1)) &&
      /^[a-z-]+$/.test(p.slice(0, -1)))).toBe(true);
    expect(/^[a-z-]+[0-9]{2}$/.test(parts.at(-1))).toBe(true);
    expect(o.compact === o.readable.replaceAll(' ', '')).toBe(true);
    expect(o.compact.length >= 12 && o.compact.length <= 128).toBe(true);
    expect(o.readable.length >= 12 && o.readable.length <= 128).toBe(true);
  }
});
