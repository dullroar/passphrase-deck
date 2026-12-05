// Acceptance checks of plan adversarial-review-changes (browser core and page).
//
// Usage: node check.mjs <step number>
//
// It runs the checks of the given step and of every earlier step. The plan owns
// this file. A step must not change it. It prints no generated passphrase.
// Exit code 0 means that all checks passed.
import http from 'node:http';
import { existsSync, readFileSync } from 'node:fs';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const known = JSON.parse(readFileSync(path.join(here, 'known-answers.json'), 'utf8'));
const DEFAULT = '.,#$_!?';

function findRoot() {
  let folder = here;
  for (;;) {
    if (existsSync(path.join(folder, 'web', 'core.js')) && existsSync(path.join(folder, 'python', 'passphrase.py'))) {
      return folder;
    }
    const parent = path.dirname(folder);
    if (parent === folder) throw new Error('check.mjs: cannot find the repository root');
    folder = parent;
  }
}

const root = findRoot();
const passed = [];

class Failure extends Error {}

function need(condition, message) {
  if (!condition) throw new Failure(message);
}

const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const core = await import(pathToFileURL(path.join(root, 'web', 'core.js')).href);
const words = core.parseWordlist(readFileSync(path.join(root, 'web', 'eff_large_wordlist.txt'), 'ascii'));
const policyOf = (row) => ({
  minimum: row.minimum, maximum: row.maximum, entropy: row.entropy, symbols: row.symbols,
});
const labelOf = (row) => `${row.minimum}-${row.maximum}, ${row.entropy} bits, ${row.symbols.length} symbols`;
const rowsFor = (minimum, maximum, entropy, symbols) => known.truncation_real.find((p) =>
  p.minimum === minimum && p.maximum === maximum && p.entropy === entropy && p.symbols === symbols).rows;

// Count the calls of the random source while a function runs.
function randomCalls(run) {
  let calls = 0;
  Object.defineProperty(globalThis.crypto, 'getRandomValues', {
    configurable: true,
    value: () => { calls += 1; throw new Error('random source called'); },
  });
  try {
    run();
  } finally {
    delete globalThis.crypto.getRandomValues;
  }
  return calls;
}

// ---------------------------------------------------------------------------
// Step 01: four schemes, and the scheme with the most outputs wins.

function step01() {
  need(same(core.SCHEMES, known.schemes), 'web/core.js: SCHEMES must be [4, 6], [6, 2], [8, 2], [10, 2] in this order');
  need(typeof core.selectScheme === 'function', 'web/core.js: the export selectScheme is missing');

  for (const c of known.selection_tiny) {
    const got = core.selectScheme(c.words, c.schemes, c.minimum, c.maximum, BigInt(c.threshold), c.symbol_count);
    if (c.expect === null) {
      need(got === null, `web/core.js: selectScheme must return null for ${JSON.stringify(c)}`);
    } else {
      need(got !== null && got.count === c.expect.count && got.digits === c.expect.digits &&
        String(got.outputs) === c.expect.outputs && typeof got.suffix === 'function',
      `web/core.js: selectScheme gives the wrong scheme for ${JSON.stringify(c)}`);
    }
  }

  const calls = randomCalls(() => {
    for (const row of known.selection_real) {
      const p = policyOf(row);
      const flight = core.preflight(words, p);
      if (row.state === 'valid') {
        const got = core.selectPolicy(words, p.minimum, p.maximum, p.entropy, p.symbols);
        need(got.count === row.count && got.digits === row.digits && String(got.outputs) === row.outputs,
          `web/core.js: selectPolicy is wrong for ${labelOf(row)}`);
        need(flight.state === 'valid' && flight.count === row.count && flight.digits === row.digits &&
          flight.bits === row.bits, `web/core.js: preflight is wrong for ${labelOf(row)}`);
      } else {
        let code = '';
        try { core.selectPolicy(words, p.minimum, p.maximum, p.entropy, p.symbols); } catch (e) { code = e.code; }
        need(code === 'POLICY_UNSUPPORTED', `web/core.js: selectPolicy must reject ${labelOf(row)}`);
        need(flight.state === 'unsupported' && flight.code === 'POLICY_UNSUPPORTED' &&
          typeof flight.message === 'string' && flight.message.length > 0,
        `web/core.js: preflight must report unsupported for ${labelOf(row)}`);
      }
    }
  });
  need(calls === 0, 'web/core.js: the policy check called the random source');

  // The rank mapping did not change. The frozen public fixture proves it.
  const exhaustive = JSON.parse(readFileSync(path.join(root, 'tests/fixtures/exhaustive.json'), 'utf8'));
  for (const c of exhaustive.cases) {
    const suffix = core.completions(c.words, c.word_count, c.digits, c.minimum, c.maximum);
    const total = suffix(c.word_count, 0) * 10n ** BigInt(c.digits) *
      BigInt(c.symbols.length) ** BigInt(c.word_count - 1);
    need(Number(total) === c.total && c.outputs.length === c.total, 'web/core.js: an exhaustive fixture total changed');
    for (let rank = 0; rank < c.total; rank += 1) {
      const out = core.unrank(c.words, c.word_count, c.digits, BigInt(rank), suffix, false, c.symbols);
      need(out.readable === c.outputs[rank][0] && out.compact === c.outputs[rank][1],
        'web/core.js: the rank mapping changed');
    }
  }
  passed.push('01 scheme selection (browser core)');
}

