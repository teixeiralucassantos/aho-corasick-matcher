"""Multi-pattern string matching via the Aho-Corasick automaton,
built from scratch: a trie of every pattern, augmented with failure
links (computed by BFS, Knuth-Morris-Pratt style) so that a mismatch
never restarts the scan from the beginning - the whole text is
scanned exactly once regardless of how many patterns are being
searched for simultaneously."""

from __future__ import annotations

import collections

__all__ = ["AhoCorasick"]


class _Node:
    __slots__ = ("children", "fail", "output")

    def __init__(self) -> None:
        self.children: dict[str, "_Node"] = {}
        self.fail: "_Node | None" = None
        self.output: set[int] = set()  # indices into the matcher's pattern list


class AhoCorasick:
    def __init__(self, patterns: list[str]) -> None:
        if not patterns:
            raise ValueError("patterns must not be empty")
        if any(p == "" for p in patterns):
            raise ValueError("patterns must not include the empty string")

        self.patterns = list(patterns)
        self._root = _Node()
        self._build_trie()
        self._build_failure_links()

    def _build_trie(self) -> None:
        for index, pattern in enumerate(self.patterns):
            node = self._root
            for char in pattern:
                node = node.children.setdefault(char, _Node())
            node.output.add(index)

    def _build_failure_links(self) -> None:
        self._root.fail = self._root
        queue: collections.deque[_Node] = collections.deque()

        # Every direct child of the root fails back to the root
        # itself - there is no shorter proper suffix of a
        # single character to fall back to.
        for child in self._root.children.values():
            child.fail = self._root
            queue.append(child)

        while queue:
            current = queue.popleft()
            for char, child in current.children.items():
                # Walk the current node's own failure chain looking
                # for the longest proper suffix of current's string
                # that can be extended by `char` - this is exactly
                # the KMP failure-function idea, generalized from a
                # single pattern to every pattern in the trie at
                # once.
                fallback = current.fail
                while fallback is not self._root and char not in fallback.children:
                    fallback = fallback.fail
                if char in fallback.children and fallback.children[char] is not child:
                    child.fail = fallback.children[char]
                else:
                    child.fail = self._root

                # Merging the failure target's own output set means
                # a shorter pattern that ends exactly where a longer
                # one also ends (e.g. "she" ending inside "ushers")
                # is never missed just because the automaton's
                # current state corresponds to the longer match.
                child.output |= child.fail.output
                queue.append(child)

    def search(self, text: str) -> list[tuple[int, int, str]]:
        """Returns every occurrence of every pattern in `text`, as
        `(start_index, end_index_exclusive, pattern)` triples, in
        the order their matches end while scanning left to right."""
        matches: list[tuple[int, int, str]] = []
        node = self._root

        for i, char in enumerate(text):
            while node is not self._root and char not in node.children:
                node = node.fail
            node = node.children.get(char, self._root)

            for pattern_index in node.output:
                pattern = self.patterns[pattern_index]
                end = i + 1
                start = end - len(pattern)
                matches.append((start, end, pattern))

        matches.sort()
        return matches
