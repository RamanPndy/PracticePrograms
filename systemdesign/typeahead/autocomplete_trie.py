class TrieNode(object):
    def __init__(self):
        self.children = {}
        self.is_end = False

class AutoCompleteTrie(object):
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word):
        if not word:
            return

        word = word.lower()
        node = self.root

        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()

            node = node.children[char]

        node.is_end = True

    def _find_prefix_node(self, prefix):
        node = self.root

        for char in prefix:
            if char not in node.children:
                return None

            node = node.children[char]

        return node

    def _collect_words(self, node, prefix, results, limit):
        if len(results) >= limit:
            return

        if node.is_end:
            results.append(prefix)

        for char in sorted(node.children.keys()):
            if len(results) >= limit:
                break

            self._collect_words(
                node.children[char],
                prefix + char,
                results,
                limit
            )

    def search(self, prefix, limit=10):
        if limit <= 0:
            return []

        prefix = prefix.lower()
        node = self._find_prefix_node(prefix)

        if node is None:
            return []

        results = []

        self._collect_words(
            node,
            prefix,
            results,
            limit
        )

        return results

    def delete(self, word):
        word = word.lower()

        def remove(node, index):
            if index == len(word):
                if not node.is_end:
                    return False

                node.is_end = False
                return len(node.children) == 0

            char = word[index]

            if char not in node.children:
                return False

            should_delete = remove(
                node.children[char],
                index + 1
            )

            if should_delete:
                del node.children[char]

            return (
                not node.is_end and
                len(node.children) == 0
            )

        if not word:
            return False

        return remove(self.root, 0)



trie = AutoCompleteTrie()

words = [
    "apple",
    "application",
    "apply",
    "apt",
    "bat",
    "ball"
]

for word in words:
    trie.insert(word)

print (trie.search("ap"))
# ['apple', 'application', 'apply', 'apt']

print (trie.search("app"))
# ['apple', 'application', 'apply']

print (trie.search("ba"))
# ['ball', 'bat']

print (trie.search("xyz"))
# []

print (trie.search("app", 2))
# ['apple', 'application']

print (trie.delete("apple"))
# True

print (trie.search("app"))
# ['application', 'apply']
