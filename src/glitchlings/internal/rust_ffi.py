"""Centralized Rust FFI operations module.

This module is the **single entry point** for all Rust FFI calls in the codebase.
All glitchling transformations that delegate to Rust must go through this module.

**Design Philosophy:**

This module is explicitly *impure* - it loads and invokes compiled Rust functions
which are stateful operations. By centralizing all FFI here:

1. Pure modules (validation.py, transforms.py, rng.py) never import Rust
2. The Rust dependency is explicit and traceable
3. Testing can mock this module to verify Python-only paths
4. Side effects from FFI are isolated to one location

**Usage Pattern:**

    # In a glitchling module (e.g., typogre.py)
    from glitchlings.internal.rust_ffi import keyboard_typo_rust

    def fatfinger(text: str, rate: float, ...) -> str:
        # ... validation and setup ...
        return keyboard_typo_rust(text, rate, layout, seed)

See AGENTS.md "Functional Purity Architecture" for full details.
"""

from __future__ import annotations

from typing import Any, Literal, Mapping, Sequence, cast

from .rust import get_rust_operation, load_rust_module, resolve_seed

__all__ = [
    # Seed resolution
    "resolve_seed",
    # Orchestration operations
    "plan_operations_rust",
    "compose_operations_rust",
    "build_pipeline_rust",
    "RustPipeline",
    # Character-level operations
    "keyboard_typo_rust",
    "slip_modifier_rust",
    "swap_homoglyphs_rust",
    "ocr_artifacts_rust",
    "inject_zero_widths_rust",
    "stretch_word_rust",
    # Word-level operations
    "delete_random_words_rust",
    "reduplicate_words_rust",
    "swap_adjacent_words_rust",
    "redact_words_rust",
    "substitute_lexeme_rust",
    "list_lexeme_dictionaries_rust",
    "list_bundled_lexeme_dictionaries_rust",
    "is_bundled_lexeme_rust",
    "substitute_homophones_rust",
    # Grammar operations
    "apply_grammar_rule_rust",
]


# ---------------------------------------------------------------------------
# Type Aliases
# ---------------------------------------------------------------------------

# Orchestration types
PlanResult = list[tuple[int, int]]
PipelineDescriptor = Mapping[str, Any]


# ---------------------------------------------------------------------------
# Pipeline wrapper
# ---------------------------------------------------------------------------


class RustPipeline:
    """Thin wrapper around the compiled Rust Pipeline class."""

    def __init__(
        self,
        descriptors: Sequence[PipelineDescriptor],
        master_seed: int,
        *,
        include_only_patterns: Sequence[str] | None = None,
        exclude_patterns: Sequence[str] | None = None,
    ) -> None:
        module = load_rust_module()
        pipeline_cls = getattr(module, "Pipeline")
        include_patterns_list = (
            list(include_only_patterns) if include_only_patterns is not None else None
        )
        exclude_patterns_list = list(exclude_patterns) if exclude_patterns is not None else None
        self._pipeline = pipeline_cls(
            list(descriptors), int(master_seed), include_patterns_list, exclude_patterns_list
        )

    def run(self, text: str) -> str:
        return cast(str, self._pipeline.run(text))

    def run_batch(self, texts: Sequence[str]) -> list[str]:
        """Process multiple texts in parallel.

        Releases the GIL and processes all texts concurrently using rayon.
        Results are returned in the same order as inputs.

        Args:
            texts: Sequence of text strings to process.

        Returns:
            List of corrupted texts in the same order as inputs.
        """
        return cast(list[str], self._pipeline.run_batch(list(texts)))


# ---------------------------------------------------------------------------
# Orchestration Operations
# ---------------------------------------------------------------------------


def plan_operations_rust(
    specs: Sequence[Mapping[str, Any]],
    master_seed: int,
) -> PlanResult:
    """Invoke Rust orchestration planner.

    Args:
        specs: Sequence of operation specifications with name/scope/order.
        master_seed: Master seed for deterministic ordering.

    Returns:
        List of (index, derived_seed) tuples defining execution order.
    """
    plan_fn = get_rust_operation("plan_operations")
    plan = plan_fn(specs, int(master_seed))
    return [(int(index), int(seed)) for index, seed in plan]


