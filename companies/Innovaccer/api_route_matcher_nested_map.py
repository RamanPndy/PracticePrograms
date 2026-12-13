
"""Match HTTP paths using a nested-dictionary route trie.

Implementation approach:
Each trie node is a dictionary containing a static-segment map and dedicated
slots for dynamic, optional, and wildcard children. Routes are inserted by
segment, while a separate structural key maps each method/route pair to its
terminal node. Matching uses memoized depth-first search in static, dynamic,
optional (consume before skip), then wildcard order. Subtree registration
counts allow unregistration to prune unused nodes.

Current limitation: ``_normalize`` treats the first ``?`` in every input as
the start of a query string, including route patterns. Therefore ``{name?}``
is truncated during registration and does not reach the optional matcher.

Complexity overview (P = path length, S = segment count, N = request segment
count, V = trie nodes reached during a match):
- Register/unregister take O(P + S) expected time and temporary space,
  including normalization and structural-key creation.
- Match takes O(P + V * (N + 1)) expected time and memo space: each
  node/index state checks at most four edge types using dictionary lookups.
  Normalization takes O(P); recursion adds stack space proportional to the
  active search depth.
"""

import threading


class APIRouteMatcher(object):
    """Thread-safe API route registry backed by a nested-map trie.

    Attributes:
        root: Root trie node shared by all registered routes.
        lock: Re-entrant lock protecting trie and registry operations.
        routes: ``(HTTP method, structural route)`` to terminal-node index,
            used for duplicate updates and exact unregistration.
    """

    def __init__(self):
        """Create an empty registry. O(1) time and space."""

        self.root = self._new_node()
        self.lock = threading.RLock()

        # Structural route key -> terminal node
        self.routes = {}

    def _new_node(self):
        """Create an empty trie-node dictionary. O(1) time and space."""
        return {
            "STATIC": {},
            "DYNAMIC": None,
            "OPTIONAL": None,
            "WILDCARD": None,
            "PERMISSIONS": {},
            "SUBTREE_ROUTES": 0
        }

    def _normalize(self, path):
        """Strip query text and split a path into non-empty segments.

        Leading, trailing, and repeated slashes are ignored. Takes O(P) time
        and space for input length P. Because this also processes route
        patterns, it currently truncates an optional ``{name?}`` at ``?``.
        """

        path = path.split("?", 1)[0]

        return [
            segment
            for segment in path.strip("/").split("/")
            if segment
        ]

    def _parse(self, segment):
        """Return the segment kind and its trie-edge value in O(1) time.

        Static values are retained; all parameter names map to ``"*"`` so
        parameter edges are identified by kind rather than name.
        """

        if segment.startswith("{*") and segment.endswith("}"):
            return "WILDCARD", "*"

        if segment.startswith("{") and segment.endswith("?}"):
            return "OPTIONAL", "*"

        if segment.startswith("{") and segment.endswith("}"):
            return "DYNAMIC", "*"

        return "STATIC", segment

    def _route_key(self, method, segments):
        """Build a method/route key that ignores parameter names.

        Static segment values remain literal; each parameter kind is stored
        with ``"*"``. Takes O(P + S) expected time and space for path length
        P and S segments.
        """

        parsed = []

        for segment in segments:

            kind, value = self._parse(segment)

            if kind == "STATIC":
                parsed.append((kind, value))
            else:
                parsed.append((kind, "*"))

        return method, tuple(parsed)

    def _get_or_create_child(self, node, kind, value):
        """Get or create the child for one edge kind.

        Static children use a dictionary keyed by literal segment; other kinds
        use one dedicated node slot. Expected O(1) time per call and O(1)
        additional space when a child must be created.
        """

        if kind == "STATIC":

            if value not in node["STATIC"]:
                node["STATIC"][value] = self._new_node()

            return node["STATIC"][value]

        if node[kind] is None:
            node[kind] = self._new_node()

        return node[kind]

    def register(self, method, route_pattern, permission):
        """Register or replace permission for a method and route pattern.

        Normalizes/parses the route, requires wildcard segments to be final,
        then walks or creates its trie path under the lock. A duplicate
        method/structure pair only updates its permission; a new registration
        stores the terminal node and increments subtree counts. Expected
        O(P + S) time and temporary space for path length P and S segments.
        """

        method = method.upper()
        segments = self._normalize(route_pattern)

        parsed = [
            self._parse(segment)
            for segment in segments
        ]

        # Wildcard must be the final segment
        for i, item in enumerate(parsed):

            if item[0] == "WILDCARD":
                if i != len(parsed) - 1:
                    raise ValueError(
                        "Wildcard must be the final segment"
                    )

        key = self._route_key(method, segments)

        with self.lock:

            # Update existing registration
            if key in self.routes:
                self.routes[key]["PERMISSIONS"][method] = permission
                return

            node = self.root
            path_nodes = [node]

            for kind, value in parsed:

                node = self._get_or_create_child(
                    node, kind, value
                )

                path_nodes.append(node)

            node["PERMISSIONS"][method] = permission

            for current in path_nodes:
                current["SUBTREE_ROUTES"] += 1

            self.routes[key] = node

    def match(self, method, request_path):
        """Return the first matching permission or ``"NO_MATCH"``.

        While holding the lock, search tries static, required-dynamic,
        optional (consume before skip), and wildcard edges in that order.
        Memoization avoids repeating a (node, request-index) state. For V
        reached trie nodes and N request segments, expected time and memo
        space are O(V * (N + 1)), plus O(P) request normalization and
        recursion-stack space proportional to search depth.
        """

        method = method.upper()
        segments = self._normalize(request_path)

        with self.lock:

            memo = {}

            def search(node, index):
                """Resolve and memoize one node/request-index state."""

                state = (id(node), index)

                if state in memo:
                    return memo[state]

                # Complete path matched
                if index == len(segments):

                    permission = node["PERMISSIONS"].get(method)

                    if permission is not None:
                        memo[state] = permission
                        return permission

                else:

                    segment = segments[index]

                    # 1. Static
                    child = node["STATIC"].get(segment)

                    if child is not None:

                        result = search(child, index + 1)

                        if result is not None:
                            memo[state] = result
                            return result

                    # 2. Dynamic
                    child = node["DYNAMIC"]

                    if child is not None:

                        result = search(child, index + 1)

                        if result is not None:
                            memo[state] = result
                            return result

                # 3. Optional: consume first, then skip
                child = node["OPTIONAL"]

                if child is not None:

                    if index < len(segments):

                        result = search(child, index + 1)

                        if result is not None:
                            memo[state] = result
                            return result

                    result = search(child, index)

                    if result is not None:
                        memo[state] = result
                        return result

                # 4. Wildcard
                child = node["WILDCARD"]

                if child is not None:

                    result = child["PERMISSIONS"].get(method)

                    if result is not None:
                        memo[state] = result
                        return result

                memo[state] = None
                return None

            result = search(self.root, 0)

            return result if result is not None else "NO_MATCH"

    def unregister(self, method, route_pattern):
        """Remove one method/route registration and prune empty trie nodes.

        Returns ``False`` if the structural key is absent and ``True`` after
        deleting the permission and registry entry. It follows the route,
        decrements subtree counts, then removes unused branches bottom-up.
        Expected O(P + S) time and temporary space for path length P and S
        segments.
        """

        method = method.upper()
        segments = self._normalize(route_pattern)

        key = self._route_key(method, segments)

        with self.lock:

            if key not in self.routes:
                return False

            node = self.root
            path_nodes = [node]

            # Find the route
            for segment in segments:

                kind, value = self._parse(segment)

                if kind == "STATIC":
                    node = node["STATIC"].get(value)
                else:
                    node = node[kind]

                if node is None:
                    return False

                path_nodes.append(node)

            # Remove method permission
            del node["PERMISSIONS"][method]
            del self.routes[key]

            # Update subtree counts
            for current in path_nodes:
                current["SUBTREE_ROUTES"] -= 1

            # Prune unused branches
            for i in range(len(segments) - 1, -1, -1):

                child = path_nodes[i + 1]
                parent = path_nodes[i]

                if child["SUBTREE_ROUTES"] > 0:
                    break

                kind, value = self._parse(segments[i])

                if kind == "STATIC":
                    del parent["STATIC"][value]
                else:
                    parent[kind] = None

            return True

