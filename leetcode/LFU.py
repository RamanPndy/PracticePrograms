'''
LFU Cache Implementation
This implementation uses a combination of a doubly linked list and a hash map to efficiently manage the least frequently used (LFU) cache. 
The linked list helps maintain the order of elements with the same frequency, while the hash map allows for quick access and updates.

Algorithm:
1. Use a hash map to store the values associated with keys.
2. Use a hash map to store the frequency count of each key.
3. Use a hash map of linked lists to store keys with the same frequency.
4. Maintain a variable to track the least frequently used count.
5. On get, update the frequency of the key and move it to the appropriate linked list.
6. On put, if the cache is full, evict the least frequently used key.
7. Insert the new key with frequency 1 and update the least frequently used count.

Time Complexity:
- O(1) for both get and put operations on average, due to the use of hash maps and linked lists.
Space Complexity:
- O(n), where n is the capacity of the cache, for storing the values, counts, and linked lists.
'''
from collections import defaultdict

"""LFU cache notes

Implementation steps
--------------------
1. ``valMap`` stores cached values, ``countMap`` stores key frequencies, and
   ``listMap`` maps each frequency to a doubly linked list.
2. Each list keeps keys in recency order. ``pushRight`` adds the newest key;
   ``popLeft`` removes the oldest. The list's node map allows direct removal.
3. ``get`` returns ``-1`` on a miss. On a hit, ``counter`` increases the
   frequency, moves the key to the new frequency list, and updates
   ``lfuCount`` if the old minimum-frequency list becomes empty.
4. ``put`` does nothing at zero capacity. If inserting into a full cache, it
   removes the least-recently-used key from the ``lfuCount`` list. It then
   stores the value and calls ``counter`` to put the key at frequency 1.
   Updating an existing key also calls ``counter`` and increases its frequency.

Implementation approach
-----------------------
The design pairs hash maps with doubly linked lists. Hash maps locate values,
frequencies, and list nodes directly. Lists maintain recency within each
frequency and support constant-time removal and insertion of a known node.
``lfuCount`` identifies the frequency list to use for eviction, avoiding a
scan over all cached keys.

Complexities
------------
Assuming Python dictionary operations take O(1) on average:
* ``get``: O(1) average time; O(1) extra space.
* ``put``: O(1) average time; O(1) extra space, excluding cache storage.
* ``counter`` and linked-list insertion/removal: O(1) average time.
* Total space: O(C + F), where C is the number of cached keys and F is the
  number of frequency buckets created. ``listMap`` retains empty buckets, so
  its space can grow with the highest frequency reached over the cache's
  lifetime and is not strictly bounded by capacity.

Interview questions
-------------------
Q: Why keep one linked list per frequency?
A: It groups keys by frequency and tracks recency among keys with equal
   frequency, so the eviction candidate is the leftmost key in the minimum
   frequency list.

Q: How does eviction choose a key?
A: ``lfuCount`` selects the lowest-frequency list; ``popLeft`` selects its
   least-recently-used key to break ties.

Q: Why are ``get`` and ``put`` O(1) on average?
A: Dictionary lookups and direct linked-list operations are O(1) on average.
   The implementation never scans all cached keys to find or evict one.

Q: What is ``lfuCount`` and when does it change?
A: It tracks the minimum frequency needed for eviction. ``counter`` advances
   it when promotion empties its list; ``put`` then keeps it at the minimum
   between its current value and the inserted key's frequency.

Q: Does updating an existing key count as an access?
A: Yes. ``put`` replaces the value and calls ``counter``, increasing the
   key's frequency.

Q: Is space strictly O(capacity) in this implementation?
A: Live entries use O(capacity), but empty frequency lists remain in
   ``listMap``. The bucket storage can grow as higher frequencies are reached.
"""

class Node(object):
    def __init__(self, val, prevNode=None, nextNode=None):
        """Create a node for a key in a frequency list.

        Intuition: keeping both neighbors lets the list detach this node
        without searching for it. 
        Logic: save the key and the supplied links.
        """
        self.val = val
        self.prev = prevNode
        self.next = nextNode

