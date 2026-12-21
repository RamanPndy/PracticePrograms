# File System Trie: Implementation Details

[`file_system_trie.py`](./file_system_trie.py) represents paths as a trie of
components. Each edge is one directory or file name, rather than a character
from the full path.

## Data structure

Each `TrieNode` contains:

```python
{
    "children": {},       # component name -> TrieNode
    "path_type": None,    # "FILE", "DIRECTORY", or None
    "permission": None
}
```

`path_type is None` means the node is only an intermediate prefix created
while registering a deeper path; it is not itself a registered file or
directory. The root is a `TrieNode` too.

For example, after registering `/company/engineering/report.txt` as a file
and `/company/shared` as a directory, the trie is:

```text
ROOT
└── company                 [unregistered prefix]
    ├── engineering         [unregistered prefix]
    │   └── report.txt      [FILE, permission=READ_REPORT]
    └── shared              [DIRECTORY, permission=LIST_SHARED]
```

The permission is stored on the node for the complete registered path.
Intermediate prefixes do not match unless they are separately registered.

## Path normalization

`_normalize(path)` splits a path on `/` and removes empty components. As a
result, repeated and trailing slashes are ignored; for example,
`//company///shared/` is treated as `company/shared`. Components equal to `.`
or `..` are rejected, and an empty string raises `ValueError`. A slash-only
path normalizes to an empty component list, which refers to the root node.

## Registering paths

`register(path, path_type, permission)`:

1. Accepts only `FILE` or `DIRECTORY`.
2. Normalizes the path into components.
3. Starts at the root and finds or creates one child node per component.
4. Rejects traversal through a node already registered as a file.
5. Rejects changing a node with children into a file.
6. Stores the type and permission on the final node.

Intermediate nodes are created automatically but are not automatically
registered as directories. For example, registering `/a/b.txt` does not make
`/a` match as a directory; register `/a` as a `DIRECTORY` separately if it
should be addressable.

## Exact path matching

`match(path)` follows the component edges from the root. If any component is
missing, it returns `NO_MATCH`. Once it reaches the final node, it returns
`NO_MATCH` if that node has no registered type; otherwise it returns that
node's permission.

This is exact matching, not prefix matching. A registered directory `/a`
does not cause `/a/b` to match unless `/a/b` is also registered.

## Listing files in a directory

`list_files(path)` returns the sorted basenames of files directly inside the
requested directory. It does not recurse into child directories and does not
include directory names. For example, if `/home/user` contains the directory
`documents` and the file `todo.txt`, `list_files("/home/user")` returns
`["todo.txt"]`.

The method traverses to the requested trie node under the lock, then inspects
only that node's immediate children. It selects children whose `path_type` is
`FILE`. A missing or unregistered directory raises `FileNotFoundError`; a
registered file used as the requested directory raises `NotADirectoryError`.
The trie root can be listed as `/` even though it is not registered as a
directory.

## Unregistering and pruning

`unregister(path)` walks the path while keeping a stack of parent nodes and
component names. It returns `False` if the path does not exist as a registered
file or directory. It raises `ValueError` if the target has children, so a
non-empty directory cannot be removed.

After clearing the target node's type and permission, it walks back toward the
root. Any node with no registered type and no children is removed from its
parent. Pruning stops as soon as it reaches a node that is still registered
or still has children, preserving shared prefixes.

## Concurrency

The filesystem object uses a `threading.RLock`. Trie traversal and mutation in
`register`, `match`, and `unregister` happen while holding this lock, so those
operations do not observe partially updated tree state.

## Complexity

Let `P` be the path string length and `S` the number of path components.
Dictionary child lookup is expected `O(1)` per component:

- **Register:** expected `O(P + S)` time, including normalization and path
  traversal. Creating a new path may add up to `O(S)` nodes; normalization
  also uses `O(S)` temporary space.
- **Match:** expected `O(P + S)` time and `O(S)` auxiliary space for the
  normalized components (the trie traversal itself uses `O(1)` extra space).
- **List files:** expected `O(P + S + C)` time, where `C` is the number of
  immediate children of the directory, and `O(S + C)` space for normalized
  components and the sorted result.
- **Unregister:** expected `O(P + S)` time. Its parent stack and bottom-up
  pruning use `O(S)` temporary space.
- **Trie storage:** `O(T)`, where `T` is the number of trie nodes (unique
  path prefixes) represented.
