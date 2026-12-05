"""Deterministic, regular orthographic transforms (the regex-able rules).

These are the transforms that do *not* need a lexicon: Greek-digraph simplification
(1911), the open/closed nasal-vowel alternation (PT<->BR), the AO1990 accent drops,
trema abolition, month lowercasing and the AO1990 prefix joins.

Each function takes and returns a **lowercase** word; case restoration is handled by
:func:`tokens.apply_to_words`, which also tokenises the text. Each module holds the
rules of one reform or one step. Each function is documented as *reversible* (a clean
inverse exists) or *one-way* (the inverse is ambiguous and must be resolved by a lexicon
upstream).
"""