// ---------------------------------------------------------------------------
// Step 04: the truncation analysis in the browser core.

function step04() {
  need(same(core.TRUNCATION_LIMITS, known.truncation_limits),
    `web/core.js: TRUNCATION_LIMITS must be ${JSON.stringify(known.truncation_limits)}`);
  need(typeof core.sharedPrefixCount === 'function' && typeof core.truncationBits === 'function',
    'web/core.js: the exports sharedPrefixCount and truncationBits are needed');

  for (const c of known.truncation_tiny) {
    for (const [limit, format, shared] of c.rows) {
      const got = core.sharedPrefixCount(c.words, c.count, c.digits, c.minimum, c.maximum, c.symbols, limit, format);
      need(typeof got === 'bigint' && got === BigInt(shared),
        `web/core.js: sharedPrefixCount is wrong for ${JSON.stringify(c.words)}, limit ${limit}, ${format}`);
    }
  }

  const amb = known.ambiguous_prefix;
  for (const format of ['readable', 'compact']) {
    let refused = false;
    try {
      core.sharedPrefixCount(amb.words, amb.count, amb.digits, amb.minimum, amb.maximum, amb.refuse_symbols, 5, format);
    } catch (e) {
      refused = !(e instanceof core.PolicyError);
    }
    need(refused, 'web/core.js: sharedPrefixCount must refuse an ambiguous prefix parse with a plain Error');
  }
  for (const [limit, format, shared] of amb.accept_rows) {
    need(core.sharedPrefixCount(amb.words, amb.count, amb.digits, amb.minimum, amb.maximum,
      amb.accept_symbols, limit, format) === BigInt(shared),
    'web/core.js: without a hyphen symbol the ambiguous list must still give the exact count');
  }

  const started = performance.now();
  const calls = randomCalls(() => {
    for (const policy of known.truncation_real) {
      const p = policyOf(policy);
      for (const [limit, readable, compact] of policy.rows) {
        need(core.truncationBits(words, p, limit, 'readable') === readable &&
          core.truncationBits(words, p, limit, 'compact') === compact,
        `web/core.js: truncationBits is wrong for ${labelOf(policy)}, limit ${limit}`);
      }
    }
    const all = { minimum: 12, maximum: 32, entropy: 64, symbols: DEFAULT };
    need(core.truncationBits(words, all, 128, 'readable') === core.preflight(words, all).bits,
      'web/core.js: a limit above the longest output must keep all bits');
    for (const limit of [0, 129, -1, 8.5, '8', null, undefined, NaN]) {
      let threw = false;
      try { core.truncationBits(words, all, limit, 'readable'); } catch (e) { threw = !(e instanceof core.PolicyError); }
      need(threw, `web/core.js: truncationBits must reject the limit ${String(limit)} with a plain Error`);
    }
    for (const format of ['Readable', '', null, 'both']) {
      let threw = false;
      try { core.truncationBits(words, all, 16, format); } catch (e) { threw = !(e instanceof core.PolicyError); }
      need(threw, `web/core.js: truncationBits must reject the format ${String(format)} with a plain Error`);
    }
    let code = '';
    try { core.truncationBits(words, { ...all, maximum: 14 }, 8, 'compact'); } catch (e) { code = e.code; }
    need(code === 'POLICY_UNSUPPORTED', 'web/core.js: truncationBits must reject an unsupported policy');
  });
  need(calls === 0, 'web/core.js: the truncation analysis called the random source');
  need(performance.now() - started < 20000,
    'web/core.js: the truncation analysis is too slow. Build the prefix table once for each word list.');

  // The shared fixture gives the same values as Python.
  const fixture = JSON.parse(readFileSync(path.join(root, 'tests/fixtures/truncation.json'), 'utf8'));
  for (const policy of fixture.real) {
    for (const [limit, readable, compact] of policy.rows) {
      need(core.truncationBits(words, policyOf(policy), limit, 'readable') === readable &&
        core.truncationBits(words, policyOf(policy), limit, 'compact') === compact,
      'web/core.js: truncationBits differs from tests/fixtures/truncation.json (real)');
    }
  }
  for (const c of fixture.tiny) {
    for (const [limit, format, shared] of c.rows) {
      need(core.sharedPrefixCount(c.words, c.count, c.digits, c.minimum, c.maximum, c.symbols, limit, format) ===
        BigInt(shared), 'web/core.js: sharedPrefixCount differs from tests/fixtures/truncation.json (tiny)');
    }
  }
  passed.push('04 truncation analysis (browser core)');
}

