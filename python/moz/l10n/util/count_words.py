# Copyright Mozilla Foundation
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from __future__ import annotations

import re
import unicodedata

from moz.l10n.model import Message, Pattern, PatternMessage

# Matches any unicode letter, except for Chinese, Japanese, Korean and Vietnamese characters.
IS_LETTER = re.compile(
    r"(?!["
    r"\u4E00-\u9FFF"  # CJK Unified Ideographs - https://www.unicode.org/charts/PDF/U4E00.pdf
    r"\u3040-\u309F"  # Hiragana - https://www.unicode.org/charts/PDF/U3040.pdf
    r"])\w"
)

# Matches any unicode numeric character.
IS_NUMERIC = re.compile(r"\d")

# Matches the katakana unicode range.
IS_KATAKANA = re.compile(
    r"\u30A0-\u30FF"
)  # Katakana - https://www.unicode.org/charts/PDF/U30A0.pdf


def is_letter(char: str) -> bool:
    """
    Returns True if the character is a non-CJK letter.
    """
    return IS_LETTER.match(char) is not None


def is_numeric(char: str) -> bool:
    """
    Returns True if the character is a unicode numeric.
    """
    return IS_NUMERIC.match(char) is not None


def is_mid_punctuation(char: str) -> bool:
    """
    Returns True if the character is a non-paired punctuation.
    """
    category = unicodedata.category(char)
    if category == "Pc" or category == "Pd" or category == "Po":
        return True
    return False


def is_katakana(char: str) -> bool:
    """
    Returns True if the character is a Japanese Katakana.
    """
    return IS_KATAKANA.match(char) is not None


def is_actual_word(word: str) -> bool:
    """
    Returns True if the word has several characters, or only one but it is a letter or number.
    """
    if len(word) == 0:
        return False

    if len(word) == 1:
        category = unicodedata.category(word[0])
        if (
            category.startswith("L")
            or category.startswith("M")
            or category.startswith("N")
        ):
            return True
        return False

    return True


def break_words(input: str):
    """
    Breaks a string into words.

    This runs a very simplified version of the Word_Break rules of the
    Unicode Text Segmentation standard:
    https://www.unicode.org/reports/tr29/#WB_Rule_Macros

    Words are here defined as anything that either has more than 1 character,
    or has only 1 character that is either a letter or a number.
    """
    if len(input) == 0:
        return []

    # Mark where the strings should be broken into words.
    breaks = [False] * len(input)
    for i, current in enumerate(input):
        if i == 0:
            breaks[i] = True
        else:
            previous = input[i - 1]
            if previous == "\r" and current == "\n":
                breaks[i] = False
            elif previous in ("\n", "\r"):
                breaks[i] = True
            elif current in ("\n", "\r"):
                breaks[i] = True
            elif is_letter(previous) and is_letter(current):
                breaks[i] = False
            elif is_letter(previous) and is_mid_punctuation(current):
                breaks[i] = False
            elif is_mid_punctuation(previous) and is_letter(current):
                breaks[i] = False
            elif is_numeric(previous) and is_numeric(current):
                breaks[i] = False
            elif is_numeric(previous) and is_letter(current):
                breaks[i] = False
            elif is_letter(previous) and is_numeric(current):
                breaks[i] = False
            elif is_mid_punctuation(previous) and is_numeric(current):
                breaks[i] = False
            elif is_numeric(previous) and is_mid_punctuation(current):
                breaks[i] = False
            elif is_katakana(previous) and is_katakana(current):
                breaks[i] = False
            else:
                breaks[i] = True

    # Extract words from the string based on the breaks.
    words = []
    i = 0
    for j, do_break in enumerate(breaks):
        if do_break:
            if j:
                words.append(input[i:j])
            i = j
    words.append(input[i:])

    # Filter out words that are not actually words.
    actual_words = [word for word in words if is_actual_word(word)]
    return actual_words


def count_words_in_string(input: str) -> int:
    """
    Count the approximate number of words in a string.
    """
    words = break_words(input)
    return len(words)


def _count_words_in_pattern(pattern: Pattern) -> int:
    """
    Returns the approximate count of words in the string elements of a Pattern.
    """
    return sum(count_words_in_string(s) for s in pattern if isinstance(s, str))


def count_words(message: Message) -> int:
    """
    Count the approximate number of words in a Message.

    This takes the string elements of a Message (excluding expressions, markup, etc.),
    then breaks them into words, and returns the number of actual words in those strings.
    """
    if message.is_empty():
        return 0

    if isinstance(message, PatternMessage):
        return _count_words_in_pattern(message.pattern)
    else:
        return sum(_count_words_in_pattern(p) for p in message.variants.values())
