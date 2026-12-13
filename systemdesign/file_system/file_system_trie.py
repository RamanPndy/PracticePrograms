
import threading

class TrieNode(object):
    def __init__(self):
        self.children = {}
        self.path_type = None
        self.permission = None

class FileSystemTrie(object):
    def __init__(self):
        self.root = TrieNode()
        self.lock = threading.RLock()

    def _normalize(self, path):
        if not path:
            raise ValueError("Path cannot be empty")

        parts = [p for p in path.split("/") if p]

        if not parts:
            return []

        if "." in parts or ".." in parts:
            raise ValueError("Invalid path")

        return parts

    def register(self, path, path_type, permission):
        """
        Register a file or directory.

        path_type: FILE or DIRECTORY
        """

        if path_type not in ("FILE", "DIRECTORY"):
            raise ValueError("Invalid path type")

        parts = self._normalize(path)

        with self.lock:
            node = self.root

            for index, part in enumerate(parts):
                is_last = index == len(parts) - 1

                # A file cannot contain child paths.
                if node.path_type == "FILE":
                    raise ValueError("Parent is a file")

                if part not in node.children:
                    node.children[part] = TrieNode()

                node = node.children[part]

                if not is_last and node.path_type == "FILE":
                    raise ValueError("Parent is a file")

            # A directory containing children cannot become a file.
            if path_type == "FILE" and node.children:
                raise ValueError("Directory contains children")

            node.path_type = path_type
            node.permission = permission

    def list_files(self, path):
        """Return sorted basenames of files directly inside a directory."""

        parts = self._normalize(path)

        with self.lock:
            node = self.root

            for part in parts:
                if part not in node.children:
                    raise FileNotFoundError(path)

                node = node.children[part]

            if node.path_type == "FILE":
                raise NotADirectoryError(path)

            if node is not self.root and node.path_type != "DIRECTORY":
                raise FileNotFoundError(path)

            return sorted(
                name
                for name, child in node.children.items()
                if child.path_type == "FILE"
            )

    def match(self, path):
        """
        Exact path matching.
        Returns permission or NO_MATCH.
        """

        parts = self._normalize(path)

        with self.lock:
            node = self.root

            for part in parts:
                if part not in node.children:
                    return "NO_MATCH"

                node = node.children[part]

            if node.path_type is None:
                return "NO_MATCH"

            return node.permission

    def unregister(self, path):
        """
        Remove a file or empty directory.
        Non-empty directories cannot be removed.
        """

        parts = self._normalize(path)

        if not parts:
            return False

        with self.lock:
            node = self.root
            stack = []

            for part in parts:
                if part not in node.children:
                    return False

                stack.append((node, part))
                node = node.children[part]

            if node.path_type is None:
                return False

            if node.children:
                raise ValueError("Directory is not empty")

            node.path_type = None
            node.permission = None

            # Prune empty nodes from the bottom up.
            for parent, part in reversed(stack):
                child = parent.children[part]

                if child.path_type is None and not child.children:
                    del parent.children[part]
                else:
                    break

            return True



fs = FileSystemTrie()

fs.register("/home/user", "DIRECTORY", "READ")
fs.register("/home/user/documents", "DIRECTORY", "READ_WRITE")
fs.register(
    "/home/user/documents/report.pdf",
    "FILE",
    "READ_ONLY"
)
fs.register("/home/user/images", "DIRECTORY", "READ")
fs.register(
    "/home/user/images/photo.jpg",
    "FILE",
    "READ_WRITE"
)

print (fs.match("/home/user"))
# READ

print (fs.match("/home/user/documents"))
# READ_WRITE

print (fs.match("/home/user/documents/report.pdf"))
# READ_ONLY

print (fs.match("/home/user/documents/missing.pdf"))
# NO_MATCH

print (fs.unregister("/home/user/documents/report.pdf"))
# True

print (fs.match("/home/user/documents/report.pdf"))
# NO_MATCH

print (fs.unregister("/home/user/documents"))
# True
