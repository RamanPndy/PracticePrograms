class LockingTree(object):
    '''
    You are given a tree with n nodes numbered from 0 to n - 1 in the form of a parent array where parent[i] is the parent of node i. The root of the tree is node 0.
    You have to implement a locking mechanism for the tree. A node can be locked or unlocked by a user. You have to implement the following methods:
    1. lock(num, user): Locks the node num for the user user. If the node is already locked, return false.
    2. unlock(num, user): Unlocks the node num for the user user. If the node is not locked by the user, return false.
    3. upgrade(num, user): Locks the node num for the user user and unlocks all its descendants. If the node is already locked, or if any of its ancestors are locked, or if none of its descendants are locked, return false.
    Example 1:
        Input
            ["LockingTree", "lock", "unlock", "upgrade", "lock"]
            [[[-1, 0, 0, 1, 1, 2, 2]], [2, 2], [2, 3], [0, 1], [0, 1]]
        Output
            [null, true, false, true, false]
        Explanation
            LockingTree lockingTree = new LockingTree([-1, 0, 0, 1, 1, 2, 2]); // Initializes the LockingTree object with the given parent array.
            lockingTree.lock(2, 2); // return true, as node 2 is unlocked and can be locked by user 2.
            lockingTree.unlock(2, 3); // return false, as node 2 is locked by user 2 and cannot be unlocked by user 3.
            lockingTree.upgrade(0, 1); // return true, as node 0 is unlocked, none of its ancestors are locked, and it has at least one locked descendant (node 2). Node 0 is now locked by user 1 and node 2 is unlocked.
            lockingTree.lock(0, 1); // return false, as node 0 is already locked by user 1 and cannot be locked again.
    Intuition:
    1. The problem can be visualized as a tree structure where each node can be locked or unlocked by a user. 
        The goal is to implement a locking mechanism that adheres to specific rules regarding locking, unlocking, and 
        upgrading nodes in the tree.
    2. By maintaining a list to track the locked status of each node and its associated user, we can efficiently check 
        the conditions for locking, unlocking, and upgrading nodes. 
        The use of a tree structure allows us to easily traverse the ancestors and descendants of a node to enforce the 
        locking rules.
    3. The upgrade operation requires checking the locked status of ancestors and descendants, which can be efficiently 
        implemented using a recursive approach to traverse the tree and gather the necessary information.

    Steps:
    1. Initialize the LockingTree class with a parent array to represent the tree structure. 
        Create a list to track the locked status of each node and its associated user, as well as a list to store 
        the children of each node for easy traversal.
    2. Implement the lock method to check if the node is unlocked and can be locked by the user.
        If the node is already locked, return false. Otherwise, lock the node and associate it with the user.
    3. Implement the unlock method to check if the node is locked by the user. If the node is not locked by the user, 
        return false. Otherwise, unlock the node and remove the association with the user.
    4. Implement the upgrade method to check if the node is unlocked, none of its ancestors are locked, and it has at 
        least one locked descendant. 
        If any of these conditions are not met, return false. Otherwise, lock the node and unlock all its descendants.
    5. Return appropriate boolean values for each operation based on the success or failure of the operation, ensuring 
        that the locking rules are enforced correctly.

    Time Complexity: O(n) for the upgrade operation, where n is the number of nodes in the tree, as we may need to 
        traverse the entire tree to check the locked status of ancestors and descendants. 
        The lock and unlock operations have a time complexity of O(1) as they only involve checking and updating the 
        locked status of a single node.
    Space Complexity: O(n) for storing the locked status of each node and its associated user, as well as the children 
        of each node for easy traversal, where n is the number of nodes in the tree.
    '''

    def __init__(self, parent):
        """
        :type parent: List[int]
        """
        self.parent = parent
        self.locked = [None] * len(parent)  # None means unlocked, otherwise stores the user who locked it
        self.children = [[] for _ in range(len(parent))]
        
        for child, p in enumerate(parent):
            if p != -1:
                self.children[p].append(child)
        

    def lock(self, num, user):
        """
        :type num: int
        :type user: int
        :rtype: bool
        """
        if self.locked[num] is None:
            self.locked[num] = user
            return True
        return False
        

    def unlock(self, num, user):
        """
        :type num: int
        :type user: int
        :rtype: bool
        """
        if self.locked[num] == user:
            self.locked[num] = None
            return True
        return False
        

    def upgrade(self, num, user):
        """
        :type num: int
        :type user: int
        :rtype: bool
        """
        # Check if the node is unlocked
        if self.locked[num] is not None:
            return False
        
        # Check if any ancestor is locked
        current = num
        while current != -1:
            if self.locked[current] is not None:
                return False
            current = self.parent[current]
        
        # Check if at least one descendant is locked
        def has_locked_descendant(node):
            if self.locked[node] is not None:
                return True
            for child in self.children[node]:
                if has_locked_descendant(child):
                    return True
            return False
        
        if not has_locked_descendant(num):
            return False
        
        # Unlock all descendants and lock the current node
        def unlock_descendants(node):
            for child in self.children[node]:
                unlock_descendants(child)
            self.locked[node] = None
        
        unlock_descendants(num)
        self.locked[num] = user
        return True
        


# Your LockingTree object will be instantiated and called as such:
# obj = LockingTree(parent)
# param_1 = obj.lock(num,user)
# param_2 = obj.unlock(num,user)
# param_3 = obj.upgrade(num,user)