def compose_operations_rust(
    text: str,
    descriptors: Sequence[PipelineDescriptor],
    master_seed: int,
    *,
    include_only_patterns: Sequence[str] | None = None,
    exclude_patterns: Sequence[str] | None = None,
) -> str:
    """Execute a sequence of operations through the Rust pipeline.

    Args:
        text: Input text to transform.
        descriptors: Pipeline descriptors for each operation.
        master_seed: Master seed for determinism.
        include_only_patterns: Regex patterns limiting mutations to matching spans.
        exclude_patterns: Regex patterns that should not be modified.

    Returns:
        Transformed text.
    """
    pipeline = RustPipeline(
        descriptors,
        int(master_seed),
        include_only_patterns=include_only_patterns,
        exclude_patterns=exclude_patterns,
    )
    return pipeline.run(text)


def build_pipeline_rust(
    descriptors: Sequence[PipelineDescriptor],
    master_seed: int,
    *,
    include_only_patterns: Sequence[str] | None = None,
    exclude_patterns: Sequence[str] | None = None,
) -> RustPipeline:
    """Instantiate a Rust pipeline for reuse across calls."""
    return RustPipeline(
        descriptors,
        master_seed,
        include_only_patterns=include_only_patterns,
        exclude_patterns=exclude_patterns,
    )


# ---------------------------------------------------------------------------
# Character-Level Operations
# ---------------------------------------------------------------------------


def keyboard_typo_rust(
    text: str,
    rate: float,
    layout: Mapping[str, Sequence[str]],
    seed: int,
    *,
    shift_slip_rate: float | None = None,
    shift_slip_exit_rate: float | None = None,
    shift_map: Mapping[str, str] | None = None,
    motor_weighting: str | None = None,
) -> str:
    """Introduce keyboard typos via Rust.

    Args:
        text: Input text.
        rate: Probability of corrupting each character.
        layout: Keyboard neighbor mapping.
        seed: Deterministic seed.
        shift_slip_rate: Probability of entering a shifted burst before fat-fingering.
        shift_slip_exit_rate: Probability of releasing shift during a burst.
        shift_map: Mapping of unshifted -> shifted keys for the active layout.
        motor_weighting: Weighting mode for error sampling ('uniform', 'wet_ink',
            'hastily_edited').

    Returns:
        Text with simulated typing errors.
    """
    fn = get_rust_operation("keyboard_typo")
    return cast(
        str,
        fn(
            text,
            rate,
            layout,
            seed,
            shift_slip_rate,
            shift_slip_exit_rate,
            shift_map,
            motor_weighting,
        ),
    )


def slip_modifier_rust(
    text: str,
    enter_rate: float,
    exit_rate: float,
    shift_map: Mapping[str, str],
    seed: int | None,
) -> str:
    """Apply a modifier slippage burst using Rust.

    Args:
        text: Input text.
        enter_rate: Probability of starting a shift burst.
        exit_rate: Probability of ending a burst once started.
        shift_map: Mapping of unshifted -> shifted characters.
        seed: Deterministic seed.

    Returns:
        Text with modifier slippage applied.
    """
    fn = get_rust_operation("slip_modifier")
    return cast(str, fn(text, enter_rate, exit_rate, shift_map, seed))


def swap_homoglyphs_rust(
    text: str,
    rate: float,
    classes: list[str] | Literal["all"] | None,
    banned: list[str] | None,
    seed: int,
    mode: str | None = None,
    max_consecutive: int | None = None,
) -> str:
    """Replace characters with homoglyphs via Rust.

    Args:
        text: Input text.
        rate: Probability of swapping each character.
        classes: Homoglyph classes to use, or "all".
        banned: Characters to never replace with.
        seed: Deterministic seed.
        mode: Substitution mode - "single_script", "mixed_script", "compatibility", or "aggressive".
        max_consecutive: Maximum consecutive substitutions (locality control).

    Returns:
        Text with homoglyph substitutions.
    """
    fn = get_rust_operation("swap_homoglyphs")
    return cast(str, fn(text, rate, classes, banned, seed, mode, max_consecutive))


