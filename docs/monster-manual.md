# Glitchling Monster Manual

Everybody who lives here, with their stats, their favorite sayings, and what they'll do to a sentence if you let them. Each one has a page of its own with the details.

The outputs are there to give you the idea. What you get will depend on the seed.

---

!!! quote "🐺 Wherewolf"

    === "Stats"

        | Attribute | Value |
        |-----------|-------|
        | **Class** | Homophone Specialist |
        | **Scope** | Word |
        | **Initiative** | Early |
        | **Signature** | Phonetic word substitution |

        **Parameters**

        | Parameter | Type | Default |
        |-----------|------|---------|
        | `rate` | float \| None | 0.02 |
        | `seed` | int \| None | None |

    === "Description"

        *"Homophonic idiolectician. There leased favourite flavour? Orange."*

        Wherewolf swaps words for other words that sound the same. Read the result out loud and there's nothing wrong with it. It's only a mess on the page.

        Good for:

        - Sneaking past spellcheckers
        - Text that started out as speech
        - Finding out whether your model hears the words

    === "Example"

        **Input:**
        ```text
        The knight rode through the night to the castle.
        ```

        **Output:**
        ```text
        The night road through the knight to the castle.
        ```

---

!!! quote "🦒 Hokey"

    === "Stats"

        | Attribute | Value |
        |-----------|-------|
        | **Class** | Character Stretcher |
        | **Scope** | Character |
        | **Initiative** | First |
        | **Signature** | Vowel/consonant elongation |

        **Parameters**

        | Parameter | Type | Default |
        |-----------|------|---------|
        | `rate` | float | 0.3 |
        | `extension_min` | int | 2 |
        | `extension_max` | int | 5 |
        | `word_length_threshold` | int | 6 |
        | `base_p` | float | 0.45 |
        | `seed` | int \| None | None |

    === "Description"

        *"Sooooo excited to meet you! We reeeeeally missed you last week."*

        Hokey gets excited and stretches words out for emphasis. It scores each word on how stretchable it is, finds the part a person would lean on, and then gets carried away.

        Good for:

        - Text that sounds like people typing at their friends
        - Seeing what your tokenizer does with "sooooooo"

    === "Example"

        **Input:**
        ```text
        I found myself transformed in his bed.
        ```

        **Output:**
        ```text
        I fooouuund myself transformed in his bed.
        ```

---

!!! quote "📇 Jargoyle"

    === "Stats"

        | Attribute | Value |
        |-----------|-------|
        | **Class** | Lexical Shifter |
        | **Scope** | Word |
        | **Initiative** | Normal |
        | **Signature** | Dictionary-based word swaps |

        **Parameters**

        | Parameter | Type | Default |
        |-----------|------|---------|
        | `lexemes` | str | "synonyms" |
        | `mode` | JargoyleMode | "drift" |
        | `rate` | float \| None | 0.01 |
        | `seed` | int \| None | None |

    === "Description"

        *"Oh no... The worst person you know just bought a thesaurus..."*

        Jargoyle swaps your words for other words, with no regard for connotation. It comes with a few dictionaries:

        - **synonyms**: the ordinary kind
        - **colors**: colors and their neighbors ("red" → "blue")
        - **corporate**: business jargon, translated ("leverage" → "utilize")
        - **academic**: scholarly vocabulary, translated ("elucidate" → "clarify")
        - **cyberpunk**: neon-drenched slang
        - **lovecraftian**: cosmic horror
        - **custom**: drop any `*.json` into `assets/lexemes/`

        And two modes:

        - **drift**: picks a replacement at random
        - **literal**: always takes the first one

    === "Example"

        **Input:**
        ```text
        The quick fox jumps fast over the lazy dog.
        ```

        **Output (synonyms, drift mode):**
        ```text
        The swift fox leaps rapid over the lazy dog.
        ```

---

