# Passphrase specification

## Status

The default keeps the requested 12–32 character range and 64-bit floor.
With the default, the generator selects four words and six independent
digits. Other policies can select a scheme with more words. Four schemes are
supported, and the scheme with the most outputs is selected (see "Policy and
formats"). Review the tradeoffs in
[the feasibility analysis](docs/feasibility.md) before implementation.

## Wordlist

Use the unmodified `data/eff_large_wordlist.txt`. EFF's long list was
retrieved on 2026-11-23 from
<https://www.eff.org/files/2016/07/18/eff_large_wordlist.txt>. Its SHA-256
is `addd35536511597a02fa0a9ff1e5284677b8883b83e986e43f15a3db996b903e`.
An independent published digest appears in
<https://pub.dev/documentation/e2ee_vault/latest/>. The file has 7,776
unique words in ASCII, one dice code and word per line. Words contain
lowercase ASCII letters or hyphens. The original file is unchanged.

Attribute the list to the Electronic Frontier Foundation, link to its source,
and retain the license reference in distributions. EFF's
[copyright policy](https://www.eff.org/copyright) licenses its original site
material under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
unless otherwise noted. The product license does not replace those terms.

## Policy and formats

A policy has integer minimum and maximum lengths and an integer entropy
floor in bits. Accept minimum and maximum from 1 through 128 and entropy floors from
64 through 128. Reject malformed, out-of-range, reversed, or unsupported
values.
Both output lengths must be within the inclusive bounds. Length is the
number of ASCII characters, including spaces and punctuation. Reject a
policy if the selected scheme does not meet it (rule 4 below). Report
`POLICY_UNSUPPORTED` and suggest a larger maximum or lower target without
reducing the configured floor. Never silently weaken the policy.

The supported schemes, in fixed order, are:

| Order | Words | Digits |
| --- | --- | --- |
| 1 | 4 | 6 |
| 2 | 6 | 2 |
| 3 | 8 | 2 |
| 4 | 10 | 2 |

Preflight selects the scheme with these rules:

1. Use the four schemes in the fixed order above.
2. For each scheme, count the outputs: the valid ordered word tuples, times
   10 to the digit count, times the symbol count raised to `count - 1`.
3. Select the scheme with the largest count. If two schemes have the same
   count, select the earlier scheme in the fixed order.
4. If the largest count is below 2 raised to the requested bit floor, the
   policy is unsupported. The error is `POLICY_UNSUPPORTED`.

With one symbol the counts of each scheme are the same as in earlier
versions. This choice is deterministic. The default is minimum 12, maximum
32, and 64 bits. It selects four words and six digits, as before. Minimum 12,
maximum 48, and 80 bits selects eight words and two digits. Minimum 12,
maximum 128, and 128 bits selects ten words and two digits. Do not claim that
all other requests are feasible.

A larger maximum never gives fewer outputs. The count of each scheme never
falls when the maximum rises, and the selected scheme has the largest count. Thus a
result uses the length that the maximum permits. A user who wants a shorter
result lowers the maximum. The policy status shows the scheme and the bits
before a deal.

Design decision (2026-12-04, owner): the generator has four schemes and
selects the scheme with the most outputs. Before, it had two schemes and
selected the first scheme that met the floor. A review found two faults in
the old rule. First, a larger maximum length could give a weaker result. With
the default symbols and a floor of 80 bits, a maximum of 37 gave 81 bits, but
a maximum of 48 gave 80 bits. Second, the settings accepted a floor of 128
bits, but no scheme could meet it. Ten words make a floor of 128 bits
possible for every valid symbol set.

A symbol set is a string of 1 to 32 distinct symbols. The default is
`.,#$_!?` in that order. Each symbol must be a printable ASCII punctuation
character. ASCII has exactly 32 punctuation characters, so the limit of 32
equals the number of allowed characters. A set of all 32 is valid. Reject
letters, digits, space, control characters and non-ASCII characters. Reject a
repeated symbol. The hyphen is allowed (owner decision, 2026-11-24). A word
can contain a hyphen, but this does not make the compact value ambiguous.
The compact value is a concatenation of list words and one-character gap
symbols. Any symbol that is not a letter or a hyphen splits the value
without doubt. A hyphen symbol could be confused with a hyphen inside a word
only if a hyphenated list word were a join of other list words, such as
`a-b` with both `a` and `b` in the list. The four hyphenated list words are
`drop-down`, `felt-tip`, `t-shirt` and `yo-yo`. Their parts `drop`, `felt`,
`tip`, `t` and `yo` are not list words. So no hyphenated word splits. The
Sardinas–Patterson test on the list words and the hyphen proves that the code
is uniquely decodable. A permanent test runs this proof for the real list,
also with capitalization, and checks it by brute force on small lists. The
digits are at the end and have a fixed count, so they never join the parse.
If a future wordlist breaks this proof, the hyphen must be banned again. Reject
the whole set on any bad symbol. Never drop a symbol silently. Report the failed symbol by position and
code point. The symbol set is not a secret.

For each selected tuple, put one symbol and one space after each word except
the last. Each of the `count - 1` gaps has its own independent symbol.
Append the independent decimal digits directly to the last word. The
readable value is this result. The compact value removes only ASCII spaces.
Symbols remain between words; digits remain at the end. Hyphens in the list
remain in the words. Thus both formats are reversibly split into the same
ordered words, gap symbols and digit string. A symbol has one character, so
all lengths and completion counts are the same as with one symbol.

Capitalization is an option. It is off by default. When it is on, change
the first character of each word to upper case and keep all other
characters unchanged. The word length does not change. The option adds no
entropy and does not change the counts, the ranks, or the length checks.
It applies to both formats in the same way. A hyphen in a word stays a
hyphen. The digit count is fixed by the scheme. The symbol set is the only
punctuation option.

Design decision (2026-11-24, owner): the symbol between words is no longer
always an underscore. The user can edit the set of allowed symbols, because
sites have their own odd rules. Symbols add entropy. The restrictive-site
preset keeps its capitalization setting and does not change the set.

Presets. The page has two presets. The restrictive-site preset turns
capitalization on and changes nothing else. The High-security preset sets
the maximum length to 128 and the entropy floor to 128 and changes nothing
else. Each preset clears the secret and deals nothing. Each preset uses no
random source. The page then runs the policy preflight. With the default
symbols, the High-security preset gives 10 words, 2 digits and 161 bits.

Design decision (2026-11-23, owner): many sites require a mix of upper and
lower case letters. A first-letter rule is easy to enter on a phone. A random
case rule is not.

## Uniform selection

For the selected scheme, calculate exact completion counts by remaining
word count and total word length. A tuple is valid only when the compact
length is at least the minimum and the readable length is at most the
maximum. These two checks imply the other two bounds because readable is
always at least as long as compact.

Draw one uniform integer below the total output count. Divide it by
10 raised to the digit count. The remainder is the zero-padded digit string.
Divide the quotient by the symbol count raised to `count - 1`. The remainder
is the symbol rank. Take it by repeated division by the symbol count, which
gives the symbols from the last gap to the first gap. The first gap is the
most significant symbol digit. The final quotient is the zero-based
word-tuple rank. With one symbol the symbol rank is zero. Decode the tuple rank
in list order. At each word position, assign each individual word a weight
equal to the number of valid suffix tuples after that word. Select the word
whose cumulative weight contains the rank and subtract all preceding
weights. Repeat until all positions are filled. Each valid tuple and digit
string has exactly one rank. No random scheme selection or rejected complete
tuple conditions the output. The distinct symbols, distinct words, and
digit alphabet make both format mappings injective. Maximum probability is
exactly one divided by the total output count.

## Policy preflight

The policy check is deterministic. It needs no randomness and holds no
secret. Both runtimes expose one pure function, `preflight` in
`web/core.js` and `python/passphrase.py`. It takes the word list and the
settings. It calls the same validation and `selectPolicy` (`select_policy`)
that a deal uses. It never copies their rules. It never calls the random
source.

It returns one of three states:

| State | Meaning | Result fields |
| --- | --- | --- |
| `malformed` | A setting is not well formed. The code is `POLICY_INVALID` or `SYMBOLS_INVALID`. | `code`, `message` |
| `unsupported` | No scheme meets the policy. The code is `POLICY_UNSUPPORTED`. | `code`, `message` |
| `valid` | A scheme meets the policy. | `count`, `digits`, `bits` |

`bits` is the exact whole number of bits of the output count (the floor of
its base-2 logarithm). It is never below the entropy floor. The scheme order
and the error codes do not change. The selected scheme can change when a
setting changes, because the scheme with the most outputs wins. Python and
JavaScript must return the same
state, code, scheme and bit count for the same settings. The shared table
`tests/fixtures/preflight.json` tests this.

The page runs the preflight when it starts and on every setting change. It
shows the state in a polite live region (`role="status"`). The text names the
state in words: "Policy valid", "Policy unsupported" or "Policy malformed".
For `unsupported`, it keeps the advice to raise the maximum or lower the
target. The Deal button is off unless the state is `valid`. A deal that
cannot run makes no secret.

## Silent truncation

Some destinations keep only the first characters of a password. They do not
tell the user. The bit count of the preflight covers the full passphrase.
The truncation analysis calculates the bits that stay after such a cut. The
calculation is exact. It needs no randomness and holds no secret. It never
calls the random source.

### What the figure is

The figure is a lower bound on the entropy that stays when a destination
keeps only the first `limit` characters of the saved format. It is the
min-entropy: the attacker makes the best possible guess.

The figure does not cover a destination that changes the password in another
way. For example, a destination can ignore case or remove symbols. Then the
real strength can be lower than the figure.

### Limits

The limits are 8, 10, 12, 16, 20, 32, 64 and 72 characters
(`TRUNCATION_LIMITS`):

- Old password systems keep 8 characters.
- 10, 12, 16 and 20 are common old limits of sites.
- 32 and 64 are common limits today.
- bcrypt reads only 72 bytes.

### Definitions

- An output has `count` words, `count - 1` gaps and `digits` digits. In the
  compact format a gap is one symbol. In the readable format a gap is one
  symbol and one space. The user saves one format for an account.
- A cut to `limit` keeps the first `limit` characters of the saved format. An
  output that is not longer than `limit` does not change.
- `N` is the number of valid outputs of the selected scheme. Each output has
  the probability `1 / N`.
- Put the outputs into groups. Two outputs are in the same group when they are
  equal after the cut. `M` is the size of the largest group.
- One guess of the attacker is correct with a probability of at most `M / N`.
  The min-entropy that stays is `log2(N / M)`. The figure is in whole bits:
  the largest integer `b` with `M * 2**b <= N`. In Python this is
  `(N // M).bit_length() - 1`.

### The method for `M`

The method does not enumerate the outputs. Let `step` be 2 for the readable
format and 1 for the compact format. Let `n` be the number of symbols. Let
`suffix(r, t)` be the count of the selection rule for the scheme and the
policy: the number of ways to choose `r` more words when the words so far
have the total length `t`.

The cut is at one of three kinds of places. Calculate a candidate for each
possible place. `M` is the largest candidate. If no output is valid, `M` is 0.

1. **In a word, at its start or at its end.** `k` whole words are before the
   cut (`0 <= k < count`). Their total length is `t`, and `t` is a sum of `k`
   word lengths. Each of these words has its whole gap after it. Then
   `j = limit - t - k * step` characters of the next word are before the cut,
   with `0 <= j <=` the length of the longest word.
   The outputs of one group have the same `k` words, the same `k` symbols and
   the same `j` characters. The next word can be each list word that starts
   with these `j` characters. A word of exactly `j` characters is one of them.
   For a set `G` of all list words that have the same first `j` characters:

   `candidate = (sum of suffix(count - k - 1, t + len(w)) for w in G) * n ** (count - 1 - k) * 10 ** digits`

   Use the largest candidate of all sets `G`. With `j = 0` there is one set:
   all words. Only the word lengths in `G` have an effect.
2. **Readable format only: after the symbol of a gap and before its space.**
   `k` whole words are before the cut (`1 <= k < count`), with the total
   length `t`, with `k - 1` whole gaps and the symbol of gap `k`. Thus
   `limit == t + (k - 1) * 2 + 1`.

   `candidate = suffix(count - k, t) * n ** (count - 1 - k) * 10 ** digits`

3. **In the digits, or after the end.** All words are before the cut. Their
   total length `t` is valid (`suffix(0, t) == 1`). All gaps are before the
   cut. `seen = limit - t - (count - 1) * step` digits are before the cut,
   with `seen >= 1`.

   `candidate = 10 ** max(0, digits - seen)`

Capitalization does not change `M`. It changes the first letter of each word
in a one-to-one way.

At the same limit, `M` for the compact format is not larger than `M` for the
readable format. The first `limit` compact characters fix the first `limit`
readable characters. Thus the compact format keeps at least as many bits. A
larger limit never keeps fewer bits.

### The condition for the method

The method assumes that a cut value splits into words and symbols in one way
only. A symbol that is not a hyphen cannot be in a word, so it always splits
the value. With a hyphen in the symbol set, a cut value can split in two ways
only if a list word has a hyphen and the part before that hyphen is a list
word. Example: `a` and `a-b`. Then the cut value `a-b` is the word `a-b`, and
also the word `a`, the symbol `-` and the start of a word.

The EFF list does not have such a word. Its hyphenated words are `drop-down`,
`felt-tip`, `t-shirt` and `yo-yo`. `drop`, `felt`, `t` and `yo` are not list
words.

When the symbol set has a hyphen, the code checks this condition. If the list
fails it, the code raises a `ValueError` with the text
`truncation analysis needs an unambiguous prefix parse`. Without a hyphen in
the symbol set, the method is exact for every list, and the code does not
refuse.

### Interface

`python/passphrase.py` has these functions. They read no random source.

- `_shared_prefix_count(words, count, digits, minimum, maximum, symbols, limit, fmt)`
  returns `M` for an explicit scheme.
- `truncation_bits(words, minimum, maximum, entropy, symbols, limit, fmt)`
  calls `select_policy`, then returns the whole bits that stay for the
  selected scheme. A malformed or unsupported policy raises `PolicyError`.

`symbols` must pass `validate_symbols`. `limit` must be an `int` (not a
`bool`) from 1 to 128. `fmt` must be `'readable'` or `'compact'`. A bad
`limit` or `fmt` raises `ValueError`, not `PolicyError`.

The command line option `--truncation` prints the table for the policy
options and returns 0. It makes no passphrase. It ignores `--count` and
`--capitalize`. With a bad policy it prints the error on stderr, prints
nothing on stdout and returns 1. The output for the default policy is:

```text
scheme: 4 words, 6 digits, 73 bits
limit readable compact
8 15 16
10 19 21
12 24 26
16 31 37
20 41 47
32 73 73
64 73 73
72 73 73
```

The public fixture `tests/fixtures/truncation.json` holds values for real
policies and for tiny word lists. The tiny values come from an enumeration
of every output.

### The page

The page shows the truncation table in a closed `details` block after the
results. For a valid policy, the table has one row for each limit that is
less than the maximum length, in the order of `TRUNCATION_LIMITS`. A row gives
the bits that stay for the readable format and for the compact format. For a
policy that is not valid, the page removes the rows and hides the block. The
page updates the table at each setting change. The table comes from the
settings only. It holds no secret and uses no randomness. It keeps nothing in
storage, starts no timer and makes no request.

## Secret lifecycle

The page holds a secret only in script memory. The page shows it in the DOM
only while the user reveals it. For each event below, the page drops all
its references to the secret. It also resets the DOM to the hidden state.

| Event | Result |
| --- | --- |
| A change to any generation setting | Clear. |
| An invalid setting | Clear. Do not deal. |
| A preset (restrictive-site or High-security) | Clear. Do not deal. |
| A new deal | Clear the old secret first. |
| A failed deal | Leave no secret. |
| The tab becomes hidden (`visibilitychange`) | Clear. |
| The page leaves (`pagehide`), or returns from the back/forward cache (`pageshow` with `persisted` true) | Clear. |
| Copy | The page does not clear the clipboard. A copy failure keeps the secret and says so. |
| Logs, errors and telemetry | They never hold a secret. Error text never includes one. |

Dropping references is best-effort disposal. It is not secure memory
erasure. The browser can keep copies in memory that the page cannot reach.

The page has a notice near the result. The entropy bound covers the
generated passphrase only. Choosing a result by its content, or editing it,
lowers the strength. The page adds no storage, no clipboard timer and no
network call for this lifecycle.

## Delivered artifact

The user trusts the page that the host delivers, not the repository. A host
or an edge proxy can change the bytes. The delivered page `passphrase.html`
must meet all of these rules:

1. It has no external executable resource. It loads no script, style,
   frame or object from another origin or another file.
2. The application makes no network request.
3. It has no analytics and no telemetry.
4. It has a restrictive CSP. The CSP allows only the hashed inline script and
   the hashed inline style. It has no `unsafe-inline`, no `unsafe-eval` and
   no `'self'`.
5. It works offline.
6. It matches a published release digest byte for byte.

The production verifier (`scripts/verify_release.py --production`) checks the
hosted bytes against the release manifest. It needs `--manifest`. It refuses
to run without it. See `docs/release.md` for the map from each rule to a
check.

Use `secrets.token_bytes()` in Python and `crypto.getRandomValues()` in
the browser. Use unbiased rejection in both runtimes: for a uniformly drawn
unsigned integer in a range of size R, reject values at or above
`R - (R % n)` and reduce accepted values modulo n. For counts above a
single machine word, concatenate enough random bytes, use exact integer
arithmetic, and apply the same rule. Reject invalid n. Bound random rejection
at 128 draws per integer and return `RANDOM_LIMIT` on exhaustion. Do not
return partial output or fall back to a weaker random source. Apply the policy bounds above before allocating memory. Use exact integers
and reject any calculation the runtime cannot represent.

Production interfaces never accept an injected random source. Tests may
exercise internal functions with public controlled streams. The build, tests,
and formatting rules are deterministic. Every production deal uses fresh
cryptographic randomness. Never record generated passphrases in logs or
telemetry.
