from collections import deque

class newNode:
    # Construct to create a newNode
    def __init__(self, key):
        self.val = key
        self.left = None
        self.right = None
        self.hd = 0

def BTTopView(root):
    """
    Print the top view of a binary tree.

    :param root: Root node of the binary tree
    :return: None (prints the top view)
    Problem: Given a binary tree, print the nodes that are visible when the tree is viewed from the top.
    Approach:
    - Use a level order traversal (BFS) to traverse the tree.
    - Keep track of the horizontal distance (hd) of each node from the root.
    - Use a dictionary to store the first node encountered at each horizontal distance.
    - For each node, if its horizontal distance is not already in the dictionary, add it.
    - After the traversal, the dictionary will contain the top view of the binary tree.
    - Print the values from the dictionary sorted by their horizontal distances.

    Why horizontal distance?
    The horizontal distance (hd) is used to determine the position of each node relative to the root. 
    Nodes with the same horizontal distance will be aligned vertically when viewed from the top. 
    By keeping track of the horizontal distance, we can identify the nodes that are visible from the top view.
    
    Complexity Analysis:
    Time Complexity: O(n) where n is the number of nodes in the binary tree.
    Space Complexity: O(n) for the queue and dictionary used to store nodes and their horizontal distances.
    Steps:
    - Perform a level order traversal of the binary tree using a queue.
    - Keep track of the horizontal distance (hd) of each node from the root.
    - For each node, if its horizontal distance is not already in the dictionary, add it.
    - After the traversal, the dictionary will contain the top view of the binary tree.
    - Print the values from the dictionary sorted by their horizontal distances.
    """
    if not root:
        return
    hd = 0
    root.hd = hd
    m = dict()
    q = deque()
    q.append(root)
    while(q):
        node = q.popleft()
        hd = node.hd
        if hd not in m:
            m[hd] = node.val

        if node.left:
            node.left.hd = hd -1
            q.append(node.left)

        if node.right:
            node.right.hd = hd +1
            q.append(node.right)

    for i in sorted(m):
        print (m[i])

root = newNode(1)
root.left = newNode(2)
root.right = newNode(3)
root.left.right = newNode(4)
root.left.right.right = newNode(5)
root.left.right.right.right = newNode(6)
print("Following are nodes in top",  "view of Binary Tree")
BTTopView(root)