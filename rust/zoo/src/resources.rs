use aho_corasick::AhoCorasick;
use std::collections::{BTreeMap, HashMap};
use std::sync::LazyLock;

const RAW_APOSTROFAE_PAIRS: &str = include_str!(concat!(env!("OUT_DIR"), "/apostrofae_pairs.json"));

const RAW_OCR_CONFUSIONS: &str = include_str!(concat!(env!("OUT_DIR"), "/ocr_confusions.tsv"));
const RAW_EKKOKIN_HOMOPHONES: &str =
    include_str!(concat!(env!("OUT_DIR"), "/ekkokin_homophones.json"));

/// Replacement pairs used by the Apostrofae glitchling.
pub static APOSTROFAE_PAIR_TABLE: LazyLock<HashMap<char, Vec<(String, String)>>> = LazyLock::new(|| {
    let raw: HashMap<String, Vec<[String; 2]>> = serde_json::from_str(RAW_APOSTROFAE_PAIRS)
        .expect("apostrofae pair table should be valid JSON");
    let mut table: HashMap<char, Vec<(String, String)>> = HashMap::new();
    for (key, pairs) in raw {
        if let Some(ch) = key.chars().next() {
            let entries: Vec<(String, String)> = pairs
                .into_iter()
                .map(|pair| (pair[0].clone(), pair[1].clone()))
                .collect();
            table.insert(ch, entries);
        }
    }
    table
});

/// Each matcher must use the same pattern order as its replacement rules.
pub struct OcrTable {
    pub matcher: AhoCorasick,
    pub rules: Vec<OcrRule>,
}

pub struct OcrRule {
    source: &'static str,
    pub choices: Vec<&'static str>,
    relative_odds: f64,
}

impl OcrRule {
    /// Shift the base odds by the observed odds ratio for this source glyph.
    /// Preserve the original probability and RNG path for uniform rules.
    pub fn probability(&self, rate: f64) -> f64 {
        if rate <= 0.0 || rate.is_nan() {
            return 0.0;
        }
        if self.relative_odds == 1.0 || rate >= 1.0 {
            return rate;
        }
        let weighted = rate * self.relative_odds;
        weighted / (1.0 - rate + weighted)
    }
}

impl OcrTable {
    fn new(mut rules: Vec<OcrRule>) -> Self {
        // Stable tie order preserves pattern indices used for seeded document bias.
        rules.sort_by_key(|rule| std::cmp::Reverse(rule.source.len()));
        let matcher = AhoCorasick::new(rules.iter().map(|rule| rule.source))
            .expect("OCR patterns should build a valid automaton");
        Self { matcher, rules }
    }
}

pub static OCR_DEFAULT: LazyLock<OcrTable> = LazyLock::new(|| {
    let mut rules = Vec::new();
    for line in RAW_OCR_CONFUSIONS.lines() {
        let mut parts = line.split_whitespace();
        let Some(source) = parts.next() else { continue };
        if source.starts_with('#') {
            continue;
        }
        let choices: Vec<_> = parts.collect();
        if !choices.is_empty() {
            rules.push(OcrRule {
                source,
                choices,
                relative_odds: 1.0,
            });
        }
    }
    OcrTable::new(rules)
});

pub static OCR_PLEIAS_PRINT: LazyLock<OcrTable> = LazyLock::new(|| {
    calibrated_ocr_table(include_str!(concat!(env!("OUT_DIR"), "/ocr_pleias_print.json")))
});

pub static OCR_PLEIAS_ARCHIVE: LazyLock<OcrTable> = LazyLock::new(|| {
    calibrated_ocr_table(include_str!(concat!(env!("OUT_DIR"), "/ocr_pleias_archive.json")))
});

fn calibrated_ocr_table(raw: &'static str) -> OcrTable {
    #[derive(serde::Deserialize)]
    struct Counts<'a> {
        seen: usize,
        #[serde(borrow)]
        errors: BTreeMap<&'a str, usize>,
    }

    let rows: BTreeMap<&str, Counts<'_>> =
        serde_json::from_str(raw).expect("invalid Pleias OCR counts");
    let seen: usize = rows.values().map(|row| row.seen).sum();
    let errors: usize = rows.values().flat_map(|row| row.errors.values()).sum();
    let mean_odds = errors as f64 / (seen - errors) as f64;
    let mut rules = Vec::new();
    for (source, row) in rows {
        // A few thousand observations in total. Repeating the borrowed targets
        // lets all profiles use one uniform random draw per substitution.
        let choices: Vec<_> = row
            .errors
            .into_iter()
            .flat_map(|(target, count)| std::iter::repeat_n(target, count))
            .collect();
        let odds = choices.len() as f64 / (row.seen - choices.len()) as f64;
        rules.push(OcrRule {
            source,
            choices,
            relative_odds: odds / mean_odds,
        });
    }
    OcrTable::new(rules)
}

/// Parsed homophone sets for the Wherewolf glitchling.
pub static WHEREWOLF_HOMOPHONE_SETS: LazyLock<Vec<Vec<String>>> = LazyLock::new(|| {
    serde_json::from_str(RAW_EKKOKIN_HOMOPHONES)
        .expect("Wherewolf homophone table should be valid JSON")
});

/// Returns the parsed homophone sets backing the Wherewolf glitchling.
pub fn wherewolf_homophone_sets() -> &'static [Vec<String>] {
    WHEREWOLF_HOMOPHONE_SETS.as_slice()
}

/// Returns the Apostrofae replacement pairs keyed by the straight glyph.
pub fn apostrofae_pairs() -> &'static HashMap<char, Vec<(String, String)>> {
    &APOSTROFAE_PAIR_TABLE
}

