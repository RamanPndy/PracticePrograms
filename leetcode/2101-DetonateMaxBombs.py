import collections

class Solution(object):
    def maximumDetonation(self, bombs):
        """
        :type bombs: List[List[int]]
        :rtype: int
        You are given a list of bombs. The range of a bomb is defined as the area where its effect can be felt. 
        This area is in the shape of a circle with the center as the location of the bomb.

        The bombs are represented by a 0-indexed 2D integer array bombs where bombs[i] = [xi, yi, ri]. 
        xi and yi denote the X-coordinate and Y-coordinate of the location of the ith bomb, 
        whereas ri denotes the radius of its range.

        You may choose to detonate a single bomb. When a bomb is detonated, it will detonate all bombs that lie in its 
        range. These bombs will further detonate the bombs that lie in their ranges.

        Given the list of bombs, return the maximum number of bombs that can be detonated if you are allowed to 
        detonate only one bomb.
        Example 1:
            Input: bombs = [[2,1,3],[6,1,4]]
            Output: 2
            Explanation:
            The above figure shows the positions and ranges of the 2 bombs. If we detonate the left bomb, 
            the right bomb will not be affected. But if we detonate the right bomb, both bombs will be detonated. 
            So the maximum bombs that can be detonated is max(1, 2) = 2.

        Example 2:
            Input: bombs = [[1,1,5],[10,10,5]]
            Output: 1
            Explanation:
            Detonating either bomb will not detonate the other bomb, so the maximum number of bombs that can be detonated 
            is max(1, 1) = 1.

        Intuition:
        1. The problem can be visualized as a directed graph where each bomb can potentially detonate other bombs 
            within its range. 
            By constructing this graph, we can explore the chain reactions that occur when a bomb is detonated. 
            The goal is to find the starting bomb that leads to the maximum number of detonations.
        2. The DFS or BFS traversal allows us to explore all reachable bombs from a given starting point, 
            effectively simulating the chain reaction of detonations. 
            By iterating through each bomb and performing this traversal, we can determine the maximum number of bombs 
            that can be detonated from any single starting point.
        3. The use of a graph structure and traversal algorithms is efficient for this problem because it allows us to 
            systematically explore the relationships between bombs and their ranges.

        Steps:
        1. Build a directed graph where each bomb is a node and there is an edge from bomb i to bomb j if bomb j 
            is within the range of bomb i.
        2. For each bomb, perform a DFS or BFS to count how many bombs can be detonated starting from that bomb.
        3. Keep track of the maximum number of bombs that can be detonated from any starting bomb and return that value.

        Time Complexity: O(n^2) for building the graph and O(n^2) for DFS/BFS traversal, 
            resulting in a total time complexity of O(n^2).
        Space Complexity: O(n^2) for storing the graph and O(n) for the visited set during traversal, 
            resulting in a total space complexity of O(n^2).
        """
        graph = collections.defaultdict(list)

        for i in range(len(bombs)):
            x1, y1, r1 = bombs[i]

            for j in range(i + 1, len(bombs)):
                x2, y2, r2 = bombs[j]

                if (x1 - x2) ** 2 + (y1 - y2) ** 2 <= r1 ** 2:
                    graph[i].append(j)

                if (x1 - x2) ** 2 + (y1 - y2) ** 2 <= r2 ** 2:
                    graph[j].append(i)

        def dfs(node, visited):
            visited.add(node)
            for neighbor in graph[node]:
                if neighbor not in visited:
                    dfs(neighbor, visited)

        max_detonated = 0

        for i in range(len(bombs)):
            visited = set()
            dfs(i, visited)
            max_detonated = max(max_detonated, len(visited))

        return max_detonated

    def maximumDetonation_bfs(self, bombs):
        graph = collections.defaultdict(list)

        for i in range(len(bombs)):
            x1, y1, r1 = bombs[i]

            for j in range(i + 1, len(bombs)):
                x2, y2, r2 = bombs[j]

                # Check if bomb j is within the range of bomb i
                if (x1 - x2) ** 2 + (y1 - y2) ** 2 <= r1 ** 2:
                    graph[i].append(j)

                # Check if bomb i is within the range of bomb j
                if (x1 - x2) ** 2 + (y1 - y2) ** 2 <= r2 ** 2:
                    graph[j].append(i)

        max_detonated = 0

        for i in range(len(bombs)):
            visited = set()
            queue = collections.deque([i])
            visited.add(i)

            while queue:
                node = queue.popleft()
                # Explore all neighbors of the current node
                for neighbor in graph[node]:
                    if neighbor not in visited:
                        visited.add(neighbor)
                        queue.append(neighbor)

            max_detonated = max(max_detonated, len(visited))

        return max_detonated