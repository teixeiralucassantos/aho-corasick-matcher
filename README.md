# aho-corasick-matcher

Multi-pattern string matching via the Aho-Corasick automaton, built
entirely from scratch: a trie of every pattern, augmented with
failure links computed by BFS (a Knuth-Morris-Pratt-style idea
generalized to many patterns at once), so the text is scanned
exactly once no matter how many patterns are being searched for
simultaneously.

## Decisions worth knowing

- **A node's `output` set merges in its failure target's own
  output set at build time**, not just its own directly-matched
  patterns. This is what correctly finds "he" ending inside "she"
  in the classic `{he, she, his, hers}` example against `"ushers"`:
  the automaton's current state after matching "she" doesn't
  separately "know" it also just matched "he" unless that shorter
  match's output was merged in ahead of time - checked directly in
  a dedicated test against that exact textbook example.
- **Failure links are computed by BFS from the root, level by
  level** - a node's failure link always points to a *shorter*
  string than the node itself, so every failure link needed to
  compute a node's own can only be correctly known once every
  shallower node has already been processed. Doing this with plain
  recursion or a depth-first order would risk reading a failure
  link before it was actually set.
- **An empty pattern (`""`) is explicitly rejected at construction.**
  An empty pattern would conceptually "match" at every single
  position in any text, which has no sensible place in this output
  model (a zero-length match range) and is also almost certainly a
  caller mistake rather than an intended search target.

## Usage

```python
from aho_corasick_matcher import AhoCorasick

matcher = AhoCorasick(["he", "she", "his", "hers"])
matcher.search("ushers")
# [(1, 4, 'she'), (2, 4, 'he'), (2, 6, 'hers')]
```

## Tests

`pytest` (9 tests) plus an end-to-end demo: a content filter
flagging banned words in a message (including a word embedded inside
a longer one), and 15 heavily overlapping short patterns searched
against a 2000-character random text, cross-checked exactly against
a brute-force scan.

- `test_the_classic_ushers_example` is the direct regression
  coverage for the output-merging decision described above - the
  single most well-known edge case in Aho-Corasick, used precisely
  because it's easy to get subtly wrong.
- `test_many_random_pattern_sets_and_texts_match_brute_force_exactly`
  and the demo's 2000-character stress check are the strongest
  available correctness check: a wrong failure link would show up
  immediately as a missing or spurious match against the brute-force
  reference.

## Known limitations

- Pattern matching is case-sensitive and operates on raw Unicode
  code points; there is no built-in case-insensitive or
  normalization-aware mode.
- The entire automaton is built once at construction from a fixed
  pattern list; there is no way to add or remove a pattern from an
  existing `AhoCorasick` instance without rebuilding it from scratch.
