# Definition for a binary tree node.
# class TreeNode(object):
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution(object):
    def levelOrder(self, root):
        """
        :type root: TreeNode
        :rtype: List[List[int]]
        Problem: Given a binary tree, return the level order traversal of its nodes' values. 
        (i.e., from left to right, level by level).
        Input: root = [3,9,20,null,null,15,7]
        Output: [[3],[9,20],[15,7]]
        Approach:
        - Use a queue to perform a breadth-first search (BFS) on the binary tree.
        - Initialize an empty result list to store the values of nodes at each level.
        - While the queue is not empty, process each level of the tree:
            - Determine the number of nodes at the current level (size of the queue).
            - For each node at the current level, dequeue it, add its value to the current level list, 
                and enqueue its left and right children (if they exist).
            - After processing all nodes at the current level, add the current level list to the result list.
        - Return the result list containing the level order traversal of the binary tree.
        Why BFS?
        BFS is used here because it allows us to traverse the tree level by level, which is exactly 
        what we need for level order traversal. 
        By using a queue, we can efficiently keep track of the nodes at each level and process them in the correct order.
        Steps:
        1. If the root is None, return an empty list.
        2. Initialize a queue and add the root node to it.
        3. Initialize an empty result list to store the values of nodes at each level.
        4. While the queue is not empty:
            a. Determine the number of nodes at the current level (size of the queue).
            b. Initialize an empty list to store the values of nodes at the current level.
            c. For each node at the current level:
                i. Dequeue the node from the queue.
                ii. Add its value to the current level list.
                iii. If the node has a left child, enqueue it.
                iv. If the node has a right child, enqueue it.
            d. After processing all nodes at the current level, add the current level list to the result list.
        5. Return the result list containing the level order traversal of the binary tree
        Complexity Analysis:
        - Time Complexity: O(n), where n is the number of nodes in the binary tree
        - Space Complexity: O(n), for the queue and result list used to store nodes and their values at each level.
        """
        if not root:
            return 
        queue = []
        res = []
        queue.append(root)
        while queue:
            level = []
            for i in range(len(queue)):
                node = queue.pop(0)
                level.append(node.val)
                if node.left is not None:
                    queue.append(node.left)
                if node.right is not None:
                    queue.append(node.right)
            res.append(level)
        return res