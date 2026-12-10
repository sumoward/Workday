import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from workday import find_ladder, load_dictionary

FIXTURE = Path(__file__).resolve().parents[1] / "resources" / "test.txt"


class TestDictionary(unittest.TestCase):
    def test_utf8_bom_whitespace_and_duplicates(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "words.txt"
            path.write_text("  cat \r\n\r\ncat\r\n café \r\n", encoding="utf-8-sig")
            self.assertEqual(load_dictionary(path), {"cat", "café"})


class TestWordLadder(unittest.TestCase):
    def test_original_puzzle_routes(self):
        words = load_dictionary(FIXTURE)
        for expected in (
            "cat -> cot -> cog -> dog",
            "pint -> pent -> peat -> prat -> pray",
            "fire -> fare -> care -> carp -> camp",
        ):
            route = expected.split(" -> ")
            with self.subTest(start=route[0], end=route[-1]):
                self.assertEqual(find_ladder(words, route[0], route[-1]), route)

    def test_shortest_route_wins_over_a_longer_alternative(self):
        words = ["aaa", "aba", "abb", "bbb", "caa", "cca", "ccb", "cbb", "aba"]
        self.assertEqual(find_ladder(iter(words), "aaa", "bbb"), ["aaa", "aba", "abb", "bbb"])

    def test_equal_shortest_routes_are_deterministic(self):
        words = ("ab", "aa", "bb", "ba")
        self.assertEqual(find_ladder(words, "aa", "bb"), ["aa", "ba", "bb"])

    def test_identical_words(self):
        self.assertEqual(find_ladder({"cat"}, "cat", "cat"), ["cat"])

    def test_invalid_endpoints(self):
        for start, end in (("xxxxx", "yyyyy"), ("xxxxx", "xxxxx"), ("cat", "yyyyy")):
            with self.subTest(start=start, end=end), self.assertRaisesRegex(
                ValueError, "is not in the dictionary"
            ):
                find_ladder({"cat"}, start, end)

    def test_disconnected_words_and_different_lengths(self):
        words = {"cat", "cot", "dog", "cats"}
        for end in ("dog", "cats"):
            with self.subTest(end=end):
                self.assertIsNone(find_ladder(words, "cat", end))

    def test_case_and_unicode(self):
        words = {"Cat", "cat", "cât"}
        self.assertEqual(find_ladder(words, "Cat", "cât"), ["Cat", "cat", "cât"])
        self.assertEqual(find_ladder(words, "cât", "Cat"), ["cât", "cat", "Cat"])

    def test_patterns_do_not_collide_across_positions(self):
        self.assertIsNone(find_ladder({"*a", "a*"}, "*a", "a*"))
