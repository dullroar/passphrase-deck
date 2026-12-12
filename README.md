# Passphrase Deck

Passphrase Deck is a small passphrase generator for desktop and phone. Each
deal creates one secret in two formats. The readable version has spaces. The
compact version removes those ASCII spaces and keeps every other character.
Copy the format the destination accepts and save that format in your
password manager. Treat both formats as the same secret.

The browser generates locally with the browser's cryptographic random
number generator and a bundled, pinned wordlist. The page has no accounts,
analytics, or password history. A standard-library Python CLI is the
reference implementation. The planned web address is
`https://dullroar.com/passphrase.html`.

The initial build is complete. The
[archived build plan](plans/archive/build-passphrase-deck/plan.md) closed
without recording independent review, real-phone checks, or production
verification. Use the [release guide](docs/release.md) to verify a future
release candidate.

## Install and host

The app is one self-contained file, `passphrase.html`. It has no server
code, no runtime dependency and no other file. Build it, then copy the one
file to the root of the site:

```sh
python3 scripts/package_release.py --out "$RALPH_WORK/release"
python3 scripts/verify_release.py --verify "$RALPH_WORK/release"
```

The page is then at `https://dullroar.com/passphrase.html`. Do not link to
it from an index page. Serve it over HTTPS with the headers in the
[release guide](docs/release.md). The file has its own meta CSP, so a host
header CSP is optional. The build output stays outside Git.

## Phone use

- **Bookmark:** open the hosted page and use the browser's bookmark option.
- **Home screen:** on iOS Safari use Share, then Add to Home Screen. On
  Android Chrome use the menu, then Add to Home screen. This makes a
  shortcut to the page. The page has no service worker.
- **Offline:** unpack the offline zip on the phone and open `passphrase.html`.
  Some phone browsers do not open local files. The real-device checklist
  records what each phone does.

## Verify an offline copy

1. Compare the zip's SHA-256 sum with the published `SHA256SUMS`.
2. Unpack it and run
   `python3 scripts/verify_release.py --check-folder DIR --manifest release-manifest.json`.
3. Open `passphrase.html`. The page works with the network off.

## Password-manager workflow

1. Open the page. Set the maximum length to the limit of the site and set the
   entropy floor for the account (see "Choose an entropy floor").
2. Read the policy status. It shows the words, the digits and the bits.
3. Press Deal another pair. Take the first deal.
4. Press Reveal for the format you need, or press Copy.
5. Paste it into the account form and into your password manager.
6. Save one format only for each account. Both formats are the same secret.
7. Reload or close the page. The page keeps no history.

The page does not clear the clipboard. Clear it yourself. Turn off clipboard
history and clipboard synchronization on the device where you generate. See
the "Clipboard" section of [SECURITY.md](SECURITY.md).

## Choose an entropy floor

The adversarial review of 2026-12-04 gave this guidance:

| Account | Floor |
| --- | --- |
| Shopping and other low-value sites | 64 to 80 bits |
| Social media | 80 bits or more |
| Banking and financial accounts | 96 bits or more |
| Primary email | 96 to 128 bits |
| Code hosting and infrastructure administration | 96 to 128 bits |
| Master password of a password manager | 128 bits |

How the controls work:

- The generator selects the scheme with the most outputs that the length
  range permits. A larger maximum gives a longer and stronger passphrase.
  The floor only refuses a policy that is too weak.
- The policy status shows the words, the digits and the bits before a deal.
  A user who wants a shorter result lowers the maximum.
- The High-security preset sets the maximum length to 128 and the floor to
  128. With the default symbols it gives ten words and 161 bits.
- The table "Smallest maximum length for a floor" in
  [docs/feasibility.md](docs/feasibility.md) gives the maximum length that
  each floor needs.
- Use a passkey or a hardware security key where a site supports it.

This scale shows what the floors mean. It assumes an attacker who knows
everything but the secret and makes 10 to the power 12 guesses each second.
This is a very pessimistic assumption for a site that stores passwords
correctly. The average time to find the passphrase is:

- 64 bits: 107 days.
- The default policy (73 bits): 200 years.
- 80 bits: 19,000 years.
- 96 bits: 1.3 billion years.

## If a site cuts the password

Some sites keep only the first characters of a password and do not say so.
Then the entropy figure is not correct for that site. With the default symbols,
a cut to 8 characters leaves 11 to 16 bits for the default policy and the
High-security preset. Other settings can give different values. The truncation
table in the page (open "If a site silently cuts the password") shows the bits
that stay for the current settings. The CLI option `--truncation` prints the
same values. Set the maximum length to the real limit of the site. See the
"Silent truncation" section of [SECURITY.md](SECURITY.md).

## Compatibility mode

Some sites reject spaces or need a capital letter. Use the compact format
for sites that reject spaces. Use the restrictive-site preset to capitalize
the first letter of each word. Edit the separator symbols if a site rejects
some of them. The default set is `.,#$_!?`. Use 1 to 32 different punctuation
symbols. Do not use letters, digits or spaces. A hyphen is allowed. The CLI option is
`--symbols`. Every deal puts one symbol from your set between each pair of
words and ends with digits. Both formats meet the length range and the entropy
floor that you set. The default floor is 64 bits. The number of words depends
on the maximum length: a larger maximum gives more words. If a policy cannot
be met, the page shows the conflict and a change that works. It never lowers
the floor for you.

Use the High-security preset for sites that accept long passwords. It sets
the maximum length to 128 and the entropy floor to 128 bits. It changes no
other setting and does not deal. Select Deal after the preset. With the
default symbols, a deal gives 10 words, 2 digits and 161 bits. The CLI form
is `python3 python/passphrase.py --max 128 --entropy 128`.

If the browser blocks the Copy button (for example on a local file), use
Reveal, select the text and copy it by hand.

## Threat model

The design protects against weak or reused human choices and against
network exposure while you generate. The page makes no request after it
loads, keeps nothing in storage and sends nothing.

It does not protect against:

- Hosted code that someone replaced. A browser runs the code it receives,
  even over HTTPS. If you do not control the host, use a verified offline
  copy. See the owner decision in [SECURITY.md](SECURITY.md).
- A site that silently cuts the password (see "If a site cuts the
  password").
- Browser extensions, clipboard readers, screen capture and device malware.
- Phishing, and a site that stores or leaks your password.
- A shoulder surfer when a value is revealed.

## Reproduce from source

Check out a reviewed revision. Run `python3 scripts/verify_wordlist.py`.
Build the release. The same source gives the same bytes, so your sums must
match the published sums.

## Review and publication checklist

The [release guide](docs/release.md) lists the steps. In short:
independent review of the exact candidate, real iOS Safari and Android Chrome
evidence, then owner-authorized deployment and publication of source and
checksums.

## Repository checks

```sh
python3 scripts/build_indexes.py
python3 scripts/check_context.py
python3 scripts/verify_release.py --self-test
```

## License

See the [MIT license](LICENSE).

Some ideas here were taken from [Ponytail](https://github.com/DietrichGebert/ponytail) with great gratitude.
