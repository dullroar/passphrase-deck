// High-security preset tests. Assertions compare booleans so a failure never prints a real secret.
import { test, expect } from '@playwright/test';

const DEFAULT = '.,#$_!?';

async function ready(page) {
  await page.goto('/');
  await expect(page.locator('#deal')).toBeEnabled();
}

async function expectCleared(page) {
  for (const name of ['readable', 'compact']) {
    await expect(page.locator(`#${name}-value`)).toHaveText('Hidden');
    await expect(page.locator(`#${name}-reveal`)).toBeDisabled();
    await expect(page.locator(`#${name}-copy`)).toBeDisabled();
  }
}

test('the preset sets only the maximum and the floor', async ({ page }) => {
  await ready(page);
  await page.locator('#preset-high').click();
  await expect(page.locator('#maximum')).toHaveValue('128');
  await expect(page.locator('#entropy')).toHaveValue('128');
  await expect(page.locator('#minimum')).toHaveValue('12');
  await expect(page.locator('#capitalize')).not.toBeChecked();
  await expect(page.locator('#symbols')).toHaveValue(DEFAULT);
});

test('the preset keeps the other settings that the user changed', async ({ page }) => {
  await ready(page);
  await page.locator('#minimum').fill('20');
  await page.locator('#capitalize').check();
  await page.locator('#symbols').fill('%&');
  await page.locator('#preset-high').click();
  await expect(page.locator('#minimum')).toHaveValue('20');
  await expect(page.locator('#capitalize')).toBeChecked();
  await expect(page.locator('#symbols')).toHaveValue('%&');
  await expect(page.locator('#maximum')).toHaveValue('128');
  await expect(page.locator('#entropy')).toHaveValue('128');
});

test('the preset clears the secret and deals nothing', async ({ page }) => {
  await ready(page);
  await page.locator('#readable-reveal').click();
  const secret = await page.locator('#readable-value').textContent();
  expect(secret !== 'Hidden').toBe(true);
  await page.locator('#preset-high').click();
  await expectCleared(page);
  await expect(page.locator('#status')).toContainText('High-security preset on');
  await expect(page.locator('#status')).toContainText('cleared');
  const html = await page.content();
  expect(html.includes(secret)).toBe(false);
});

test('the preset makes no random call', async ({ page }) => {
  await page.addInitScript(() => {
    window.__draws = 0;
    const original = crypto.getRandomValues.bind(crypto);
    crypto.getRandomValues = (array) => { window.__draws += 1; return original(array); };
  });
  await ready(page);
  const before = await page.evaluate(() => window.__draws);
  await page.locator('#preset-high').click();
  await expect(page.locator('#policy-status')).toContainText('161 bits');
  expect(await page.evaluate(() => window.__draws)).toBe(before);
});

test('the policy status shows ten words and the bits after the preset', async ({ page }) => {
  await ready(page);
  const status = page.locator('#policy-status');
  await page.locator('#preset-high').click();
  await expect(status).toContainText('Policy valid');
  await expect(status).toContainText('10 words, 2 digits');
  await expect(status).toContainText('161 bits');
  await expect(page.locator('#deal')).toBeEnabled();
  await page.locator('#symbols').fill('_');
  await expect(status).toContainText('Policy valid');
  await expect(status).toContainText('10 words, 2 digits');
  await expect(status).toContainText('135 bits');
});

test('a deal after the preset gives ten words, nine symbols and two digits', async ({ page }) => {
  await ready(page);
  await page.locator('#preset-high').click();
  await page.locator('#deal').click();
  await page.locator('#readable-reveal').click();
  await page.locator('#compact-reveal').click();
  const ok = await page.evaluate(() => {
    const readable = document.getElementById('readable-value').textContent;
    const compact = document.getElementById('compact-value').textContent;
    return /^([a-z-]+[.,#$_!?] ){9}[a-z-]+\d{2}$/.test(readable) &&
      compact === readable.replaceAll(' ', '') &&
      compact.length >= 12 && readable.length <= 128;
  });
  expect(ok).toBe(true);
});

test('the button has an accessible name and works from the keyboard', async ({ page }) => {
  await ready(page);
  const button = page.getByRole('button', { name: /High-security preset/ });
  await expect(button).toBeVisible();
  await button.focus();
  await expect(page.locator('#preset-high')).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(page.locator('#maximum')).toHaveValue('128');
  await expect(page.locator('#entropy')).toHaveValue('128');
  await page.locator('#maximum').fill('32');
  await page.locator('#entropy').fill('64');
  await button.focus();
  await page.keyboard.press('Space');
  await expect(page.locator('#maximum')).toHaveValue('128');
  await expect(page.locator('#entropy')).toHaveValue('128');
  await expect(page.locator('#policy-status')).toContainText('161 bits');
});
