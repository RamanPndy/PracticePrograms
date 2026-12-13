
"""Match HTTP paths with a list-backed, n-ary route trie.

Implementation approach:
Each route segment creates or reuses a child node. Nodes store children in a
list, with segment types distinguishing static, dynamic, optional, and wildcard
edges. Matching memoizes depth-first-search states and orders each node's
children by static, dynamic, optional, then wildcard precedence. Route
registrations are indexed separately by method and structural pattern, while
subtree counts support pruning after unregistration.

Complexity overview (P = path length, S = segment count, N = request segment
count, V = reached trie nodes, D = maximum child-list size in reached nodes):
- Child lookup costs O(d) for a node with d children.
- Register/unregister cost O(P + sum(d_i)) over nodes on the route path,
  expected route-index lookup included; auxiliary space is O(P + S).
- Match costs O(P + V * (N + 1) * D log D) in the worst case because each
  memoized state sorts its node's children. Memo space is O(V * (N + 1)).
"""

import threading


class Node(object):
    """One route-prefix node in the n-ary trie.

    Attributes:
        segment: Segment value represented by this node. For parameter nodes,
            this is the original pattern segment, including its parameter name.
        segment_type: Edge kind (``ROOT``, ``STATIC``, ``DYNAMIC``,
            ``OPTIONAL``, or ``WILDCARD``).
        children: Child nodes for all route continuations from this prefix.
        permissions: Permission values registered at this node, indexed by
            HTTP method.
        subtree_routes: Number of active method-and-route registrations at
            this node or below it; used to prune empty branches.
    """

    def __init__(self, segment="", segment_type="ROOT"):
        """Create a node for a route segment. O(1) time and space."""
        self.segment = segment
        self.segment_type = segment_type

        self.children = []

        self.permissions = {}
        self.subtree_routes = 0


