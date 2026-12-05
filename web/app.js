import {
  DEFAULT_SYMBOLS, DIGEST, PolicyError, TRUNCATION_LIMITS, digestHex, generate, parseWordlist,
  preflight, truncationBits, validateSymbols,
} from './core.js';

const $ = (id) => document.getElementById(id);
const FORMATS = ['readable', 'compact'];
const HIDDEN = 'Hidden';

// Secrets live only in this closure. The DOM holds a secret only while revealed.
let secrets = { readable: null, compact: null };
let revealed = { readable: false, compact: false };
let words = null;

function say(message) {
  $('status').textContent = message;
}

function showError(message) {
  if (message) $('loading').hidden = true;
  const box = $('error');
  box.textContent = message;
  box.hidden = !message;
}

function render(name) {
  const value = secrets[name];
  const shown = revealed[name] && value !== null;
  $(`${name}-value`).textContent = shown ? value : HIDDEN;
  const button = $(`${name}-reveal`);
  button.setAttribute('aria-pressed', String(shown));
  button.textContent = `${shown ? 'Hide' : 'Reveal'} ${name}`;
  button.disabled = value === null;
  $(`${name}-copy`).disabled = value === null;
}

function clearSecrets() {
  secrets = { readable: null, compact: null };
  revealed = { readable: false, compact: false };
  FORMATS.forEach(render);
}

function readInt(id) {
  const text = $(id).value.trim();
  return /^\d{1,4}$/.test(text) ? Number(text) : NaN;
}

// Show the state of the symbol field. A bad set stops the deal.
function checkSymbols() {
  const box = $('symbols-error');
  const input = $('symbols');
  try {
    validateSymbols(input.value);
    box.textContent = '';
    box.hidden = true;
    input.removeAttribute('aria-invalid');
    return true;
  } catch (error) {
    box.textContent = `${error.message} No passphrase is dealt until you fix the set.`;
    box.hidden = false;
    input.setAttribute('aria-invalid', 'true');
    return false;
  }
}

function readSettings() {
  return {
    minimum: readInt('minimum'),
    maximum: readInt('maximum'),
    entropy: readInt('entropy'),
    symbols: $('symbols').value,
  };
}

// Show the bits that stay when a site silently cuts the password. The table
// comes from the settings only. It holds no secret and reads no random source.
function refreshTruncation(settings, valid) {
  const box = $('truncation');
  const body = $('truncation-table').tBodies[0];
  body.replaceChildren();
  if (valid && words) {
    for (const limit of TRUNCATION_LIMITS) {
      if (limit >= settings.maximum) continue;
      const row = document.createElement('tr');
      row.dataset.limit = String(limit);
      const head = document.createElement('td');
      head.textContent = String(limit);
      row.append(head);
      for (const format of FORMATS) {
        const cell = document.createElement('td');
        cell.dataset.format = format;
        cell.textContent = String(truncationBits(words, settings, limit, format));
        row.append(cell);
      }
      body.append(row);
    }
  }
  box.hidden = body.rows.length === 0;
}

// Show the policy state before a deal. The check is pure. It uses no random
// source. The state is named in words. Deal stays off unless the state is valid.
function refreshPolicy() {
  const box = $('policy-status');
  if (!words) {
    $('deal').disabled = true;
    refreshTruncation(null, false);
    return false;
  }
  const settings = readSettings();
  const result = preflight(words, settings);
  refreshTruncation(settings, result.state === 'valid');
  let text;
  if (result.state === 'valid') {
    const scheme = `${result.count} words, ${result.digits} digits`;
    text = `Policy valid: ${scheme}, ${result.bits} bits of entropy. You can deal.`;
  } else if (result.state === 'unsupported') {
    text = `Policy unsupported: ${result.message} Deal is off.`;
  } else {
    text = `Policy malformed: ${result.message} Deal is off.`;
  }
  box.textContent = text;
  box.dataset.state = result.state;
  $('deal').disabled = result.state !== 'valid';
  return result.state === 'valid';
}

function deal() {
  clearSecrets();
  showError('');
  if (!words) return;
  if (!refreshPolicy()) {
    say('');
    return;
  }
  if (!checkSymbols()) {
    say('');
    return;
  }
  try {
    const pair = generate(words, {
      minimum: readInt('minimum'),
      maximum: readInt('maximum'),
      entropy: readInt('entropy'),
      capitalize: $('capitalize').checked,
      symbols: $('symbols').value,
    });
    secrets = { readable: pair.readable, compact: pair.compact };
    FORMATS.forEach(render);
    say('New pair dealt. Both formats are hidden. They are one secret.');
  } catch (error) {
    say('');
    if (error instanceof PolicyError) showError(error.message);
    else if (error && error.code === 'RANDOM_LIMIT') showError('Random generation failed. Try again.');
    else showError('Generation failed. No passphrase was made.');
  }
}