def ocr_artifacts_rust(
    text: str,
    rate: float,
    seed: int,
    *,
    burst_enter: float | None = None,
    burst_exit: float | None = None,
    burst_multiplier: float | None = None,
    bias_k: int | None = None,
    bias_beta: float | None = None,
    space_drop_rate: float | None = None,
    space_insert_rate: float | None = None,
    profile: str = "default",
) -> str:
    """Introduce OCR-like artifacts via Rust with research-backed enhancements.

    This operation simulates OCR errors using three research-backed features:

    **Burst Model (Kanungo et al., 1994)**
    Real document defects are spatially correlated. Uses an HMM to create
    error clusters simulating smudges, folds, or degraded scan regions.

    **Document-Level Bias (UNLV-ISRI, 1995)**
    Documents scanned under the same conditions show consistent error patterns.
    Randomly selects K confusion patterns and amplifies their selection probability.

    **Whitespace Errors (Smith, 2007; ICDAR)**
    Models OCR segmentation failures that cause word merges/splits.

    Args:
        text: Input text.
        rate: Base probability of introducing artifacts.
        seed: Deterministic seed.
        burst_enter: Probability of entering harsh (high-error) state (default 0.0).
        burst_exit: Probability of exiting harsh state (default 0.3).
        burst_multiplier: Rate multiplier in harsh state (default 3.0).
        bias_k: Number of confusion patterns to amplify (default 0 = disabled).
        bias_beta: Amplification factor for biased patterns (default 2.0).
        space_drop_rate: Probability of dropping a space (default 0.0).
        space_insert_rate: Probability of inserting a spurious space (default 0.0).
        profile: Named confusion table and weighting scheme.

    Returns:
        Text with simulated OCR errors.

    References:
        - Kanungo et al. (1994) - Nonlinear Global and Local Document Degradation Models
        - Rice et al. / UNLV-ISRI Annual Tests (1995)
        - Smith (2007) - Tesseract OCR architecture
        - ICDAR Robust Reading Competitions
    """
    fn = get_rust_operation("ocr_artifacts")
    return cast(
        str,
        fn(
            text,
            rate,
            seed,
            burst_enter,
            burst_exit,
            burst_multiplier,
            bias_k,
            bias_beta,
            space_drop_rate,
            space_insert_rate,
            profile,
        ),
    )


def inject_zero_widths_rust(
    text: str,
    rate: float,
    characters: list[str],
    seed: int | None,
    *,
    visibility: str | None = None,
    placement: str | None = None,
    max_consecutive: int | None = None,
) -> str:
    """Inject zero-width characters via Rust.

    Args:
        text: Input text.
        rate: Probability of injection between characters.
        characters: Palette of zero-width characters to use.
        seed: Deterministic seed.
        visibility: Visibility mode ('glyphless', 'with_joiners', 'semi_visible').
        placement: Placement mode ('random', 'grapheme_boundary', 'script_aware').
        max_consecutive: Maximum consecutive insertions (0 for unlimited).

    Returns:
        Text with injected zero-width characters.
    """
    fn = get_rust_operation("inject_zero_widths")
    return cast(str, fn(text, rate, characters, seed, visibility, placement, max_consecutive))


def stretch_word_rust(
    text: str,
    rate: float,
    extension_min: int,
    extension_max: int,
    word_length_threshold: int,
    base_p: float,
    seed: int | None,
) -> str:
    """Extend expressive segments via Rust.

    Args:
        text: Input text.
        rate: Selection rate for candidate words.
        extension_min: Minimum extra repetitions.
        extension_max: Maximum extra repetitions.
        word_length_threshold: Preferred max word length.
        base_p: Base probability for sampler.
        seed: Deterministic seed.

    Returns:
        Text with extended expressive segments.
    """
    fn = get_rust_operation("stretch_word")
    return cast(
        str,
        fn(text, rate, extension_min, extension_max, word_length_threshold, base_p, seed),
    )


# ---------------------------------------------------------------------------
# Word-Level Operations
# ---------------------------------------------------------------------------


def delete_random_words_rust(
    text: str,
    rate: float,
    unweighted: bool,
    seed: int,
) -> str:
    """Delete random words via Rust.

    Args:
        text: Input text.
        rate: Probability of deleting each word.
        unweighted: If True, use uniform selection; else weight by length.
        seed: Deterministic seed.

    Returns:
        Text with words deleted.
    """
    fn = get_rust_operation("delete_random_words")
    return cast(str, fn(text, rate, unweighted, seed))


