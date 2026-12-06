class Node(object):
    def __init__(self, key, val):
        """Create a cache entry that can be linked into the recency list.

        Intuition: the cache needs to update a key's recency without searching
        the list. Logic: store the key/value and initialize neighbor pointers;
        the dictionary will point directly to this node.
        """
        self.key =key
        self.val = val
        self.prev = self.next = None

class LRUCache(object):
    """
    LRU Cache implementation using a doubly linked list and a dictionary.

    - The doubly linked list maintains the order of usage, with the most recently used node at the right end and the least recently used node at the left end.
    - The dictionary provides O(1) access to nodes based on their keys.
    - The `insert` method adds a node to the right end of the list.
    - The `remove` method removes a node from the list.
    - The `get` method retrieves the value of a key if it exists in the cache and moves the corresponding node to the right end.
    - The `put` method adds a new key-value pair to the cache, removes the least recently used node if the cache exceeds its capacity, and moves the new node to the right end.
    Time Complexity:
    - `get` and `put` operations are O(1).
    Space Complexity:
    - O(capacity) for storing the nodes in the dictionary and the doubly linked list.
    Interview Implementation Notes:
    - This LRU Cache implementation is commonly asked in system design and coding interviews.
    - It demonstrates the use of a doubly linked list combined with a dictionary to achieve O(1) time complexity for both get and put operations.
    - The use of dummy nodes simplifies the insertion and removal operations by avoiding edge cases for the head and tail of the list.
    - This implementation ensures that both the get and put operations have a consistent O(1) time complexity, which is crucial for high-performance caching scenarios.
    """

    def __init__(self, capacity):
        """Create an empty cache and its doubly linked recency list."""
        # Maximum allowed live entries; put() compares the cache size against
        # this value and evicts one entry when adding a new one exceeds it.
        self.cap = capacity

        # key -> Node index. get()/put() use it to find a node in O(1), and
        # eviction uses the node's key to remove the corresponding entry.
        self.cache = {}

        # Sentinel endpoints make insert/remove uniform, including when the
        # list is empty or contains only one real node. Real nodes between
        # them are ordered least-recent (left) to most-recent (right).
        self.left , self.right = Node(0, 0), Node(0, 0)
        # Start with no real entries: left <-> right.
        self.left.next , self.right.prev = self.right, self.left
        

    def insert(self, node):
        """
        Append a node at the most-recent (right) end of the list.

        Intuition: every newly inserted or recently accessed entry belongs at
        the newest end. 
        Logic: capture the old tail, place the node between it
        and the right sentinel, then update all four neighbor links. Callers
        ensure the node is not already linked.
        """
        prev, nxt = self.right.prev, self.right
        prev.next = nxt.prev = node
        node.prev, node.next = prev ,nxt
    
    def remove(self, node):
        """
        Unlink a known node from the doubly linked list.

        Intuition: the dictionary already gives the node, so there is no need
        to scan for it. 
        Logic: connect its previous and next neighbors directly
        to bypass it. Used by get() and put() before moving/replacing a node,
        and by put() during eviction.
        """
        prev, nxt = node.prev, node.next
        prev.next, nxt.prev = nxt, prev

    def get(self, key):
        """
        Return a cached value and mark its node most-recent, or return -1.

        Intuition: a successful read is recent use and should protect the key
        from LRU eviction. 
        Logic: find the node in the dictionary; on a hit,
        unlink and append it at the right end, then return its value. A miss
        leaves cache state unchanged.
        """
        if key in self.cache:
            self.remove(self.cache[key])
            self.insert(self.cache[key])
            return self.cache[key].val
        return -1

    def put(self, key, value):
        """
        Insert or update a key and evict the least-recent entry if over capacity.

        Intuition: a write is also recent use. 
        Logic: unlink the old node if this key exists, create and index the replacement node, 
        then append it as most-recent. If size now exceeds capacity, remove the node directly
        after the left sentinel (least-recent) and delete its dictionary entry.
        """
        if key in self.cache:
            self.remove(self.cache[key])
        self.cache[key] = Node(key, value)
        self.insert(self.cache[key])

        # Remove the least recently used node if the cache exceeds its capacity.
        if len(self.cache) > self.cap:
            lru = self.left.next
            self.remove(lru)
            del self.cache[lru.key]
        


# Your LRUCache object will be instantiated and called as such:
# obj = LRUCache(capacity)
# param_1 = obj.get(key)
# obj.put(key,value)