!!! quote "🎭 Mim1c"

    === "Stats"

        | Attribute | Value |
        |-----------|-------|
        | **Class** | Visual Deceiver |
        | **Scope** | Character |
        | **Initiative** | Last |
        | **Signature** | Homoglyph substitution |

        **Parameters**

        | Parameter | Type | Default |
        |-----------|------|---------|
        | `rate` | float \| None | 0.02 |
        | `classes` | list[str] \| Literal['all'] \| None | None |
        | `banned_characters` | Collection[str] \| None | None |
        | `mode` | HomoglyphMode \| None | "mixed_script" |
        | `max_consecutive` | int \| None | 3 |
        | `seed` | int \| None | None |

    === "Description"

        *"Breaks your parser by replacing some characters in strings with doppelgangers. Don't worry, this text is clean. ;)"*

        Mim1c swaps characters for homoglyphs, which are different characters that look nearly identical. You'll read right past them. Your string comparisons won't.

        **Substitution Modes:**

        - `single_script` (safest): lookalikes from the same script (Latin→Latin)
        - `mixed_script` (default): other scripts too (Latin↔Cyrillic↔Greek)
        - `compatibility`: same script, plus fullwidth, math alphanumerics and enclosed forms
        - `aggressive`: all of the above

        **Locality Control:**

        `max_consecutive` stops it after 3 in a row by default, so your text doesn't come out looking like a ransom note. Set it to 0 for no limit.

        **Script Affinity:**

        The more alike two scripts look, the more often they get swapped:

        - Latin↔Cyrillic: 0.9
        - Latin↔Greek: 0.8
        - Cyrillic↔Greek: 0.7

        What it's got to work with:

        - Cyrillic lookalikes (а, е, о, р, с, х)
        - Greek lookalikes (Α, Β, Ε, Η, Ι, Κ)
        - Mathematical symbols (ℯ, ℴ, 𝐀, 𝔸)
        - Fullwidth characters (Ａ-Ｚ, ａ-ｚ)
        - Latin Extended forms

        Good for:

        - Finding out whether you really do normalize your Unicode
        - Keyword filters that think they've seen everything
        - Spoofing and mixed-script detection

    === "Example"

        **Input:**
        ```text
        Hello World
        ```

        **Output (mixed_script mode):**
        ```text
        Ηello Wοrld
        ```
        *(H→Η Greek, o→ο Greek)*

        **Output (single_script mode):**
        ```text
        Heɭɭo Worɭd
        ```
        *(l→ɭ Latin Extended)*

        **Output (compatibility mode):**
        ```text
        Ｈello Ｗorld
        ```
        *(H→Ｈ Fullwidth, W→Ｗ Fullwidth)*

---

!!! quote "📝 Pedant"

    === "Stats"

        | Attribute | Value |
        |-----------|-------|
        | **Class** | Linguistic Hypercorrector |
        | **Scope** | Word |
        | **Initiative** | Late |
        | **Signature** | Hypercorrection evolution forms |

        **Parameters**

        | Parameter | Type | Default |
        |-----------|------|---------|
        | `stone` | PedantStone \| str | Hypercorrectite |
        | `seed` | int \| None | None |

    === "Description"

        *"Learned that 'me' is wrong and now overcorrects everywhere."*

        Pedant is a grammar zealot, or so it thinks. Give it an evolution stone and it turns into something with a more specific complaint:

        - **Hypercorrectite** → **Andi**: overcorrects "me" to "I" ("between you and me" → "between you and I")
        - **Unsplittium** → **Infinitoad**: rescues split infinitives that were doing fine ("to boldly go" → "boldly to go")
        - **Coeurite** → **Aetheria**: brings back ligatures (æ) and diaereses (ö)
        - **Curlite** → **Apostrofae**: trades straight quotes for fancy ones
        - **Oxfordium** → **Commama**: insists on the serial comma

        People really do overcorrect like this, and linguists have written about why (Collins 2022, Labov 1966, Angermeyer & Singler 2003).

        Good for:

        - Text that's educated and wrong
        - Ligatures and diacritics in places you didn't expect them

    === "Example"

        **Input:**
        ```text
        Give it to her and me, to boldly go.
        ```

        **Output (Hypercorrectite):**
        ```text
        Give it to her and I, to boldly go.
        ```

        **Output (Unsplittium):**
        ```text
        Give it to her and me, boldly to go.
        ```

---

!!! quote "🕵️ Redactyl"

    === "Stats"

        | Attribute | Value |
        |-----------|-------|
        | **Class** | Information Censor |
        | **Scope** | Word |
        | **Initiative** | Normal |
        | **Signature** | Block character redaction |

        **Parameters**

        | Parameter | Type | Default |
        |-----------|------|---------|
        | `replacement_char` | str | "█" |
        | `rate` | float \| None | 0.025 |
        | `merge_adjacent` | bool | false |
        | `seed` | int | 151 |
        | `unweighted` | bool | false |

    === "Description"

        *"Some things are better left ████████."*

        Redactyl blacks out your words like a FOIA office with something to hide. It goes for the long ones first, since that's where the names and places are.

        You can change the character it uses, have it run neighboring redactions together into one long bar, or tell it to treat every word the same.

        Good for:

        - Fake classified documents
        - Seeing what your model does when it doesn't have all the information

    === "Example"

        **Input:**
        ```text
        The secret meeting occurred at midnight.
        ```

        **Output:**
        ```text
        The ██████ meeting occurred at ████████.
        ```

---

!!! quote "💨 Rushmore"

    === "Stats"

        | Attribute | Value |
        |-----------|-------|
        | **Class** | Chaos Agent |
        | **Scope** | Word |
        | **Initiative** | Normal |
        | **Signature** | Multi-mode word attacks |

        **Parameters**

        | Parameter | Type | Default |
        |-----------|------|---------|
        | `modes` | RushmoreMode \| str \| Iterable | (delete,) |
        | `rate` | float \| None | None |
        | `delete_rate` | float \| None | None |
        | `duplicate_rate` | float \| None | None |
        | `swap_rate` | float \| None | None |
        | `seed` | int \| None | None |
        | `unweighted` | bool | false |

    === "Description"

        *"You shouldn't have waited for the last minute to write that paper, anon. Sure hope everything is in the right place."*

        Rushmore is what happens when you're in a hurry. It has three ways to ruin a sentence:

        - **delete**: drops words
        - **duplicate**: says words twice
        - **swap**: trades neighbors

        Use one, or all of them at once, each with its own rate.

        Good for:

        - First drafts and hasty edits
        - Testing grammar correction
        - Finding out whether your model cares what order the words are in

    === "Example"

        **Input:**
        ```text
        He found himself transformed in his bed.
        ```

        **Output (delete mode):**
        ```text
        He found transformed his bed.
        ```

