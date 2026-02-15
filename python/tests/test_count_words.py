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

from unittest import TestCase

from moz.l10n.model import CatchallKey, Expression, PatternMessage, SelectMessage
from moz.l10n.util.count_words import count_words, count_words_in_string


class TestCountWordsInString(TestCase):
    def test_numbers(self):
        assert count_words_in_string("one 2.0 3,123 words") == 4
        assert count_words_in_string("Room A3") == 2

    def test_multiline(self):
        assert (
            count_words_in_string("""
hello,
World!
""")
            == 2
        )

    def test_latin_languages(self):
        assert count_words_in_string("Je vous salue") == 3
        assert count_words_in_string(" Why, hello there! ") == 3
        assert count_words_in_string("Hallo!! Ich liebe  whitespaces") == 4
        assert count_words_in_string("Je m’appelle Jean-Marc") == 4

        # This could be improved to count each invidual words in "out-of-the-box"
        assert count_words_in_string("Thinking out-of-the-box") == 2

    def test_japanese(self):
        assert count_words_in_string("ご挨拶") == 3

        # This next one has 2 katakana following each others, which count as single word.
        # It could be improved a lot more with specific logic for the Japanese language,
        # but I decided it was out of scope for this exercise.
        assert count_words_in_string("私はパテが好きです") == 8

    def test_chinese(self):
        assert count_words_in_string("嘿你") == 2
        assert count_words_in_string("我喜欢吃") == 4

    def test_arabic(self):
        assert count_words_in_string("تحياتي يا صديقي العزيز.") == 4
        assert count_words_in_string("أحب الباتيه") == 2

    def test_cyrilic(self):
        assert count_words_in_string("Χαιρετισμούς, αγαπητέ μου φίλε.") == 4
        assert count_words_in_string("γεια σου") == 2

    def test_multiple(self):
        # This is not ideal as the Japanese word should probably be counted as one, but that
        # would require implementing a dictionary of known words and it out of scope for now.
        assert (
            count_words_in_string("bonjour, hello, 你好, Γειά σου, こんにちは, สวัสดี")
            == 15
        )


class TestCountWords(TestCase):
    def test_empty_message(self):
        assert count_words(PatternMessage([])) == 0
        assert count_words(PatternMessage([""])) == 0
        assert count_words(PatternMessage(["", ""])) == 0

        assert (
            count_words(
                SelectMessage(
                    declarations={},
                    selectors=(),
                    variants={
                        ("x",): [],
                        ("y",): [""],
                        (CatchallKey(),): ["", ""],
                    },
                )
            )
            == 0
        )

    def test_pattern_message(self):
        assert count_words(PatternMessage(["Проблема при подключении к серверу."])) == 5
        assert count_words(PatternMessage(["Уикъытехыныр егъэжьагъ"])) == 2
        assert (
            count_words(PatternMessage(pattern=["из", "Уикъытехыныр егъэжьагъ"])) == 3
        )
        assert (
            count_words(
                PatternMessage(pattern=["hello", Expression("name"), "how are you?"])
            )
            == 4
        )

    def test_select_message(self):
        assert (
            count_words(
                SelectMessage(
                    declarations={},
                    selectors=(),
                    variants={
                        ("one",): ["one word"],
                        ("zero",): ["no words"],
                        (CatchallKey(),): ["many words"],
                    },
                )
            )
            == 6
        )

        assert (
            count_words(
                SelectMessage(
                    declarations={},
                    selectors=(),
                    variants={
                        ("alpha",): ["something", "cool"],
                        ("beta",): ["bonsoir"],
                        ("gamma",): [""],
                        (CatchallKey(),): ["!#()*"],
                    },
                )
            )
            == 3
        )
