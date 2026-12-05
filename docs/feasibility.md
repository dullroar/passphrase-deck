# Policy feasibility

Run `python3 scripts/check_feasibility.py` after wordlist verification. It
counts ordered tuples with integer dynamic programming. Length includes the
four hyphenated list entries as recorded, not as separate words.

| Word length | Count |
| --- | ---: |
| 3 | 82 |
| 4 | 467 |
| 5 | 928 |
| 6 | 1,372 |
| 7 | 1,591 |
| 8 | 1,779 |
| 9 | 1,557 |

The readable separator is one symbol and one space. It has two ASCII
characters. The compact separator is the symbol. It has one. A symbol is one
character, so the symbol choice does not change any length. The exhaustive
fixture measures formatted strings directly and checks the length
calculation.

## Scheme selection

There are four schemes, in fixed order: 4 words with 6 digits, then 6, 8 and
10 words with 2 digits each. For a policy, the generator counts the outputs
of each scheme. It selects the scheme with the most outputs. On an equal
count, the earlier scheme wins. If the largest count is below the floor, the
policy is unsupported. [SPEC.md](../SPEC.md) gives the rules.

Thus the maximum length is the main control. A larger maximum never gives
fewer outputs. The entropy floor only refuses a policy that is too weak.

With the format and sampling in [SPEC.md](../SPEC.md), 12–32 characters
and 64 bits selects four words and six digits. There are 36,742,626,714,313
valid word tuples. With a set of one symbol there are
36,742,626,714,313,000,000 distinct outputs. The
min-entropy is approximately 64.994089 bits in each copyable format.
Each gap between words adds a factor equal to the symbol count. The default
set has seven symbols and four words have three gaps. This multiplies the
count by 343 and adds approximately 8.42 bits.

For 12–48 characters, the six-word scheme with two digits gives, with one
symbol, 1,767,490,168,328,080,038,268,500 outputs and approximately
80.547976 bits. This scheme is not selected for that range now. The
eight-word scheme with two digits gives more outputs: with one symbol,
49,359,581,451,032,606,173,404,900 outputs and approximately 85.351533 bits.
Thus 12–48 characters and 80 bits selects eight words and two digits.

For 12–128 characters and 128 bits, ten words and two digits give, with one
symbol, approximately 135.891981 bits. Ten words give at least 128 bits for
every valid symbol set.

The 12–12 and 80-bit policy is impossible for the supported schemes. This
is not a proof that every conceivable scheme is impossible.

### Selected scheme by policy

These rows use the default symbols. "Bits" is the whole number of bits of the
output count.

| Minimum | Maximum | Floor | Words | Digits | Bits |
| --- | --- | --- | --- | --- | --- |
| 12 | 32 | 64 | 4 | 6 | 73 |
| 12 | 48 | 80 | 8 | 2 | 105 |
| 12 | 64 | 64 | 10 | 2 | 138 |
| 12 | 128 | 128 | 10 | 2 | 161 |

The last row is the High-security preset.

### Smallest maximum length for a floor

These rows use a minimum of 12. "Default symbols" is the set `.,#$_!?`. "One
symbol" is a set of one symbol. A set of one symbol needs a larger maximum,
because the gaps add no bits.

| Floor | Default symbols | One symbol |
| --- | --- | --- |
| 64 | 27 | 32 |
| 80 | 37 | 46 |
| 96 | 45 | 55 |
| 112 | 52 | 64 |
| 128 | 59 | 77 |

## Collisions and the bound

The count gives a min-entropy bound only with the uniform rank selection
and exact formatting in the specification. Each valid tuple has equal
probability. Every digit string has equal probability and is independent.
The compact mapping keeps the symbols. A symbol can be a hyphen. Distinct
tuples still do not collide, even when a word contains a hyphen. No list word
that has a hyphen splits into two list words. The words and the hyphen form a
uniquely decodable code. [SPEC.md](../SPEC.md) and the tests state the proof.
A fixed scheme selection has probability
one. An exhausted random draw returns an error, so conditional on success
the one accepted rank is uniform even with a fixed rejection bound.
The script uses a small exhaustive public word fixture to check tuple counts
and collision handling. Production must test rank decoding separately.

## Silent truncation

Some destinations keep only the first characters of a password and do not
say so. The table gives the bits that stay after such a cut. "Default" is 12
to 32 characters with a floor of 64. "Preset" is the High-security preset: 12
to 128 characters with a floor of 128. Both use the default symbols. The
values are whole bits of min-entropy. They are exact lower bounds.
[SPEC.md](../SPEC.md) gives the method in its "Silent truncation" section.
Reproduce the values with `python3 python/passphrase.py --truncation` and
`python3 python/passphrase.py --truncation --max 128 --entropy 128`.

| Characters kept | Default: readable | Default: compact | Preset: readable | Preset: compact |
| --- | --- | --- | --- | --- |
| 8 | 15 | 16 | 11 | 11 |
| 10 | 19 | 21 | 15 | 15 |
| 12 | 24 | 26 | 18 | 19 |
| 16 | 31 | 37 | 23 | 26 |
| 20 | 41 | 47 | 28 | 31 |
| 32 | 73 | 73 | 47 | 51 |
| 64 | 73 | 73 | 91 | 100 |
| 72 | 73 | 73 | 104 | 114 |

A passphrase of words has few bits in each character. In this table, a cut
to 8 characters leaves 11 to 16 bits. Other settings can give different values.
A longer passphrase does not help against a cut: the preset keeps fewer bits
at 8 characters than the default. The compact format
keeps the same or more bits than the readable format, because it has no
spaces. A cut also removes the digits first, because the digits are at the
end. When the limit is at least the length of the value, the full bits stay.

## Tradeoffs

The six digits in the default affect memorability. A longer maximum selects
a scheme with more words and two digits. An independently
audited short-word list could improve length and memorability but adds a
provenance and review task. More independent symbols or digits can add
entropy but make typing harder. The selected default keeps the requested length range and wordlist.
