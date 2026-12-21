"""Match HTTP request paths against registered route patterns.

Implementation approach:
Routes are normalized into path segments and stored in a trie. Each trie node
keeps separate edges for static, required-dynamic, optional, and wildcard
segments, so matching can try those edge types in priority order without
scanning every registered route. Optional segments are matched with a
memoized depth-first search because each one can either consume a request
segment or be skipped. Registrations and removals update subtree counts so
unused trie branches can be pruned.

Complexity overview (S = number of route segments, N = request segments,
V = trie nodes reached during a match):
- Register and unregister take O(S + P) expected time and temporary space,
  including normalization and route-key processing for path length P.
- Match takes O(V * (N + 1)) time and memo space in the worst case due to
  memoized (trie-node, request-index) states. Path normalization takes O(P).
"""

import threading

class TrieNode(object):
    """One route-prefix node in the matcher trie.

    Attributes:
        static_children: Static segment text mapped to the next trie node.
        dynamic_child: Child for a required ``{name}`` segment, if present.
        optional_child: Child for an optional ``{name?}`` segment, if present.
        wildcard_child: Child for a final ``{*name}`` segment, if present.
        permissions: Permission values registered at this terminal node,
            indexed by HTTP method.
        subtree_routes: Number of active method-and-route registrations at
            this node or below it; used to prune empty branches.
    """

    def __init__(self):
        """Initialize an empty trie node. O(1) time and space."""
        self.static_children = {} # Static segment text -> child node
        self.dynamic_child = None # Child for a required ``{name}`` segment, if present.
        self.optional_child = None # Child for an optional ``{name?}`` segment, if present.
        self.wildcard_child = None # Child for a final ``{*name}`` segment, if present.

        self.permissions = {} # HTTP method -> permission value

        # Number of active route registrations in this subtree
        self.subtree_routes = 0


