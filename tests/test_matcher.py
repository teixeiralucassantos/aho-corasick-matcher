import random

import pytest

from aho_corasick_matcher import AhoCorasick


def _brute_force(text: str, patterns: list[str]) -> list[tuple[int, int, str]]:
    matches = []
    for pattern in patterns:
        start = 0
        while True:
            index = text.find(pattern, start)
            if index == -1:
                break
            matches.append((index, index + len(pattern), pattern))
            start = index + 1
    return sorted(matches)


class TestConstruction:
    def test_empty_pattern_list_raises(self):
        with pytest.raises(ValueError):
            AhoCorasick([])

    def test_an_empty_string_pattern_raises(self):
        with pytest.raises(ValueError):
            AhoCorasick(["a", ""])


class TestSearch:
    def test_a_single_pattern_with_one_occurrence(self):
        ac = AhoCorasick(["needle"])
        assert ac.search("a needle in a haystack") == [(2, 8, "needle")]

    def test_no_occurrences_returns_an_empty_list(self):
        ac = AhoCorasick(["xyz"])
        assert ac.search("hello world") == []

    def test_the_classic_ushers_example(self):
        """The textbook Aho-Corasick example: searching "ushers"
        for {he, she, his, hers} must find "she" (1-4), "he" (2-4,
        nested inside "she"), and "hers" (2-6) - "he" ending inside
        "she" is exactly the case failure-link output-merging exists
        to catch, since the automaton's current state corresponds
        to having just matched the longer "she", not "he" on its
        own."""
        ac = AhoCorasick(["he", "she", "his", "hers"])
        matches = ac.search("ushers")
        assert sorted(matches) == sorted([(1, 4, "she"), (2, 4, "he"), (2, 6, "hers")])

    def test_overlapping_occurrences_of_the_same_pattern_are_all_found(self):
        ac = AhoCorasick(["aa"])
        assert ac.search("aaaa") == [(0, 2, "aa"), (1, 3, "aa"), (2, 4, "aa")]

    def test_a_pattern_that_is_a_prefix_of_another_pattern_is_still_found(self):
        ac = AhoCorasick(["a", "ab"])
        matches = ac.search("ab")
        assert (0, 1, "a") in matches
        assert (0, 2, "ab") in matches

    def test_multiple_disjoint_patterns_in_the_same_text(self):
        ac = AhoCorasick(["cat", "dog"])
        matches = ac.search("a cat and a dog")
        assert (2, 5, "cat") in matches
        assert (12, 15, "dog") in matches


class TestRandomStressAgainstBruteForce:
    def test_many_random_pattern_sets_and_texts_match_brute_force_exactly(self):
        """The strongest available correctness check for a
        hand-written Aho-Corasick implementation: for many
        randomly generated small pattern sets and texts over a
        tiny alphabet (which maximizes overlaps, prefix
        relationships, and failure-link edge cases), every match
        found must exactly equal a dead-simple brute-force scan
        of each pattern independently."""
        rng = random.Random(5)
        alphabet = "abc"
        for _ in range(100):
            patterns = list({
                "".join(rng.choices(alphabet, k=rng.randint(1, 4)))
                for _ in range(rng.randint(1, 5))
            })
            if not patterns:
                continue
            text = "".join(rng.choices(alphabet, k=rng.randint(0, 40)))
            ac = AhoCorasick(patterns)
            assert ac.search(text) == _brute_force(text, patterns)