class APIRouteMatcher(object):
    """Thread-safe API route registry backed by an n-ary trie.

    Attributes:
        root: Root node shared by every registered route.
        lock: Re-entrant lock protecting route and trie operations.
        routes: ``(HTTP method, structural route)`` to terminal-node index,
            used for duplicate updates and exact unregistration.
    """

    def __init__(self):
        """Initialize an empty matcher. O(1) time and space."""
        self.root = Node()
        self.lock = threading.RLock()
        self.routes = {}

    def _normalize(self, path):
        """Remove query text and split a path into non-empty segments.

        Leading, trailing, and repeated slashes are ignored. Runs in O(P)
        time and space for input length P. Question marks inside parameter
        braces (for example, ``{name?}``) are preserved; question marks outside
        braces begin a query string.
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

    def _parse(self, segment):
        """Return a segment's original value and edge kind in O(1) time.

        Recognizes ``{*name}``, ``{name?}``, and ``{name}``; all other
        segments are static. The value is preserved for trie nodes, though
        route keys later discard parameter names.
        """

        if segment.startswith("{*") and segment.endswith("}"):
            return segment, "WILDCARD"

        if segment.startswith("{") and segment.endswith("?}"):
            return segment, "OPTIONAL"

        if segment.startswith("{") and segment.endswith("}"):
            return segment, "DYNAMIC"

        return segment, "STATIC"

    def _route_key(self, method, segments):
        """Build a method/structure key, ignoring parameter names.

        Static values remain literal; each parameter kind is represented by
        ``"*"`` so differently named parameters with the same structure
        identify the same registration. O(P + S) time and space for path
        length P and S segments.
        """
        parsed = []

        for segment in segments:
            value, kind = self._parse(segment)

            if kind == "STATIC":
                parsed.append((kind, value))
            else:
                # Parameter names do not affect route structure
                parsed.append((kind, "*"))

        return method, tuple(parsed)

    def _find_child(self, node, kind, value):
        """Find a matching child by scanning the node's child list.

        Static children must match both kind and literal value; parameter
        children match by kind. O(d) time and O(1) extra space for d children.
        """

        for child in node.children:
            if child.segment_type == kind:
                if kind != "STATIC" or child.segment == value:
                    return child
        return None

    def _get_or_create_child(self, node, kind, value):
        """Reuse a matching child or append a new one; O(d) time for d children.

        Adds O(1) space only when a child of this kind/value does not exist.
        """

        child = self._find_child(node, kind, value)

        if child is None:
            child = Node(value, kind)
            node.children.append(child)

        return child

    def register(self, method, route_pattern, permission):
        """Register or replace permission for a method and route pattern.

        Uppercases the method, normalizes and parses the pattern, rejects
        non-final wildcards, then walks/creates its trie path under the lock.
        Re-registering the same method and structure updates only its
        permission. Otherwise, it increments subtree counts and stores the
        terminal node. Expected time is O(P + sum(d_i)) for path length P
        and child counts d_i along the route; temporary space is O(P + S).
        """

        method = method.upper()
        segments = self._normalize(route_pattern)

        parsed = [self._parse(s) for s in segments]

        for i, item in enumerate(parsed):
            if item[1] == "WILDCARD" and i != len(parsed) - 1:
                raise ValueError("Wildcard must be final")

        key = self._route_key(method, segments)

        with self.lock:
            if key in self.routes:
                self.routes[key].permissions[method] = permission
                return

            node = self.root
            path = [node]

            for value, kind in parsed:
                node = self._get_or_create_child(node, kind, value)
                path.append(node)

            node.permissions[method] = permission

            for current in path:
                current.subtree_routes += 1

            self.routes[key] = node

    def match(self, method, request_path):
        """Return the matching permission or ``"NO_MATCH"``.

        Searches under the lock, sorting each visited node's children by
        static/dynamic/optional/wildcard priority. Optional edges try
        consuming a request segment before skipping it; wildcard edges check
        their terminal permissions directly. A memo table avoids repeating
        (node, request-index) states. For V reached nodes, N request segments,
        and maximum reached degree D, worst-case time is
        O(P + V * (N + 1) * D log D); memo space is O(V * (N + 1)), plus
        O(P) request normalization and recursion/sorting overhead.
        """

        method = method.upper()
        segments = self._normalize(request_path)

        with self.lock:
            memo = {}

            # Explicit precedence
            priority = {
                "STATIC": 1,
                "DYNAMIC": 2,
                "OPTIONAL": 3,
                "WILDCARD": 4
            }

            def search(node, index):
                """Resolve and memoize one trie-node/request-index state."""

                state = (id(node), index)

                if state in memo:
                    return memo[state]

                if index == len(segments):
                    permission = node.permissions.get(method)
                    if permission is not None:
                        memo[state] = permission
                        return permission

                candidates = sorted(
                    node.children,
                    key=lambda child: priority[child.segment_type]
                )

                for child in candidates:
                    kind = child.segment_type
                    if kind == "STATIC":
                        if index >= len(segments):
                            continue

                        if child.segment != segments[index]:
                            continue

                        result = search(child, index + 1)

                    elif kind == "DYNAMIC":
                        if index >= len(segments):
                            continue

                        result = search(child, index + 1)

                    elif kind == "OPTIONAL":
                        # Consume first, then skip.
                        result = None

                        if index < len(segments):
                            result = search(child, index + 1)

                        if result is None:
                            result = search(child, index)

                    elif kind == "WILDCARD":
                        result = child.permissions.get(method)
                    else:
                        continue

                    if result is not None:
                        memo[state] = result
                        return result

                memo[state] = None
                return None

            result = search(self.root, 0)

            return result if result is not None else "NO_MATCH"

    def unregister(self, method, route_pattern):
        """Remove one method/route registration and prune unused branches.

        Returns ``False`` if the route key is absent and ``True`` after
        deleting its permission and registry entry. The route path is found,
        subtree counts are decremented, and empty child nodes are removed
        bottom-up. Expected time is O(P + sum(d_i)) for path length P and
        child counts d_i along the path; temporary space is O(P + S).
        """

        method = method.upper()
        segments = self._normalize(route_pattern)
        key = self._route_key(method, segments)

        with self.lock:

            if key not in self.routes:
                return False

            node = self.root
            path = [node]

            for segment in segments:

                value, kind = self._parse(segment)

                node = self._find_child(node, kind, value)

                if node is None:
                    return False

                path.append(node)

            del node.permissions[method]
            del self.routes[key]

            for current in path:
                current.subtree_routes -= 1

            # Prune unused branches
            for i in range(len(path) - 1, 0, -1):

                child = path[i]
                parent = path[i - 1]

                if child.subtree_routes > 0:
                    break

                parent.children.remove(child)

            return True

def run_tests():
    """Run focused assertions for matching, precedence, and removal.

    Exercises static/dynamic routes, HTTP methods, wildcards, optional routes,
    misses, and unregistration. Runtime follows the registered/request path
    sizes and the complexity of :meth:`APIRouteMatcher.match`; the matcher
    itself is the test's auxiliary state.
    """
    matcher = APIRouteMatcher()

    matcher.register("GET", "/users/me", "VIEW_SELF")
    matcher.register("GET", "/users/{id}", "VIEW_USER")

    matcher.register(
        "GET", "/users/{id}/orders", "VIEW_ORDERS"
    )

    matcher.register("POST", "/users", "CREATE_USER")

    matcher.register(
        "GET", "/files/{*filepath}", "VIEW_FILES"
    )

    matcher.register(
        "GET", "/products/{category?}", "VIEW_PRODUCTS"
    )

    assert matcher.match("GET", "/users/me") == "VIEW_SELF"

    assert matcher.match("GET", "/users/123") == "VIEW_USER"

    assert matcher.match(
        "GET", "/users/123/orders"
    ) == "VIEW_ORDERS"

    assert matcher.match("POST", "/users") == "CREATE_USER"

    assert matcher.match(
        "GET", "/files/docs/report.pdf"
    ) == "VIEW_FILES"

    assert matcher.match(
        "GET", "/products"
    ) == "VIEW_PRODUCTS"

    assert matcher.match(
        "GET", "/products/electronics"
    ) == "VIEW_PRODUCTS"

    assert matcher.match(
        "DELETE", "/users/123"
    ) == "NO_MATCH"

    assert matcher.unregister("POST", "/users") is True

    assert matcher.match("POST", "/users") == "NO_MATCH"

    print("All tests passed!")

if __name__ == "__main__":
    run_tests()