class APIRouteMatcher(object):
    """Thread-safe route registry backed by a segment trie.

    Attributes:
        root: Root node shared by all registered routes.
        lock: Re-entrant lock protecting registry and trie reads/writes.
        routes: ``(HTTP method, parsed route structure)`` to terminal-node
            index, used for duplicate updates and exact unregistration.
    """

    def __init__(self):
        """Create an empty registry. O(1) time and space."""
        self.root = TrieNode()
        self.lock = threading.RLock()

        # (HTTP method, structural route) -> terminal node
        self.routes = {}

    def _normalize(self, path):
        """Strip query text and split a path into non-empty segments.

        Leading, trailing, and repeated slashes are ignored. Runs in O(P)
        time and space, where P is the path length. Question marks inside
        parameter braces (for example, ``{name?}``) are preserved; question
        marks outside braces begin a query string.
        """
        brace_depth = 0
        normalized = []

        for char in path:
            if char == "{":
                brace_depth += 1
                normalized.append(char)
            elif char == "}":
                brace_depth = max(0, brace_depth - 1)
                normalized.append(char)
            elif char == "?" and brace_depth == 0:
                break
            else:
                normalized.append(char)

        path = "".join(normalized)
        return [s for s in path.strip("/").split("/") if s]

    def _parse_segment(self, segment):
        """Classify a segment as static, dynamic, optional, or wildcard.

        Parameter names are intentionally replaced by ``"*"`` because
        matching depends on segment kind, not the name. O(C) time and O(1)
        additional space, where C is the segment length.
        """

        if segment.startswith("{*") and segment.endswith("}"):
            return ("wildcard", "*")

        if segment.startswith("{") and segment.endswith("?}"):
            return ("optional", "*")

        if segment.startswith("{") and segment.endswith("}"):
            return ("dynamic", "*")

        return ("static", segment)

    def _parse_route(self, segments):
        """Parse all segments in a route; O(S) time and space."""
        return [self._parse_segment(s) for s in segments]

    def _get_child(self, node, kind, value):
        """Return the matching edge's child, creating it when needed.

        Static edges are keyed by their literal value; each non-static kind
        has at most one edge from a node. Expected O(1) time and space per
        call, excluding allocation of a new child node.
        """
        if kind == "static":

            if value not in node.static_children:
                node.static_children[value] = TrieNode()

            return node.static_children[value]

        elif kind == "dynamic":

            if node.dynamic_child is None:
                node.dynamic_child = TrieNode()

            return node.dynamic_child

        elif kind == "optional":

            if node.optional_child is None:
                node.optional_child = TrieNode()

            return node.optional_child

        elif kind == "wildcard":

            if node.wildcard_child is None:
                node.wildcard_child = TrieNode()

            return node.wildcard_child

        raise ValueError("Invalid segment type")

    def register(self, method, route_pattern, permission):
        """Register or replace a method's permission for a route pattern.

        The method is uppercased, the pattern is parsed, and wildcard
        segments are required to be final. Under the lock, an existing
        method/structure pair has only its permission updated; otherwise,
        the trie path is created and each node's subtree count is incremented.
        Expected O(S + P) time and O(S + P) temporary space for S segments
        and path length P (including normalization and parsing).
        """
        method = method.upper()
        segments = self._normalize(route_pattern)
        parsed = self._parse_route(segments)

        # Wildcard must be the final segment
        for i in range(len(parsed)):
            if parsed[i][0] == "wildcard":
                if i != len(parsed) - 1:
                    raise ValueError(
                        "Wildcard must be the final segment"
                    )

        key = (method, tuple(parsed))

        with self.lock:
            # Update existing registration
            if key in self.routes:
                self.routes[key].permissions[method] = permission # Update the permission for the existing route
                return

            node = self.root
            path_nodes = [node]

            for kind, value in parsed:
                node = self._get_child(node, kind, value)
                path_nodes.append(node)

            node.permissions[method] = permission

            for current in path_nodes:
                current.subtree_routes += 1

            self.routes[key] = node

    def match(self, method, request_path):
        """Return the first matching permission, or ``"NO_MATCH"``.

        Search is performed while holding the lock. At each node it tries
        static, required-dynamic, optional (consume before skip), then
        wildcard edges. A memo table avoids repeating a search state
        identified by trie node and request-segment index. For V reached trie
        nodes and N request segments, worst-case time and memo space are
        O(V * (N + 1)), plus O(P) to normalize a request path of length P.
        """
        method = method.upper()
        segments = self._normalize(request_path)

        with self.lock:

            memo = {}

            def search(node, index):
                """Search one memoized node/index state; see match complexity."""

                state = (id(node), index)

                if state in memo:
                    return memo[state]

                # All request segments consumed
                if index == len(segments):

                    permission = node.permissions.get(method)

                    if permission is not None:
                        memo[state] = permission
                        return permission

                else:

                    segment = segments[index]

                    # 1. Static: highest priority
                    child = node.static_children.get(segment)

                    if child is not None:

                        result = search(child, index + 1)

                        if result is not None:
                            memo[state] = result
                            return result

                    # 2. Required dynamic
                    if node.dynamic_child is not None:

                        result = search(
                            node.dynamic_child,
                            index + 1
                        )

                        if result is not None:
                            memo[state] = result
                            return result

                # 3. Optional parameter
                if node.optional_child is not None:

                    if index < len(segments):

                        # First consume optional segment
                        result = search(
                            node.optional_child,
                            index + 1
                        )

                        if result is not None:
                            memo[state] = result
                            return result

                    # Then skip optional segment
                    result = search(
                        node.optional_child,
                        index
                    )

                    if result is not None:
                        memo[state] = result
                        return result

                # 4. Wildcard: lowest priority
                if node.wildcard_child is not None:

                    result = node.wildcard_child.permissions.get(
                        method
                    )

                    if result is not None:
                        memo[state] = result
                        return result

                memo[state] = None
                return None

            result = search(self.root, 0)

            if result is None:
                return "NO_MATCH"

            return result

    def unregister(self, method, route_pattern):
        """Remove one method/route registration and prune unused trie nodes.

        Returns ``False`` if the exact registration is absent and ``True``
        after removal. It follows the parsed route to its terminal node,
        deletes that method's permission and registry key, decrements subtree
        counts, then prunes empty branches bottom-up. Expected O(S + P) time
        and O(S + P) temporary space for S segments and path length P.
        """
        method = method.upper()
        segments = self._normalize(route_pattern)
        parsed = self._parse_route(segments)

        key = (method, tuple(parsed))

        with self.lock:

            if key not in self.routes:
                return False

            node = self.root
            path = [node]

            # Find the registered route
            for kind, value in parsed:

                if kind == "static":
                    node = node.static_children.get(value)

                elif kind == "dynamic":
                    node = node.dynamic_child

                elif kind == "optional":
                    node = node.optional_child

                elif kind == "wildcard":
                    node = node.wildcard_child

                if node is None:
                    return False

                path.append(node)

            # Delete only the requested HTTP method
            del node.permissions[method]
            del self.routes[key]

            # Update subtree counts
            for current in path:
                current.subtree_routes -= 1

            # Remove unused Trie branches
            for i in range(len(parsed) - 1, -1, -1):

                parent = path[i]
                child = path[i + 1]

                if child.subtree_routes > 0:
                    break

                kind, value = parsed[i]

                if kind == "static":
                    del parent.static_children[value]

                elif kind == "dynamic":
                    parent.dynamic_child = None

                elif kind == "optional":
                    parent.optional_child = None

                elif kind == "wildcard":
                    parent.wildcard_child = None

            return True