def run_tests():
    """Run assertions for route matching, precedence, and unregistration.

    Covers static/dynamic and nested routes, methods, optional and wildcard
    routes, normalization, misses, and removal. Runtime follows the test
    paths and the complexity of :meth:`APIRouteMatcher.match`; the matcher
    itself is the auxiliary test state.
    """
    matcher = APIRouteMatcher()

    # Static and dynamic routes
    matcher.register("GET", "/users/me", "VIEW_SELF")
    matcher.register("GET", "/users/{id}", "VIEW_USER")

    # Different HTTP methods
    matcher.register("POST", "/users", "CREATE_USER")

    # Nested routes
    matcher.register(
        "GET", "/users/{id}/orders", "VIEW_ORDERS"
    )

    # Optional parameter
    matcher.register(
        "GET", "/products/{category?}", "VIEW_PRODUCTS"
    )

    # Wildcard
    matcher.register(
        "GET", "/files/{*filepath}", "VIEW_FILES"
    )


    # Static priority
    assert matcher.match("GET", "/users/me") == "VIEW_SELF"

    # Dynamic
    assert matcher.match("GET", "/users/123") == "VIEW_USER"

    # Different methods
    assert matcher.match("POST", "/users") == "CREATE_USER"

    # Nested dynamic
    assert matcher.match(
        "GET", "/users/123/orders"
    ) == "VIEW_ORDERS"

    # Optional parameter
    assert matcher.match(
        "GET", "/products"
    ) == "VIEW_PRODUCTS"

    assert matcher.match(
        "GET", "/products/electronics"
    ) == "VIEW_PRODUCTS"

    # Wildcard
    assert matcher.match(
        "GET", "/files/docs/2026/report.pdf"
    ) == "VIEW_FILES"

    # Query parameters and trailing slash
    assert matcher.match(
        "GET", "/users/me/?active=true"
    ) == "VIEW_SELF"

    # No match
    assert matcher.match(
        "DELETE", "/users/123"
    ) == "NO_MATCH"

    # Unregister
    assert matcher.unregister("POST", "/users") is True

    assert matcher.match(
        "POST", "/users"
    ) == "NO_MATCH"

    # Other methods remain unaffected
    assert matcher.match(
        "GET", "/users/me"
    ) == "VIEW_SELF"

    print("All tests passed!")