function toggle(name) {
  revealed[name] = !revealed[name];
  render(name);
  say(revealed[name] ? `The ${name} format is shown.` : `The ${name} format is hidden.`);
}

async function copy(name) {
  const value = secrets[name];
  if (value === null) return;
  try {
    await navigator.clipboard.writeText(value);
    say(`Copied the ${name} format. The page does not clear the clipboard.`);
  } catch {
    say(`Copy failed. The browser denied clipboard access. Reveal the ${name} format and copy it by hand.`);
  }
}

async function start() {
  try {
    // The packaged release embeds the wordlist in a script, so it needs no
    // request and works from a local file. The source layout fetches it.
    const embedded = globalThis.PASSPHRASE_DECK_WORDLIST;
    let buffer;
    if (typeof embedded === 'string') {
      buffer = new TextEncoder().encode(embedded).buffer;
    } else {
      const response = await fetch('eff_large_wordlist.txt', { cache: 'no-store', credentials: 'omit' });
      if (!response.ok) throw new Error('fetch failed');
      buffer = await response.arrayBuffer();
    }
    if (globalThis.crypto && crypto.subtle && (await digestHex(buffer)) !== DIGEST) {
      throw new Error('digest mismatch');
    }
    words = parseWordlist(new TextDecoder('ascii', { fatal: true }).decode(buffer));
  } catch (error) {
    const reason = error && error.message ? ` (${error.message})` : '';
    showError(`The word list failed verification${reason}. The app cannot make passphrases. Reload the page. If this stays, try another browser.`);
    return;
  }
  $('loading').hidden = true;
  refreshPolicy();
  deal();
}

// Secret lifecycle (see SPEC.md). Dropping references is best-effort disposal.
// It is not secure memory erasure.
function endSecret(message) {
  clearSecrets();
  if (message) say(message);
}

// Show any failure that would otherwise be silent. Messages never hold a secret.
window.addEventListener('error', (event) => {
  showError(`The page hit an error: ${event.message || 'unknown'}. Reload the page. If this stays, try another browser.`);
});
window.addEventListener('unhandledrejection', (event) => {
  const reason = event.reason && event.reason.message ? event.reason.message : 'unknown';
  showError(`The page hit an error: ${reason}. Reload the page. If this stays, try another browser.`);
});
document.addEventListener('securitypolicyviolation', (event) => {
  showError(`The browser blocked part of the page (${event.violatedDirective}). Turn off extensions for this page and reload.`);
});

$('deal').addEventListener('click', deal);
$('preset').addEventListener('click', () => {
  $('capitalize').checked = true;
  endSecret('Restrictive-site preset on: first letters are capitalized. The old passphrase is cleared. Deal again to apply it.');
});
// A script change of a value sends no input event, so call the functions here.
// The preset changes only the maximum and the floor. It does not deal.
$('preset-high').addEventListener('click', () => {
  $('maximum').value = '128';
  $('entropy').value = '128';
  endSecret('High-security preset on: maximum length 128, entropy floor 128 bits. The old passphrase is cleared. Deal again to apply it.');
  refreshPolicy();
});
$('symbols').addEventListener('input', checkSymbols);
$('symbols-reset').addEventListener('click', () => {
  $('symbols').value = DEFAULT_SYMBOLS;
  checkSymbols();
  endSecret('Separator symbols reset to the default. The old passphrase is cleared. Deal again to apply them.');
  refreshPolicy();
});
// Any change to a generation setting clears the secret. An invalid setting
// clears it too, and the deal stays stopped until the setting is fixed.
// Each change also updates the policy status. No deal is needed.
$('settings').addEventListener('input', () => {
  endSecret('A setting changed. The old passphrase is cleared. Deal again.');
  refreshPolicy();
});
$('settings').addEventListener('change', () => {
  endSecret('A setting changed. The old passphrase is cleared. Deal again.');
  refreshPolicy();
});
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') endSecret('The tab was hidden. The passphrase is cleared. Deal again.');
});
window.addEventListener('pagehide', () => endSecret(''));
window.addEventListener('pageshow', (event) => {
  if (event.persisted) endSecret('The page was restored. The passphrase is cleared. Deal again.');
});
$('settings').addEventListener('submit', (event) => event.preventDefault());
for (const name of FORMATS) {
  $(`${name}-reveal`).addEventListener('click', () => toggle(name));
  $(`${name}-copy`).addEventListener('click', () => copy(name));
}
FORMATS.forEach(render);
start();