def run_tests():
    """Run focused assertions for route matching and unregistration.

    Covers static/dynamic priority, methods, optional and wildcard segments,
    normalization, misses, and removal. Runtime is proportional to the paths
    and registrations exercised, including the match complexity documented
    on :meth:`APIRouteMatcher.match`; auxiliary storage is the test registry.
    """
    matcher = APIRouteMatcher()

    # Static and dynamic
    matcher.register("GET", "/users/me", "VIEW_SELF")
    matcher.register("GET", "/users/{id}", "VIEW_USER")

    # Different HTTP methods
    matcher.register("POST", "/users", "CREATE_USER")
    matcher.register("DELETE", "/users", "DELETE_USERS")

    # Optional parameter
    matcher.register(
            "GET",
            "/products",
            "VIEW_PRODUCTS"
        )

    matcher.register(
        "GET",
        "/products/{category?}",
        "VIEW_PRODUCT_CATEGORY"
    )

    # Optional parameter in the middle
    matcher.register(
        "GET",
        "/invoices/{id?}/history",
        "VIEW_ORDERS"
    )

    # Wildcard
    matcher.register(
        "GET",
        "/files/{*filepath}",
        "VIEW_FILES"
    )

    # Static priority
    assert matcher.match("GET", "/users/me") == "VIEW_SELF"

    # Dynamic
    assert matcher.match("GET", "/users/123") == "VIEW_USER"

    # HTTP methods
    assert matcher.match("POST", "/users") == "CREATE_USER"
    assert matcher.match("DELETE", "/users") == "DELETE_USERS"

    # Optional parameter
    assert matcher.match("GET", "/products") == "VIEW_PRODUCTS"

    assert matcher.match(
        "GET", "/products/electronics"
    ) == "VIEW_PRODUCT_CATEGORY"

    # Optional parameter in the middle
    assert matcher.match(
        "GET", "/invoices/history"
    ) == "VIEW_ORDERS"

    assert matcher.match(
        "GET", "/invoices/123/history"
    ) == "VIEW_ORDERS"

    # Wildcard
    assert matcher.match(
        "GET", "/files/report.pdf"
    ) == "VIEW_FILES"

    assert matcher.match(
        "GET", "/files/docs/2026/report.pdf"
    ) == "VIEW_FILES"

    # Query parameters and trailing slash
    assert matcher.match(
        "GET", "/users/me/?active=true"
    ) == "VIEW_SELF"

    # No match
    assert matcher.match(
        "PUT", "/users"
    ) == "NO_MATCH"

    # Unregister
    assert matcher.unregister("POST", "/users") is True

    assert matcher.match(
        "POST", "/users"
    ) == "NO_MATCH"

    # DELETE must remain
    assert matcher.match(
        "DELETE", "/users"
    ) == "DELETE_USERS"

    # Non-existing route
    assert matcher.unregister("PUT", "/users") is False

    print("All tests passed!")


if __name__ == "__main__":
    run_tests()
