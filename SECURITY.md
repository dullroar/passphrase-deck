# Security

Passphrase Deck generates secrets locally. Its strength claims assume a
correct implementation, the verified list, uniform sampling, a working
cryptographic random source, and a private device. A strong generated value
does not protect an account from phishing, reuse, or later disclosure.

The strength does not depend on a secret design. An attacker who knows the
code, the wordlist, the settings and old passphrases gains nothing, because
each deal is independent and uniform. The adversarial review of 2026-12-04
tested this assumption and found the generation design sound.

A compromised host, injected script, malicious update, or compromised build
dependency can read or replace generated values. Users trust the code they
load on every visit. Review the served code and release checksums. A verified
offline release reduces dependence on the host after verification; it does
not repair an already compromised file or device. Keep dependencies small
and review changes before release.

Browser extensions, clipboard readers, other local software, and device
compromise can expose copied values. Use a trusted device and browser. The
application must not send generated values to a server, store history, or
log them. The operator controls hosting and publication.

Report suspected vulnerabilities privately to the repository owner through
the private channel supplied with the release. Do not include a real
passphrase or other secret in a report. The owner must provide a working
private reporting channel before public distribution.

## Delivered artifact

The user trusts the page that the host delivers. A host or an edge proxy can
change the bytes. Compare the delivered `passphrase.html` with the published
release digest. The production verifier does this and needs the release
manifest. See the "Delivered artifact" section of `SPEC.md`.

## Hosted page: owner decision

Decision (2026-12-04, owner): the owner uses the hosted page as the normal
workflow. The owner accepts the risk that someone replaces the hosted code.
The owner keeps tight control of the host and of the deployment path.

The adversarial review of 2026-12-04 advised a verified offline copy as the
primary workflow. The owner did not adopt that advice. The verified offline
copy stays the recommended path for a user who does not control the host.
See "Verify an offline copy" in `README.md`.

## Secret lifecycle

The page clears its references to a secret when a setting changes, when the
tab becomes hidden, and when the page leaves or returns from the
back/forward cache. See the "Secret lifecycle" section of `SPEC.md`. This is
best-effort disposal. It is not secure memory erasure. The browser, the
operating system or an extension can keep copies. The page does not clear
the clipboard.

## Clipboard

The page does not clear the clipboard (decision of 2026-11-24). A page
cannot clear the clipboard history of the operating system. It cannot clear
a clipboard that synchronizes between devices. Do these steps:

1. Turn off clipboard history and clipboard synchronization on the device
   where you generate.
2. Paste the value into the password manager at once.
3. Then clear the clipboard yourself.

## Choosing a result lowers strength

The entropy bound covers the generated passphrase only. Do not pick a
result by its content. Do not edit it. If you accept one deal out of N, you
lose log2(N) bits of strength. Examples: N = 2 loses 1 bit. N = 16 loses 4
bits. N = 1024 loses 10 bits. Take the first deal.

## Silent truncation

Some sites keep only the first characters of a password and do not say so.
bcrypt reads only 72 bytes. The entropy figure covers the full passphrase. A
cut can leave much less. With the default symbols, a cut to 8 characters
leaves 11 to 16 bits for the default policy and the High-security preset.
Other settings can give different values. Do these steps:

1. Set the maximum length to the real limit of the site. Then the page makes
   no value that the site must cut.
2. To test a site that states no limit: set the password, then try to sign
   in to your own account with the last character removed. If the site
   accepts it, the site cuts the password.
3. Read the truncation table in the page, or run
   `python3 python/passphrase.py --truncation` with your settings, to see the
   cost.

The figure does not cover other changes by a site. For example, a site can
ignore case or remove symbols. Then the real strength can be lower. See the
"Silent truncation" sections of `SPEC.md` and `docs/feasibility.md`.

## Specification review

The specification addresses output collisions, length conditioning, bounded
random sampling, missing randomness, and the deterministic selection of a
scheme. The code must enforce these rules; this document is not an audit of
an implementation. Independent review and real-device checks remain release
gates.