def reduplicate_words_rust(
    text: str,
    rate: float,
    unweighted: bool,
    seed: int,
) -> str:
    """Reduplicate random words via Rust.

    Args:
        text: Input text.
        rate: Probability of duplicating each word.
        unweighted: If True, use uniform selection; else weight by length.
        seed: Deterministic seed.

    Returns:
        Text with words duplicated.
    """
    fn = get_rust_operation("reduplicate_words")
    return cast(str, fn(text, rate, unweighted, seed))


def swap_adjacent_words_rust(
    text: str,
    rate: float,
    seed: int,
) -> str:
    """Swap adjacent words via Rust.

    Args:
        text: Input text.
        rate: Probability of swapping adjacent word pairs.
        seed: Deterministic seed.

    Returns:
        Text with adjacent words swapped.
    """
    fn = get_rust_operation("swap_adjacent_words")
    return cast(str, fn(text, rate, seed))


def redact_words_rust(
    text: str,
    replacement: str,
    rate: float,
    merge: bool,
    unweighted: bool,
    seed: int,
) -> str:
    """Redact random words via Rust.

    Args:
        text: Input text.
        replacement: Character to replace word characters with.
        rate: Probability of redacting each word.
        merge: If True, merge adjacent redactions.
        unweighted: If True, use uniform selection; else weight by length.
        seed: Deterministic seed.

    Returns:
        Text with words redacted.
    """
    fn = get_rust_operation("redact_words")
    return cast(str, fn(text, replacement, rate, merge, unweighted, seed))


def substitute_lexeme_rust(
    text: str,
    lexemes: str,
    mode: str,
    rate: float,
    seed: int | None,
) -> str:
    """Apply dictionary-based word substitution via Rust.

    Args:
        text: Input text.
        lexemes: Name of the dictionary to use (colors, synonyms, corporate, academic, cyberpunk,
            lovecraftian, or any custom dictionary discovered in the lexemes directory).
        mode: Substitution mode ("literal" or "drift").
        rate: Probability of transforming each matching word.
        seed: Deterministic seed (only used for "drift" mode).

    Returns:
        Text with word substitutions applied.
    """
    fn = get_rust_operation("substitute_lexeme")
    return cast(str, fn(text, lexemes, mode, rate, seed))


def list_lexeme_dictionaries_rust() -> list[str]:
    """List available lexeme dictionaries.

    Returns:
        List of dictionary names available for Jargoyle.
    """
    fn = get_rust_operation("list_lexeme_dictionaries")
    return cast(list[str], fn())


def list_bundled_lexeme_dictionaries_rust() -> list[str]:
    """List bundled (built-in) lexeme dictionaries embedded at compile time.

    Returns:
        List of dictionary names that are embedded in the Rust binary.
    """
    fn = get_rust_operation("list_bundled_lexeme_dictionaries")
    return cast(list[str], fn())


def is_bundled_lexeme_rust(name: str) -> bool:
    """Check if a lexeme dictionary name refers to a bundled dictionary.

    Args:
        name: Name of the lexeme dictionary to check.

    Returns:
        True if the dictionary is bundled (embedded), False otherwise.
    """
    fn = get_rust_operation("is_bundled_lexeme")
    return cast(bool, fn(name))


def substitute_homophones_rust(
    text: str,
    rate: float,
    weighting: str,
    seed: int | None,
) -> str:
    """Substitute words with homophones via Rust.

    Args:
        text: Input text.
        rate: Probability of substituting each word.
        weighting: Weighting mode for selection.
        seed: Deterministic seed.

    Returns:
        Text with homophone substitutions.
    """
    fn = get_rust_operation("substitute_homophones")
    return cast(str, fn(text, rate, weighting, seed))


# ---------------------------------------------------------------------------
# Grammar Operations
# ---------------------------------------------------------------------------


def apply_grammar_rule_rust(
    text: str,
    *,
    stone: str,
    seed: int,
) -> str:
    """Apply grammar rule transformation via Rust.

    Args:
        text: Input text.
        stone: Grammar rule label defining transformation type.
        seed: Deterministic seed.

    Returns:
        Text with grammar transformation applied.
    """
    fn = get_rust_operation("apply_grammar_rule")
    return cast(str, fn(text, stone=stone, seed=seed))
