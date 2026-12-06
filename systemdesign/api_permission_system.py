"""Exact-path API permission checks backed by a Trie.

Each path segment is a Trie edge, so a permission for ``/users`` does not
accidentally match ``/users-admin``. A terminal node stores the roles allowed
for each HTTP method. ``*`` can be used as a method or role wildcard.

For a path of S segments, grant/check/revoke take O(S) average time, plus the
cost of set operations. Storage is O(T + P), where T is the number of Trie
nodes and P is the total number of stored role-method grants.
"""

from collections import defaultdict
from urllib.parse import urlsplit


class PermissionNode:
    """Trie node for one API path segment and its child segments."""

    def __init__(self):
        # Segment -> next node. Dict lookup follows one path segment per step.
        self.children = {}
        # HTTP method -> roles allowed at this exact path.
        self.permissions = defaultdict(set)


class APIPermissionTrie:
    """Grant, revoke, and check role permissions for exact API paths."""

    def __init__(self):
        """Create the root node; it represents the path before any segments."""
        self.root = PermissionNode()

    @staticmethod
    def _normalize(path):
        """Return path segments, ignoring query strings and trailing slashes.

        Intuition: route identity should come from the URL path, not query
        parameters. Logic: parse the URL, require an absolute path, and discard
        empty segments so leading, repeated, and trailing slashes are handled
        consistently. The root path is represented by an empty segment list.
        """
        parsed_path = urlsplit(path).path
        if not parsed_path.startswith("/"):
            raise ValueError("API path must be absolute and start with '/'")
        return [segment for segment in parsed_path.split("/") if segment]

    @staticmethod
    def _normalize_method(method):
        """Normalize HTTP methods so lookups are case-insensitive."""
        method = method.strip().upper()
        if not method:
            raise ValueError("HTTP method cannot be empty")
        return method

    def grant(self, path, method, role):
        """Allow a role to call one method on one exact path.

        Intuition: build the path once as a chain of segment nodes, then keep
        the grant at its terminal node. Logic: walk/create one child per segment
        and add the role to that node's method-specific permission set.
        """
        segments = self._normalize(path)
        method = self._normalize_method(method)
        if not role:
            raise ValueError("Role cannot be empty")

        node = self.root
        for segment in segments:
            node = node.children.setdefault(segment, PermissionNode())
        node.permissions[method].add(role)

    def revoke(self, path, method, role):
        """Remove one role's grant; return False if that grant was absent.

        Intuition: a revoke should affect only the exact method/path/role
        combination. Logic: follow the path while recording its ancestors,
        discard the role from the terminal method set, then prune empty nodes
        bottom-up so revoked paths do not occupy the Trie indefinitely.
        """
        segments = self._normalize(path)
        method = self._normalize_method(method)
        if not role:
            raise ValueError("Role cannot be empty")

        node = self.root
        ancestors = []
        for segment in segments:
            child = node.children.get(segment)
            if child is None:
                return False
            ancestors.append((node, segment, child))
            node = child

        roles = node.permissions.get(method)
        if roles is None or role not in roles:
            return False

        roles.remove(role)
        if not roles:
            del node.permissions[method]

        for parent, segment, child in reversed(ancestors):
            if child.children or child.permissions:
                break
            del parent.children[segment]
        return True

    def is_allowed(self, path, method, role):
        """Check an exact-path grant, honoring method and role wildcards.

        Intuition: do not grant access just because a shorter URL is a prefix;
        path traversal must finish at the exact endpoint. Logic: follow every
        segment, then check the requested method (or ``*``) for the role (or
        ``*``). Missing nodes or grants deny access by default.
        """
        segments = self._normalize(path)
        method = self._normalize_method(method)
        if not role:
            raise ValueError("Role cannot be empty")

        node = self.root
        for segment in segments:
            node = node.children.get(segment)
            if node is None:
                return False

        allowed_roles = node.permissions.get(method, set())
        wildcard_method_roles = node.permissions.get("*", set())
        return (
            role in allowed_roles
            or "*" in allowed_roles
            or role in wildcard_method_roles
            or "*" in wildcard_method_roles
        )


if __name__ == "__main__":
    permissions = APIPermissionTrie()
    permissions.grant("/api/users", "GET", "reader")
    permissions.grant("/api/users", "POST", "admin")
    permissions.grant("/api/reports", "*", "analyst")

    assert permissions.is_allowed("/api/users/", "get", "reader")
    assert not permissions.is_allowed("/api/users", "DELETE", "reader")
    assert not permissions.is_allowed("/api/users/123", "GET", "reader")
    assert permissions.is_allowed("/api/reports?format=csv", "GET", "analyst")
    assert permissions.revoke("/api/users", "GET", "reader")
    assert not permissions.is_allowed("/api/users", "GET", "reader")