// ---------------------------------------------------------------------------
// The page checks use Chromium from the pinned test tools in tests/browser.

async function withPage(run) {
  const require = createRequire(path.join(root, 'tests', 'browser', 'package.json'));
  const { chromium } = require('@playwright/test');
  const web = path.join(root, 'web');
  const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.txt': 'text/plain' };
  const server = http.createServer(async (req, res) => {
    const url = new URL(req.url, 'http://localhost');
    const name = url.pathname === '/' ? 'index.html' : decodeURIComponent(url.pathname.slice(1));
    const file = path.resolve(web, name);
    if (!file.startsWith(web + path.sep)) { res.writeHead(403).end(); return; }
    try {
      const body = await readFile(file);
      res.writeHead(200, { 'content-type': types[path.extname(file)] || 'application/octet-stream' });
      res.end(body);
    } catch {
      res.writeHead(404).end();
    }
  });
  await new Promise((resolve) => { server.listen(0, '127.0.0.1', resolve); });
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(10000);
    await page.addInitScript(() => {
      window.__draws = 0;
      const original = crypto.getRandomValues.bind(crypto);
      crypto.getRandomValues = (array) => { window.__draws += 1; return original(array); };
    });
    await page.goto(`http://127.0.0.1:${server.address().port}/`);
    try {
      await page.waitForFunction(() => !document.getElementById('deal').disabled);
    } catch {
      need(false, 'page: the page did not start (Deal stayed off)');
    }
    await run(page);
  } finally {
    await browser.close();
    server.close();
  }
}

const draws = (page) => page.evaluate(() => window.__draws);
const statusText = (page) => page.locator('#policy-status').textContent();

