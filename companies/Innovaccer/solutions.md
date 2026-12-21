# API Route Matcher: Trie Solution

This solution stores API routes in a segment-based trie. A trie is a tree in
which each edge represents one part of a key. Here, each edge represents one
URL path segment, such as `users` or `{id}`.

## Route segments

The matcher splits a path on `/`, ignoring empty segments, trailing slashes,
and query strings. It classifies each segment as:

| Segment | Meaning | Example |
| --- | --- | --- |
| Static | Must match the literal text | `users` |
| Dynamic | Matches one path segment | `{id}` |
| Optional | May consume one segment or be skipped | `{category?}` |
| Wildcard | Matches the rest of the path; must be final | `{*filepath}` |

For example, `/users/{id}/orders` becomes three trie edges:
`STATIC(users) -> DYNAMIC({id}) -> STATIC(orders)`.

## What the trie looks like

After registering these routes:

```text
GET  /users/me                 -> VIEW_SELF
GET  /users/{id}               -> VIEW_USER
GET  /users/{id}/orders        -> VIEW_ORDERS
POST /users                    -> CREATE_USER
GET  /files/{*filepath}        -> VIEW_FILES
GET  /products/{category?}     -> VIEW_PRODUCTS
```

The trie is approximately:

```text
ROOT
├── STATIC "users"                 [POST -> CREATE_USER]
│   ├── STATIC "me"                [GET  -> VIEW_SELF]
│   └── DYNAMIC "{id}"             [GET  -> VIEW_USER]
│       └── STATIC "orders"        [GET  -> VIEW_ORDERS]
├── STATIC "files"
│   └── WILDCARD "{*filepath}"    [GET  -> VIEW_FILES]
└── STATIC "products"
    └── OPTIONAL "{category?}"    [GET  -> VIEW_PRODUCTS]
```

Permissions are stored on the node where a route ends, indexed by HTTP method.
That allows `/users` to have a `POST` permission while also being a prefix of
other `GET` routes.

## How registration works

`register(method, route_pattern, permission)` performs these steps:

1. Uppercase the method and normalize the route into segments.
2. Classify each segment and reject a wildcard unless it is the final segment.
3. Starting at the root, find or create one child for each segment.
4. Store the permission on the final node under the HTTP method.
5. Record the route structure for duplicate updates and removal.

Common prefixes are shared. In the example above, all three `/users` routes
reuse the same `STATIC "users"` node rather than storing three independent
copies of that prefix.

## How matching works

`match(method, request_path)` normalizes the request path and searches the
trie from the root. At each node it checks possible child edges in this
precedence order:

1. Static
2. Dynamic
3. Optional
4. Wildcard

A static edge is followed only when its text equals the current request
segment. A dynamic edge consumes exactly one segment. An optional edge tries
consuming a segment first and then tries skipping it. A final wildcard returns
its permission for the remaining path. The search memoizes `(node, segment
index)` states so the optional-edge branches do not repeat the same work.

For example, `GET /users/123/orders` follows:

```text
ROOT -> "users" -> {id} -> "orders"
```

At the final node, the matcher finds `GET -> VIEW_ORDERS`. If no valid path
ends at a node with a permission for the requested method, it returns
`NO_MATCH`.

## Why use a trie here?

- **Avoid scanning every registered route:** Matching follows branches that
  correspond to the request's segments instead of comparing the request with
  every full route pattern.
- **Reuse shared prefixes:** Routes such as `/users/me` and `/users/{id}`
  share their `/users` node.
- **Represent route semantics directly:** Static, dynamic, optional, and
  wildcard segments are distinct edge types, making precedence and matching
  rules explicit.
- **Support method-specific results:** A terminal node can hold permissions
  for multiple HTTP methods.
- **Support efficient route maintenance:** The route index identifies an
  existing registration, and subtree counts help prune unused nodes when a
  route is unregistered.

## Complexity

Let `P` be the path string length, `S` the number of route segments, `N` the
number of request segments, `V` the number of trie nodes visited during a
match, and `D` the largest child-list size among those nodes.

- **Registration:** `O(P + sum(d_i))`, where `d_i` is the child count at each
  node on the route path. This implementation uses a list for children, so
  finding an existing child scans that list.
- **Matching:** Worst case `O(P + V * (N + 1) * D log D)`. The matcher sorts
  each visited node's children by precedence and memoizes node/index states.
- **Space:** The trie uses space proportional to the registered route
  segments, plus the route index. A match uses `O(P)` normalization space and
  up to `O(V * (N + 1))` memo space.

The n-ary trie implementation is in
[`api_route_matcher_n_ary_tree.py`](./api_route_matcher_n_ary_tree.py).

## Nested-map trie implementation

The nested-map version in
[`api_route_matcher_nested_map.py`](./api_route_matcher_nested_map.py) uses the
same route model and matching precedence, but represents each trie node as a
dictionary instead of a list of child-node objects.

Each node has this shape:

```python
{
    "STATIC": {},          # literal segment -> child node
    "DYNAMIC": None,       # child for {name}
    "OPTIONAL": None,      # child for {name?}
    "WILDCARD": None,      # child for final {*name}
    "PERMISSIONS": {},     # HTTP method -> permission
    "SUBTREE_ROUTES": 0
}
```

For the same example routes, the logical tree is:

```text
ROOT node
└── STATIC["users"] -> node [PERMISSIONS: POST -> CREATE_USER]
    ├── STATIC["me"] -> node [PERMISSIONS: GET -> VIEW_SELF]
    └── DYNAMIC -> node [PERMISSIONS: GET -> VIEW_USER]
        └── STATIC["orders"] -> node [PERMISSIONS: GET -> VIEW_ORDERS]
```

The `STATIC` dictionary lets the matcher look up the next literal segment
directly. The other segment kinds use one dedicated child slot on the node.
Permissions and subtree counts are kept in the same node dictionary.

### Register and match

Registration normalizes and parses the route, then walks the tree. For a
static segment it looks up or creates `node["STATIC"][segment]`; for a
dynamic, optional, or wildcard segment it uses `node[kind]`. The permission is
stored in the terminal node's `PERMISSIONS` dictionary under the uppercase
HTTP method.

Matching follows the request segments and checks static, dynamic, optional,
then wildcard edges. Static and dynamic edges consume one request segment.
Optional edges are tried both consuming and skipping a segment, and memoized
`(node, segment index)` states avoid repeating those searches. A matching
terminal node returns the permission for the requested method; otherwise the
result is `NO_MATCH`.

### Why use the nested map?

- Static edges use dictionary lookup rather than scanning a list of children.
- The four edge kinds are explicit in the node shape, making matching and
  route insertion straightforward.
- Shared prefixes and method-specific permissions work the same way as in
  the list-backed trie.
- Subtree counts and the structural route index support removal and pruning.

For this implementation, registration and unregistration take expected
`O(P + S)` time, where `P` is the path-string length and `S` is the number of
segments. A match takes expected `O(P + V * (N + 1))` time and memo space,
where `N` is the request segment count and `V` is the number of reached trie
nodes. This avoids scanning or sorting a child list at each visited node.

### Current optional-route limitation

The nested-map implementation currently strips a path at its first `?` in
`_normalize()`. Since that helper also processes route patterns,
`/products/{category?}` is truncated before the optional segment can be
parsed. The nested-map version therefore does not currently implement the
optional-route behavior its matcher otherwise describes. The list-backed
version's normalizer preserves `?` inside parameter braces.
