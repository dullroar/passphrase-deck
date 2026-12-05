// Truncation table tests for the page. The table comes from the settings only.
// It holds no secret. Assertions compare numbers and booleans only.
import { test, expect } from '@playwright/test';

// Each row is [limit, readable bits, compact bits].
const DEFAULT_ROWS = [[8, 15, 16], [10, 19, 21], [12, 24, 26], [16, 31, 37], [20, 41, 47]];
const HIGH_ROWS = [
  [8, 11, 11], [10, 15, 15], [12, 18, 19], [16, 23, 26],
  [20, 28, 31], [32, 47, 51], [64, 91, 100], [72, 104, 114],
];
const HIGH_ONE_SYMBOL_ROWS = [
  [8, 11, 11], [10, 12, 12], [12, 15, 17], [16, 20, 23],
  [20, 25, 25], [32, 38, 43], [64, 77, 84], [72, 88, 94],
];
const MAX_48_ROWS = [[8, 17, 20], [10, 21, 25], [12, 25, 30], [16, 34, 40], [20, 43, 50], [32, 69, 82]];

async function ready(page) {
  await page.goto('/');
  await expect(page.locator('#deal')).toBeEnabled();
}

function tableRows(page) {
  return page.evaluate(() => Array.from(document.querySelectorAll('#truncation-table tbody tr'), (row) => [
    Number(row.dataset.limit),
    Number(row.querySelector('td[data-format="readable"]').textContent),
    Number(row.querySelector('td[data-format="compact"]').textContent),
  ]));
}

async function expectRows(page, rows) {
  await expect(page.locator('#truncation-table tbody tr')).toHaveCount(rows.length);
  expect(await tableRows(page)).toEqual(rows);
}

test('the default settings show the limits below the maximum length', async ({ page }) => {
  await ready(page);
  await expect(page.locator('#truncation')).not.toHaveAttribute('hidden', /.*/);
  await expectRows(page, DEFAULT_ROWS);
  const firstCells = await page.evaluate(() => Array.from(
    document.querySelectorAll('#truncation-table tbody tr'), (row) => row.cells.length === 3 &&
      row.cells[0].textContent === row.dataset.limit));
  expect(firstCells.every(Boolean)).toBe(true);
  await expect(page.locator('#truncation-table tbody tr[data-limit="32"]')).toHaveCount(0);
});

test('the high-security preset shows all eight limits', async ({ page }) => {
  await ready(page);
  await page.locator('#preset-high').click();
  await expect(page.locator('#policy-status')).toContainText('161 bits');
  await expectRows(page, HIGH_ROWS);
  await page.locator('#symbols').fill('_');
  await expect(page.locator('#policy-status')).toContainText('135 bits');
  await expectRows(page, HIGH_ONE_SYMBOL_ROWS);
});

test('a maximum of 48 with a floor of 80 shows six limits', async ({ page }) => {
  await ready(page);
  await page.locator('#maximum').fill('48');
  await page.locator('#entropy').fill('80');
  await expect(page.locator('#policy-status')).toContainText('105 bits');
  await expectRows(page, MAX_48_ROWS);
});

test('a policy that is not valid hides the block and has no rows', async ({ page }) => {
  await ready(page);
  const box = page.locator('#truncation');
  await page.locator('#maximum').fill('14');
  await expect(page.locator('#policy-status')).toContainText('Policy unsupported');
  await expect(page.locator('#truncation-table tbody tr')).toHaveCount(0);
  await expect(box).toBeHidden();
  expect(await box.evaluate((el) => el.hidden)).toBe(true);
  await page.locator('#maximum').fill('32');
  await page.locator('#entropy').fill('40');
  await expect(page.locator('#policy-status')).toContainText('Policy malformed');
  await expect(page.locator('#truncation-table tbody tr')).toHaveCount(0);
  expect(await box.evaluate((el) => el.hidden)).toBe(true);
  await page.locator('#entropy').fill('64');
  await expect(page.locator('#policy-status')).toContainText('Policy valid');
  await expectRows(page, DEFAULT_ROWS);
  expect(await box.evaluate((el) => el.hidden)).toBe(false);
});

test('a bad symbol set hides the block', async ({ page }) => {
  await ready(page);
  await page.locator('#symbols').fill('a');
  await expect(page.locator('#policy-status')).toContainText('Policy malformed');
  await expect(page.locator('#truncation-table tbody tr')).toHaveCount(0);
  expect(await page.locator('#truncation').evaluate((el) => el.hidden)).toBe(true);
});

test('capitalization does not change the values', async ({ page }) => {
  await ready(page);
  await page.locator('#capitalize').check();
  await expectRows(page, DEFAULT_ROWS);
  await page.locator('#preset').click();
  await expectRows(page, DEFAULT_ROWS);
  await page.locator('#capitalize').uncheck();
  await expectRows(page, DEFAULT_ROWS);
});

test('setting changes make no random call', async ({ page }) => {
  await page.addInitScript(() => {
    window.__draws = 0;
    const original = crypto.getRandomValues.bind(crypto);
    crypto.getRandomValues = (array) => { window.__draws += 1; return original(array); };
  });
  await ready(page);
  const before = await page.evaluate(() => window.__draws);
  await page.locator('#maximum').fill('14');
  await expect(page.locator('#policy-status')).toContainText('Policy unsupported');
  await page.locator('#maximum').fill('32');
  await page.locator('#capitalize').check();
  await page.locator('#preset-high').click();
  await expect(page.locator('#policy-status')).toContainText('161 bits');
  await page.locator('#symbols').fill('_');
  await page.locator('#symbols-reset').click();
  await expectRows(page, HIGH_ROWS);
  expect(await page.evaluate(() => window.__draws)).toBe(before);
});

test('the summary opens the block from the keyboard', async ({ page }) => {
  await ready(page);
  const box = page.locator('#truncation');
  expect(await box.evaluate((el) => el.open)).toBe(false);
  await page.locator('#truncation > summary').focus();
  await page.keyboard.press('Enter');
  expect(await box.evaluate((el) => el.open)).toBe(true);
  await expect(page.locator('#truncation-table')).toBeVisible();
  await page.keyboard.press('Space');
  expect(await box.evaluate((el) => el.open)).toBe(false);
});

test('the table has three column header cells', async ({ page }) => {
  await ready(page);
  await expect(page.locator('#truncation-table thead th')).toHaveCount(3);
  await expect(page.locator('#truncation-table thead th[scope="col"]')).toHaveCount(3);
});

test('the table holds no secret', async ({ page }) => {
  await ready(page);
  await page.locator('#readable-reveal').click();
  await page.locator('#compact-reveal').click();
  const leak = await page.evaluate(() => {
    const text = document.getElementById('truncation').textContent;
    return ['readable', 'compact'].some((name) => text.includes(document.getElementById(`${name}-value`).textContent));
  });
  expect(leak).toBe(false);
});