async function waitForStatus(page, part) {
  try {
    await page.waitForFunction((want) => document.getElementById('policy-status').textContent.includes(want), part);
  } catch {
    need(false, `page: the policy status did not show "${part}"`);
  }
}

async function isCleared(page) {
  return page.evaluate(() => ['readable', 'compact'].every((name) =>
    document.getElementById(`${name}-value`).textContent === 'Hidden' &&
    document.getElementById(`${name}-reveal`).disabled && document.getElementById(`${name}-copy`).disabled));
}

// Step 02: the high-security preset.
async function step02() {
  await withPage(async (page) => {
    const button = page.locator('#preset-high');
    need(await button.count() === 1 && await button.evaluate((el) => el.tagName === 'BUTTON' && el.type === 'button'),
      'page: the button with id "preset-high" is missing');
    need(/High-security preset/.test(await button.textContent()), 'page: the button text must contain "High-security preset"');
    need(await page.locator('#preset').count() === 1, 'page: the restrictive-site preset must stay');

    await page.locator('#readable-reveal').click();
    need(await page.locator('#readable-value').textContent() !== 'Hidden', 'page: reveal must show the value');
    const before = await draws(page);
    await button.click();
    need(await isCleared(page), 'page: the preset must clear the old passphrase and must not deal a new one');
    need(await draws(page) === before, 'page: the preset must not read the random source');
    need(await page.locator('#maximum').inputValue() === '128' && await page.locator('#entropy').inputValue() === '128',
      'page: the preset must set the maximum length to 128 and the entropy floor to 128');
    need(await page.locator('#minimum').inputValue() === '12' && await page.locator('#symbols').inputValue() === DEFAULT &&
      !(await page.locator('#capitalize').isChecked()), 'page: the preset must change only the maximum and the floor');
    await waitForStatus(page, '161 bits');
    const status = await statusText(page);
    need(status.includes('Policy valid') && status.includes('10 words, 2 digits'),
      'page: after the preset the status must say "Policy valid" and "10 words, 2 digits"');
    need(!(await page.locator('#deal').isDisabled()), 'page: Deal must be on after the preset');

    await page.locator('#deal').click();
    await page.locator('#compact-reveal').click();
    await page.locator('#readable-reveal').click();
    const shape = await page.evaluate(() => {
      const compact = document.getElementById('compact-value').textContent;
      const readable = document.getElementById('readable-value').textContent;
      return /^([a-z-]+[.,#$_!?]){9}[a-z-]+\d{2}$/.test(compact) && compact === readable.replaceAll(' ', '') &&
        compact.length >= 12 && readable.length <= 128;
    });
    need(shape, 'page: a deal after the preset must give ten words, nine symbols and two digits within the length range');

    await page.locator('#symbols').fill('_');
    await waitForStatus(page, '135 bits');
    need((await statusText(page)).includes('10 words, 2 digits'), 'page: one symbol with the preset must still give ten words');
    need(await isCleared(page), 'page: a setting change must clear the passphrase');
  });
  passed.push('02 high-security preset (page)');
}

// Step 05: the truncation table in the page.
async function step05() {
  await withPage(async (page) => {
    const tableRows = () => page.evaluate(() => Array.from(
      document.querySelectorAll('#truncation-table tbody tr'), (row) => [
        Number(row.dataset.limit),
        Number(row.querySelector('td[data-format="readable"]').textContent),
        Number(row.querySelector('td[data-format="compact"]').textContent),
        row.cells.length,
        row.cells[0].textContent.trim(),
      ]));
    const shown = () => page.evaluate(() => {
      const box = document.getElementById('truncation');
      return box !== null && box.tagName === 'DETAILS' && !box.hidden;
    });
    const expectRows = async (rows, what) => {
      try {
        await page.waitForFunction((n) => document.querySelectorAll('#truncation-table tbody tr').length === n, rows.length);
      } catch {
        need(false, `page: the truncation table needs ${rows.length} rows for ${what}`);
      }
      const got = await tableRows();
      need(same(got.map((r) => r.slice(0, 3)), rows) && got.every((r) => r[3] === 3 && r[4] === String(r[0])),
        `page: the truncation table is wrong for ${what}`);
    };

    need(await page.locator('details#truncation').count() === 1 && await page.locator('#truncation > summary').count() === 1,
      'page: the block <details id="truncation"> with a <summary> is missing');
    need(await page.locator('#truncation table#truncation-table thead th').count() === 3,
      'page: the table with id "truncation-table" needs three header cells');
    need(await shown(), 'page: the truncation block must show for a valid policy');
    const before = await draws(page);

    // Default settings: only the limits below the maximum length of 32.
    await expectRows(rowsFor(12, 32, 64, DEFAULT).filter((row) => row[0] < 32), 'the default settings');
    // Unsupported, then malformed: no rows, block hidden.
    await page.locator('#maximum').fill('14');
    await waitForStatus(page, 'Policy unsupported');
    await expectRows([], 'an unsupported policy');
    need(!(await shown()), 'page: the truncation block must hide for an unsupported policy');
    await page.locator('#maximum').fill('32');
    await page.locator('#entropy').fill('40');
    await waitForStatus(page, 'Policy malformed');
    await expectRows([], 'a malformed policy');
    need(!(await shown()), 'page: the truncation block must hide for a malformed policy');
    await page.locator('#entropy').fill('64');
    await waitForStatus(page, 'Policy valid');
    await expectRows(rowsFor(12, 32, 64, DEFAULT).filter((row) => row[0] < 32), 'the default settings, again');
    // The high-security preset: all limits.
    await page.locator('#preset-high').click();
    await waitForStatus(page, '161 bits');
    await expectRows(rowsFor(12, 128, 128, DEFAULT), 'the high-security preset');
    need(await shown(), 'page: the truncation block must show after the preset');
    await page.locator('#symbols').fill('_');
    await waitForStatus(page, '135 bits');
    await expectRows(rowsFor(12, 128, 128, '_'), 'the high-security preset with one symbol');
    // A maximum of 48 with the default symbols.
    await page.locator('#symbols-reset').click();
    await page.locator('#maximum').fill('48');
    await page.locator('#entropy').fill('80');
    await waitForStatus(page, '105 bits');
    await expectRows(rowsFor(12, 48, 80, DEFAULT).filter((row) => row[0] < 48), 'a maximum of 48');

    need(await draws(page) === before, 'page: the truncation table must not read the random source');
    need(await isCleared(page), 'page: setting changes must leave no passphrase');

    // The keyboard order from Deal to the first Reveal button stays. A deal turns the Reveal button on.
    await page.locator('#deal').click();
    await page.waitForFunction(() => !document.getElementById('readable-reveal').disabled);
    await page.locator('#deal').focus();
    await page.keyboard.press('Tab');
    need(await page.evaluate(() => document.activeElement.id) === 'readable-reveal',
      'page: Tab from Deal must go to "Reveal readable". Put the truncation block after the results.');
  });
  passed.push('05 truncation table (page)');
}

const steps = [step01, step02, null, step04, step05, null, null];

const wanted = process.argv[2] || '';
if (!/^0[1-7]$/.test(wanted)) {
  console.log('Usage: node check.mjs <step number 01 to 07>');
  process.exit(2);
}
let failure = null;
try {
  for (const check of steps.slice(0, Number(wanted))) {
    if (check) await check();
  }
} catch (error) {
  failure = error;
}
for (const line of passed) console.log(`ok   ${line}`);
if (failure) {
  // A Failure message is written by this file and holds no passphrase. Other errors show the name only.
  console.log(`FAIL ${failure instanceof Failure ? failure.message : `${failure.name}: unexpected error in a check`}`);
  process.exit(1);
}
