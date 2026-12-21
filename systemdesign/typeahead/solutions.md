# Typeahead Trie: Implementation Details

[`typeahead_trie.py`](./typeahead_trie.py) implements a character-based trie
for prefix search. Each edge represents one character, and complete words are
marked at their final node.

## Data structure

Each `TrieNode` contains:

```python
{
    "children": {},  # character -> TrieNode
    "is_end": False  # whether a word ends at this node
}
```

For example, inserting `apple`, `apply`, and `apt` creates shared nodes for
their common prefix:

```text
ROOT
└── a
    └── p
        ├── p
        │   └── l
        │       ├── e [word ends: apple]
        │       └── y [word ends: apply]
        └── t [word ends: apt]
```

The `is_end` flag is necessary because one word can be a prefix of another.
For example, if both `app` and `apple` are inserted, the node after the second
`p` is a word-ending node and also has a child for `l`.

## Inserting a word

`insert(word)` lowercases the input and walks its characters from the root.
For each character it follows the matching child, creating a `TrieNode` when
that edge does not exist. It sets `is_end` on the final node.

Inserting an empty string is a no-op. Inserting a word more than once does not
create duplicate results because a node stores a boolean end marker.

## Searching by prefix

`search(prefix, limit=10)`:

1. Returns an empty list if `limit` is zero or negative.
2. Lowercases the prefix and follows its characters from the root.
3. Returns an empty list if any prefix character has no matching edge.
4. Recursively collects words beneath the prefix node, stopping when it has
   collected `limit` results.

Child characters are visited in sorted order, so results are returned in
lexicographic order, not by popularity or insertion order. An empty prefix
starts at the root and can return words from the whole trie, subject to the
limit. Returned words are lowercase because that is how they are stored.

For the inserted words `apple`, `application`, `apply`, `apt`, `bat`, and
`ball`, `search("app", 2)` returns:

```text
["apple", "application"]
```

## Deleting a word

`delete(word)` lowercases the word and recursively follows its characters.
If the terminal node is not marked as a complete word, deletion returns
`False`. Otherwise, it clears `is_end`.

As the recursive calls return, child nodes that are no longer word endings and
have no children are removed. This prunes nodes used only by the deleted word
while preserving shared prefixes and any longer words.

The recursive boolean is used as a pruning signal, but it is also returned from
`delete()`. Consequently, it does not reliably mean “the word was deleted”:
deleting a word whose prefix is shared returns `False` even though the word
was removed. For example, deleting `apple` while `application` and `apply`
remain returns `False`; a subsequent search confirms `apple` is gone. The
current demo comment expecting `True` for that call does not match the actual
result. Deleting the empty string returns `False`.

## Complexity

Let `L` be the word length, `P` the prefix length, and `V` the number of trie
nodes visited while collecting results.

- **Insert:** `O(L)` time; creates at most `O(L)` nodes.
- **Find prefix:** `O(P)` expected time using dictionary child lookup.
- **Search collection:** visits trie nodes until it has found the limit or
  exhausted the matching subtree. At each visited node, children are sorted,
  costing `O(d log d)` for `d` children; constructing returned strings also
  takes time proportional to their lengths.
- **Delete:** `O(L)` time and `O(L)` recursion-stack space.
- **Trie storage:** `O(T)`, where `T` is the number of distinct character
  prefixes represented by nodes across all inserted words.

The implementation is case-insensitive by lowercasing words and prefixes. It
does not preserve original capitalization, rank suggestions, or synchronize
concurrent operations.
