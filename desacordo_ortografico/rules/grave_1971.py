"""The 1971/73 removal of the subtonic grave."""
from __future__ import annotations


_SUBTONIC_GRAVE = str.maketrans("èìòù", "eiou")


def strip_subtonic_grave(word: str) -> str:
    """Remove the grave of a pre-1971 subtonic vowel: 'sòmente'->'somente',
    'cafèzinho'->'cafezinho'. The crasis 'à'/'às' stays. One-way: no rule can put the
    grave back."""
    return word.translate(_SUBTONIC_GRAVE)