---

!!! quote "🔍 Scannequin"

    === "Stats"

        | Attribute | Value |
        |-----------|-------|
        | **Class** | OCR Simulator |
        | **Scope** | Document |
        | **Initiative** | Late |
        | **Signature** | Scan artifact injection |

        **Parameters**

        | Parameter | Type | Default |
        |-----------|------|---------|
        | `rate` | float \| None | 0.02 |
        | `seed` | int \| None | None |
        | `profile` | str | "default" |
        | `preset` | str \| None | None |

        The burst, bias and whitespace settings are on [Scannequin's page](glitchlings/scannequin.md#parameters).

    === "Description"

        *"Isn't it weird how the word 'bed' looks like a bed?"*

        Scannequin reads your text the way a scanner would, which is to say badly.

        Try [`profile="pleias_print"`](glitchlings/scannequin.md#low-resolution-print-with-pleias-ocr) for low-resolution print or [`profile="pleias_archive"`](glitchlings/scannequin.md#historical-scans-with-pleias-ocr) for historical documents.

        The default profile covers the classics:

        - `rn` ↔ `m`
        - `cl` ↔ `d`
        - `l` ↔ `1` ↔ `I`
        - `O` ↔ `0`
        - `vv` ↔ `w`

        Good for:

        - Testing whatever cleans up after your OCR
        - Training something that does

    === "Example"

        **Input:**
        ```text
        The brown dog jumped over the wall.
        ```

        **Output:**
        ```text
        The brovvn clog jurnped over the waII.
        ```

---

!!! quote "⌨️ Typogre"

    === "Stats"

        | Attribute | Value |
        |-----------|-------|
        | **Class** | Keyboard Gremlin |
        | **Scope** | Character |
        | **Initiative** | Early |
        | **Signature** | Adjacent-key typos |

        **Parameters**

        | Parameter | Type | Default |
        |-----------|------|---------|
        | `rate` | float \| None | 0.02 |
        | `keyboard` | str | "CURATOR_QWERTY" |
        | `shift_slip_rate` | float | 0.0 |
        | `shift_slip_exit_rate` | float \| None | None |
        | `motor_weighting` | str \| None | "uniform" |
        | `seed` | int \| None | None |

    === "Description"

        *"What a nice word, would be a shame if something happened to it..."*

        Typogre has fat fingers. It hits the key next to the one it wanted, drops letters, doubles them, and loses track of where the spaces go.

        It can type badly on any of these:

        - QWERTY (US, Spanish, Swedish, or the Curator's own)
        - QWERTZ (German)
        - AZERTY (French)
        - Dvorak
        - Colemak

        Good for:

        - Text that looks like a person typed it
        - Testing spellcheckers
        - Noisy training data

    === "Example"

        **Input:**
        ```text
        The quick brown fox jumps.
        ```

        **Output:**
        ```text
        Thr quicl brown gox jumps.
        ```

---

!!! quote "⛓️‍💥 Zeedub"

    === "Stats"

        | Attribute | Value |
        |-----------|-------|
        | **Class** | Invisible Saboteur |
        | **Scope** | Character |
        | **Initiative** | Last |
        | **Signature** | Zero-width character injection |

        **Parameters**

        | Parameter | Type | Default |
        |-----------|------|---------|
        | `rate` | float \| None | 0.02 |
        | `visibility` | str \| None | "glyphless" |
        | `placement` | str \| None | "random" |
        | `max_consecutive` | int \| None | 4 |
        | `characters` | Sequence[str] \| None | None |
        | `seed` | int \| None | None |

    === "Description"

        *"I'm invoking my right to remain silent."*

        Zeedub hides zero-width characters inside your words. The text looks completely normal, but it's full of Unicode ghosts, and your string matching, your tokenizer and your search can all see them.

        The ghosts:

        - `U+200B` Zero Width Space
        - `U+200C` Zero Width Non-Joiner
        - `U+200D` Zero Width Joiner
        - `U+FEFF` Byte Order Mark
        - `U+2060` Word Joiner
        - `U+034F` Combining Grapheme Joiner

        Good for:

        - Unicode handling you've been putting off testing
        - Two strings that look the same and aren't
        - Keyword filters

    === "Example"

        **Input:**
        ```text
        Hello World
        ```

        **Output:**
        ```text
        Hel​lo Wor​ld
        ```
        *(Contains invisible U+200B between characters)*
