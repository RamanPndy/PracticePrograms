# Definition for a binary tree node.
# class TreeNode(object):
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution(object):
    def minDepth(self, root):
        """
        :type root: Optional[TreeNode]
        :rtype: int
        Problem : Given a binary tree, find its minimum depth.
        The minimum depth is the number of nodes along the shortest path from the root node down to the nearest leaf node.
        Note: A leaf is a node with no children.
        Input: root = [3,9,20,null,null,15,7]
        Output: 2
        TC: O(n)
        SC: O(h)
        Steps:
        1. If the root is None, return 0.
        2. If the root has no left and right children, return 1.
        3. If the root has no left child, return the minimum depth of the right subtree plus 1.
        4. If the root has no right child, return the minimum depth of the left subtree plus 1.
        5. If the root has both left and right children, return the minimum of the minimum depths of the 
        left and right subtrees plus 1
        """
        if not root:
            return 0
        if not root.left and not root.right:
            return 1
        if not root.left:
            return self.minDepth(root.right) + 1
        if not root.right:
            return self.minDepth(root.left) + 1
        return min(self.minDepth(root.left), self.minDepth(root.right)) + 1

    def minDepthIterative(self, root):
        """
        :type root: Optional[TreeNode]
        :rtype: int
        Problem : Given a binary tree, find its minimum depth.
        The minimum depth is the number of nodes along the shortest path from the root node down to the nearest leaf node.
        Note: A leaf is a node with no children.
        Input: root = [3,9,20,null,null,15,7]
        Output: 2
        TC: O(n)
        SC: O(h)
        Steps:
        1. If the root is None, return 0.
        2. Initialize a queue and add the root node to it.
        3. Initialize a variable to keep track of the current depth.
        4. While the queue is not empty:
            a. Increment the depth by 1.
            b. For each node in the current level:
                i. If the node has no left and right children, return the current depth.
                ii. If the node has a left child, add it to the queue.
                iii. If the node has a right child, add it to the queue.
        """
        if not root:
            return 0
        queue = [root]
        depth = 0
        while queue:
            depth += 1
            for _ in range(len(queue)):
                node = queue.pop(0)
                if not node.left and not node.right:
                    return depth
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)