class LinkedList(object):
    def __init__(self):
        """Create an empty recency list with sentinel endpoints.

        Intuition: sentinels avoid special cases at the head and tail. 
        Logic: link left directly to right and initialize a key-to-node index.
        """
        self.left = Node(0)
        self.right = Node(0)
        self.left.next = self.right
        self.right.prev = self.left
        self.map = {}
    
    def length(self):
        """Return the number of keys in this frequency list.

        Intuition: the node index already tracks membership. 
        Logic: return its size so ``counter`` can detect when the minimum-frequency list empties.
        """
        return len(self.map)

    def pushRight(self, val):
        """Append a key as most recent within its frequency.

        Intuition: a key just inserted or accessed is newest at this frequency.
        Logic: create a node between the sentinels, reconnect both links, and
        index the node by key for constant-time removal.
        """
        node = Node(val, self.left, self.right)
        self.map[val] = node
        if node.prev and node.prev.next:
            node.prev.next = node
        if node.next and node.next.prev:
            node.next.prev = node
    
    def pop(self, val):
        """Remove a key from this list in O(1), if present.

        Intuition: promotion and eviction need to remove keys without scanning.
        Logic: find the node in ``map``, delete that index entry, then connect
        its previous and next nodes to bypass it.
        """
        if val in self.map:
            node = self.map.pop(val, None)
            if node:
                nodePrev, nodeNext = node.prev, node.next
                if nodePrev:
                    nodePrev.next = nodeNext
                if nodeNext:
                    nodeNext.prev = nodePrev
    
    def popLeft(self):
        """Remove and return the least-recent key, or None if empty.

        Intuition: the leftmost key is oldest among keys with this frequency.
        Logic: read the first node and delegate unlinking and index cleanup to
        ``pop``. LFU eviction uses this to break frequency ties by recency.
        """
        if self.left and self.left.next:
            val = self.left.next.val
            self.pop(val)
            return val
    
    def update(self, val):
        """Move a key to the newest position without changing its frequency.

        Intuition: use this when recency changes but frequency does not. 
        Logic: remove the existing node, then append a fresh node at the right end.
        The LFU promotion path instead moves keys between frequency lists.
        """
        self.pop(val)
        self.pushRight(val)

class LFUCache(object):

    def __init__(self, capacity):
        """Initialize cache state and its maximum number of entries.

        Intuition: each index serves one lookup or eviction task. 
        Logic: initialize the minimum frequency, value/frequency maps, and the
        frequency-to-recency-list map.
        """
        # Maximum number of live entries; put() checks this before admitting
        # a new key and uses it to decide whether an eviction is required.
        self.cap = capacity

        # Lowest access frequency among cached keys; put() uses this to find
        # the eviction list without scanning every frequency or every key.
        self.lfuCount = 0

        # key -> value: the direct lookup index used by get() and put() to
        # return values, distinguish updates from new insertions, and remove
        # an evicted key.
        self.valMap = {}

        # key -> access count: counter() reads and increments this when a key
        # is accessed or inserted. defaultdict(int) gives a new key count 0,
        # so its first counter() call places it at frequency 1.
        self.countMap = defaultdict(int)

        # frequency -> recency-ordered doubly linked list of keys. counter()
        # moves keys between these lists; put() evicts from the lfuCount list.
        # defaultdict creates a list the first time a frequency is requested.
        self.listMap = defaultdict(LinkedList)

    def counter(self, key):
        """Increase a key's frequency and move it to the matching list.

        Intuition: each successful access makes a key more frequently used.
        Logic: remove it from its old list, append it to the next list, and
        advance ``lfuCount`` if the old minimum list became empty.
        """
        cnt = self.countMap[key]
        self.countMap[key] = cnt + 1
        self.listMap[cnt].pop(key)
        self.listMap[cnt+1].pushRight(key)

        if cnt == self.lfuCount and self.listMap[cnt].length() == 0:
            self.lfuCount += 1

    def get(self, key):
        """Return a value on a hit and record that access; otherwise return -1.

        Intuition: a read affects future LFU eviction priority. 
        Logic: check ``valMap``; on a hit promote the key with ``counter`` and return its
        value, otherwise report the cache miss.
        """
        if key in self.valMap:
            self.counter(key)
            return self.valMap.get(key)
        return -1

    def put(self, key, value):
        """Insert or update a value, evicting when a new key finds the cache full.

        Intuition: retain frequently used keys; among equal frequencies, retain
        the more recently used one. Logic: handle zero capacity, evict the
        leftmost key from the minimum-frequency list when needed, store the
        value, promote/place the key through ``counter``, then refresh the
        minimum frequency.
        """
        if self.cap == 0:
            return

        if key not in self.valMap and len(self.valMap) == self.cap:
            res = self.listMap[self.lfuCount].popLeft()
            # print (key, value, self.lfuCount, res)
            # print (self.valMap)
            # print (self.countMap)
            self.valMap.pop(res)
            self.countMap.pop(res)
        
        self.valMap[key] = value
        self.counter(key)
        self.lfuCount = min(self.lfuCount, self.countMap[key])
 

# Example usage:
# cache = LFUCache(2)
# cache.put(1, 1)          # Cache: {1: 1}, frequency 1
# cache.put(2, 2)          # Cache: {1: 1, 2: 2}, both frequency 1
# print(cache.get(1))      # 1; key 1 frequency becomes 2
# cache.put(3, 3)          # Evicts key 2 (lower frequency than key 1)
# print(cache.get(2))      # -1; key 2 was evicted
# print(cache.get(3))      # 3
# cache.put(4, 4)          # Evicts key 3 (frequency 2, LRU tie-break)
# print(cache.get(1))      # 1
# print(cache.get(3))      # -1
# print(cache.get(4))      # 4
