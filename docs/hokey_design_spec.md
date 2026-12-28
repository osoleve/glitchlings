# Hokey design specification

**Author:** Glitchlings Expressive Lengthening Working Group  \
**Last updated:** 2026-12-28

## 1. Overview
People don't stretch words at random. You'll see "sooooo" and "yesss" all day long and
hardly ever "spreadsheeeeet", and Hokey is supposed to know the difference. It borrows
from two bits of research on how people do this online:

* Gray et al. (2020) on expressive lengthening as a signal of feeling on social media,
  and how it lines up with sentiment, vowel nuclei and sibilant codas.
* Brody & Diakopoulos (2011) on the cues (interjections, punctuation, discourse markers)
  that predict when somebody is about to stretch a word for emphasis.

So Hokey scores every word on how stretchable it is, picks a spot in it that a person
might actually stretch, and draws a length that a person might actually type. Same seed,
same stretches.

## 2. Stretchability score
Every word gets a *Stretchability Score*. Anything with digits in it, or that looks like
code, a URL or a social tag (`@`, `#`), is thrown out before we get that far.

```
S = w_lex * L + w_pos * P + w_sent * Σ + w_phon * Φ + w_ctx * C
```

Each part is scaled to `[0, 1]` before weighting:

| Part | What it is | Why it's there |
| --- | --- | --- |
| `L` | A lexical prior: how often you see this word stretched on social media. | Gray et al. found that some words ("so", "lol", "yeah") get stretched far more than others. |
| `P` | Part of speech and discourse. Interjections, intensifiers and sentence-final particles go up, obvious nouns go down. | Brody & Diakopoulos point out the kinds of words that invite it. |
| `Σ` | Sentiment over a 5-token window, using polarity word lists. A burst of positive words raises the score, a sharply negative stretch lowers it. | People stretch words when they're feeling something. |
| `Φ` | Phonotactic cues: vowel nuclei, digraphs, sibilant and sonorant codas, alternating bigrams. | Keeps the result pronounceable. |
| `C` | What's around it: `!` or `?` at the end, repeated punctuation, capitals, a nearby emoji. | If they're already shouting, they're probably stretching. |

Default weights: `w_lex = 0.32`, `w_pos = 0.18`, `w_sent = 0.14`, `w_phon = 0.22`,
`w_ctx = 0.14`. `S` is clamped to `[0, 1]`, and anything under `0.18` is treated as noise.

## 3. Picking the words
Words are grouped by clause (split on `.`, `?`, `!` and `;`), and the top 4 scores in each
clause stay in the running. The `rate` scales each one's chance of being picked:

```
P(select | S, rate) = min(1, rate * (0.35 + 0.65 * S))
```

If that comes up short of what the rate asked for, the highest-scoring leftovers fill the
gap.

Some things never get stretched:

* Capitalized words in the middle of a clause, since they're probably somebody's name.
* Anything with digits, a URL fragment or code punctuation in it.
* Anything with fewer than two letters.

## 4. Finding the spot
Now that we've got a word, which letter goes on for too long? Hokey tries these in order
and takes the first one that fits:

1. **Sibilant and sonorant codas.** If the word ends in a vowel plus one of `s`, `z`, `r`,
   `l`, `m`, `n`, `w`, `y` or `h`, and has no vowel cluster further in, the last letter
   gets it (`yes → yesss`).
2. **CVCe words.** The vowel stretches and the silent `e` is left in peace
   (`cute → cuuute`).
3. **Vowels.** The longest run of vowels stretches as a unit, every letter by the same
   amount (`goal → goooaaal`, `too → toooooo`). If there's a tie, the later one wins.
4. **None of the above.** No vowels at all, so the last letter gets it (`hmm → hmmmm`).

The result is a `StretchSite`, which is only a `start` and an `end` in the word.

## 5. How long is too long
Usually a few extra letters, and once in a while somebody falls asleep on the key. The
length comes from a clipped negative binomial, which has the right shape for that.

```
extra = min(max_extra,
            max(min_extra,
                NB(r = 1 + 2 * intensity, p = base_p / (1 + 0.75 * intensity))))
```

* `intensity` comes from the stretchability score, the emphasis around the word and the
  sentiment.
* `base_p` defaults to `0.45`. Lower it and long stretches get more common.
* `min_extra` and `max_extra` are Hokey's `extension_min` and `extension_max`. You'll never
  get fewer or more than those for each stretched letter.
* Words longer than `word_length_threshold` get shorter stretches, and anything more than
  twice as long is left alone.

## 6. Putting it together
All of it lives in `rust/zoo/src/word_stretching.rs`:

1. Split the text into words, keeping the separators.
2. Score the words and throw out the ones that can't be stretched.
3. Pick some, and find the spot in each.
4. Draw a length.
5. Stretch the word, keeping its casing.

All the randomness comes from the glitchling's own seed.

## 7. Where the Python went
There used to be a Python version of this. It's gone, and `glitchlings.zoo.hokey` hands
everything straight to Rust. You can't get trace events or the scores in between out of it
anymore.

## 8. Tests

* `tests/core/test_hokey.py` checks Hokey from the Python side.
* The unit tests at the bottom of `word_stretching.rs` cover what gets excluded, where the
  stretch lands and how the scoring behaves.

## 9. Someday

* Estimate the lexical priors from live text instead of keeping a list.
* Learn the sentiment weights instead of using fixed word lists.
* Stretch across more than one word ("no way" → "nooooo way").
