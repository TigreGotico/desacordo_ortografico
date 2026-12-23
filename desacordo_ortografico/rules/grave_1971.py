"""The 1971/73 removal of the subtonic grave."""
from __future__ import annotations

import re

_SUBTONIC_GRAVE = str.maketrans("èìòù", "eiou")
# Lei 5.765/1971 and Decreto-Lei 32/73 name the derivatives "com o sufixo mente e com os
# sufixos iniciados por z". Only there is à a subtonic vowel: elsewhere it marks a
# contraction (àquele, prà: 1945 Base XXIV) or a homograph (àgora: Base XXVI).
_DERIVED_A = re.compile(r"à(?=\w*(?:mente\b|z[aeiou]))")


def strip_subtonic_grave(word: str) -> str:
    """Remove the grave of a pre-1971 subtonic vowel: 'sòmente'->'somente',
    'cafèzinho'->'cafezinho', 'ràpidamente'->'rapidamente'. The à of a contraction
    ('à', 'àquele') stays. One-way: no rule can put the grave back."""
    return _DERIVED_A.sub("a", word.translate(_SUBTONIC_GRAVE))