#[inline]
pub fn is_whitespace_only(s: &str) -> bool {
    s.chars().all(char::is_whitespace)
}

#[inline]
fn is_word_char(c: char) -> bool {
    c.is_alphanumeric() || c == '_'
}

/// Splits text into alternating word and separator segments while retaining the separators.
pub fn split_with_separators(text: &str) -> Vec<String> {
    // Estimate capacity: roughly one token per 6 characters (average word + separator)
    let estimated_tokens = (text.len() / 6).max(16);
    let mut tokens: Vec<String> = Vec::with_capacity(estimated_tokens);
    let mut last = 0;
    let mut iter = text.char_indices().peekable();

    while let Some((idx, ch)) = iter.next() {
        if ch.is_whitespace() {
            let start = idx;
            let mut end = idx + ch.len_utf8();
            while let Some(&(next_idx, next_ch)) = iter.peek() {
                if next_ch.is_whitespace() {
                    iter.next();
                    end = next_idx + next_ch.len_utf8();
                } else {
                    break;
                }
            }
            tokens.push(text[last..start].to_string());
            tokens.push(text[start..end].to_string());
            last = end;
        }
    }

    if last <= text.len() {
        tokens.push(text[last..].to_string());
    }

    if tokens.is_empty() {
        tokens.push(text.to_string());
    }

    tokens
}

/// Returns the byte bounds of the core token (excluding prefix/suffix punctuation).
pub fn affix_bounds(word: &str) -> Option<(usize, usize)> {
    let mut start_index: Option<usize> = None;
    let mut end_index = 0;

    for (idx, ch) in word.char_indices() {
        if is_word_char(ch) {
            if start_index.is_none() {
                start_index = Some(idx);
            }
            end_index = idx + ch.len_utf8();
        }
    }

    start_index.map(|start| (start, end_index))
}

/// Splits a word into leading punctuation, core token, and trailing punctuation.
pub fn split_affixes(word: &str) -> (String, String, String) {
    match affix_bounds(word) {
        Some((start, end)) => (
            word[..start].to_string(),
            word[start..end].to_string(),
            word[end..].to_string(),
        ),
        None => (word.to_string(), String::new(), String::new()),
    }
}

/// Zero-allocation variant of split_affixes that returns slices into the original string.
///
/// Returns (prefix, core, suffix) where:
/// - prefix: leading punctuation/non-word characters
/// - core: the actual word content
/// - suffix: trailing punctuation/non-word characters
///
/// If the word has no core (all punctuation), returns (word, "", "").
#[inline]
pub fn split_affixes_ref(word: &str) -> (&str, &str, &str) {
    match affix_bounds(word) {
        Some((start, end)) => (&word[..start], &word[start..end], &word[end..]),
        None => (word, "", ""),
    }
}

#[cfg(test)]
mod tests {
    use super::{
        apostrofae_pairs, split_affixes, split_affixes_ref, split_with_separators, OCR_DEFAULT,
        OCR_PLEIAS_ARCHIVE, OCR_PLEIAS_PRINT,
    };

    #[test]
    fn split_with_separators_matches_expected_boundaries() {
        let parts = split_with_separators(" Hello  world\n");
        assert_eq!(
            parts,
            vec![
                "".to_string(),
                " ".to_string(),
                "Hello".to_string(),
                "  ".to_string(),
                "world".to_string(),
                "\n".to_string(),
                "".to_string()
            ]
        );
    }

    #[test]
    fn split_affixes_retains_punctuation() {
        let (prefix, core, suffix) = split_affixes("(hello)!");
        assert_eq!(prefix, "(");
        assert_eq!(core, "hello");
        assert_eq!(suffix, ")!");
    }

    #[test]
    fn split_affixes_ref_matches_owned_variant() {
        let test_cases = ["(hello)!", "world", "...test...", "plain", ""];
        for word in test_cases {
            let (owned_prefix, owned_core, owned_suffix) = split_affixes(word);
            let (ref_prefix, ref_core, ref_suffix) = split_affixes_ref(word);
            assert_eq!(owned_prefix, ref_prefix, "prefix mismatch for '{word}'");
            assert_eq!(owned_core, ref_core, "core mismatch for '{word}'");
            assert_eq!(owned_suffix, ref_suffix, "suffix mismatch for '{word}'");
        }
    }

    #[test]
    fn confusion_table_sorted_by_key_length() {
        assert!(OCR_DEFAULT.rules.windows(2).all(|pair| {
            pair[0].source.len() >= pair[1].source.len()
        }));
    }

    #[test]
    fn pleias_rates_recover_observed_substitution_probabilities() {
        let table = &*OCR_PLEIAS_PRINT;
        let base_rate = 2073.0 / 127854.0;
        let index = table.matcher.find("O").unwrap().pattern().as_usize();
        let rule = &table.rules[index];
        assert!((rule.probability(base_rate) - 232.0 / 1224.0).abs() < 1e-12);
        for rule in table.rules.iter().chain(&OCR_PLEIAS_ARCHIVE.rules) {
            assert!(!rule.choices.is_empty());
            assert!(!rule.choices.contains(&rule.source));
            assert!(rule.relative_odds.is_finite() && rule.relative_odds > 0.0);
            assert_eq!(rule.probability(0.0), 0.0);
            assert_eq!(rule.probability(1.0), 1.0);
        }
    }

    #[test]
    fn apostrofae_pairs_loaded_from_asset() {
        let table = apostrofae_pairs();
        assert!(table.contains_key(&'"'));
        assert!(table.contains_key(&'\''));
        assert!(table.contains_key(&'`'));
        assert!(table.values().all(|entries| !entries.is_empty()));
    }
}
