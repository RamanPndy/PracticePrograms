from collections import deque
# Definition for a Node.
class Node(object):
    def __init__(self, val = 0, neighbors = None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []

class Solution(object):
    def cloneGraph(self, node):
        """
        :type node: Node
        :rtype: Node
        Problem: Given a reference of a node in a connected undirected graph, return a deep copy (clone) of the graph.
        Each node in the graph contains a value (int) and a list (List[Node]) of its neighbors.
        Input: adjList = [[2,4],[1,3],[2,4],[1,3]]
        Output: [[2,4],[1,3],[2,4],[1,3]]
        Explanation: There are 4 nodes in the graph.
        Approach:
        - Use a depth-first search (DFS) approach to traverse the graph and create a clone of each node.
        - Maintain a dictionary to keep track of visited nodes and their corresponding clones.
        - For each node, create a clone and recursively clone its neighbors.
        - Return the clone of the starting node.
        Why DFS?
        DFS is used here because it allows us to explore each node and its neighbors recursively,
        ensuring that we create a clone for each node and its connections in a depth-first manner.
        Steps:
        1. If the input node is None, return None.
        2. Initialize a dictionary to keep track of visited nodes and their clones.
        3. Define a recursive DFS function that takes a node as input:
            a. If the node has already been visited, return its clone from the dictionary.
            b. Create a clone for the current node and add it to the dictionary.
            c. Iterate through the neighbors of the current node and recursively clone them, 
                adding them to the neighbors list of the clone.
            d. Return the clone of the current node.
        4. Call the DFS function with the input node and return the result.
        Complexity Analysis:
        - Time: O(V + E) where V is the number of vertices (nodes)
          and E is the number of edges in the graph, as we visit each node and edge once.
        - Space: O(V) for the recursion stack and the dictionary used to store visited nodes and their clones.
        """
        if not node:
            return None

        # Dictionary to keep track of visited nodes and their clones
        visited = {}

        def dfs(n):
            if n in visited:
                return visited[n]

            # Create a clone for the current node
            clone = Node(n.val)
            visited[n] = clone

            # Iterate through the neighbors to generate their clones
            for neighbor in n.neighbors:
                clone.neighbors.append(dfs(neighbor))

            return clone

        return dfs(node)

    def cloneGraphIterative(self, node):
        """
        :type node: Node
        :rtype: Node
        Problem: Given a reference of a node in a connected undirected graph, return a deep copy (clone) of the graph.
        Each node in the graph contains a value (int) and a list (List[Node]) of its neighbors.
        Input: adjList = [[2,4],[1,3],[2,4],[1,3]]
        Output: [[2,4],[1,3],[2,4],[1,3]]
        Explanation: There are 4 nodes in the graph.
        Approach:
        - Use an iterative breadth-first search (BFS) approach to traverse the graph and create a clone of each node.
        - Maintain a dictionary to keep track of visited nodes and their corresponding clones.
        - Use a queue to process each node and its neighbors iteratively.
        - Return the clone of the starting node.
        Why BFS?
        BFS is used here because it allows us to explore each node level by level,
        ensuring that we create a clone for each node and its connections in an iterative manner.
        Steps:
        1. If the input node is None, return None.
        2. Initialize a dictionary to keep track of visited nodes and their clones.
        3. Initialize a queue and add the input node to it.
        4. Create a clone for the input node and add it to the dictionary.
        5. While the queue is not empty:
            a. Dequeue a node from the queue.
            b. Iterate through its neighbors:
                i. If a neighbor has not been visited, create its clone, add it to the dictionary,
                   and enqueue it for further processing.
                ii. Add the clone of the neighbor to the neighbors list of the clone of the current node.
        6. Return the clone of the starting node.
        Complexity Analysis:
        - Time: O(V + E) where V is the number of vertices (nodes)
          and E is the number of edges in the graph, as we visit each node and edge once.
        - Space: O(V) for the queue and the dictionary used to store visited nodes and their clones.
        """
        if not node:
            return None

        # Dictionary to keep track of visited nodes and their clones
        visited = {}

        # Initialize a queue for BFS
        queue = deque([node])
        visited[node] = Node(node.val)

        while queue:
            current = queue.popleft()

            for neighbor in current.neighbors:
                if neighbor not in visited:
                    # Clone the neighbor and add it to the visited dictionary
                    visited[neighbor] = Node(neighbor.val)
                    queue.append(neighbor)

                # Add the clone of the neighbor to the neighbors list of the clone of the current node
                visited[current].neighbors.append(visited[neighbor])

        return visited[node]