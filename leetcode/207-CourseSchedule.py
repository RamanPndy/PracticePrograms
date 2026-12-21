from collections import defaultdict

class Solution(object):
    def canFinish(self, numCourses, prerequisites):
        """
        There are a total of numCourses courses you have to take, labeled from 0 to numCourses - 1. 
        You are given an array prerequisites where prerequisites[i] = [ai, bi] indicates that you must take course bi first if you want to take course ai.
        For example, the pair [0, 1], indicates that to take course 0 you have to first take course 1.

        Return true if you can finish all courses. Otherwise, return false.

        Input: numCourses = 2, prerequisites = [[1,0]]
        Output: true
        Explanation: There are a total of 2 courses to take. 
        To take course 1 you should have finished course 0. So it is possible.

        1. use visited set to add course which is completed

        TC: O(Number of nodes + pre-requisites) ie. O(N+P)

        Question: Can you determine if it is possible to finish all courses given the prerequisites?
        Approach:
        - Use DFS to detect cycles in the course prerequisite graph.
        - Maintain a visited set to keep track of courses along the current DFS path.
        - If a course is revisited during the DFS, a cycle is detected, and it is impossible to finish all courses.
        - If no cycles are detected, it is possible to finish all courses.
        Time Complexity: O(Number of nodes + pre-requisites) ie. O(N+P)
        Space Complexity: O(Number of nodes + pre-requisites) ie. O(N+P) due to the recursion stack and the visited set.
        Steps:
        1. Build a mapping of each course to its prerequisites.
        2. Define a DFS function to check if a course can be completed without encountering a cycle.
        3. Use a visited set to track courses along the current DFS path.
        4. For each course, invoke the DFS function. If any course cannot be completed, return False.
        5. If all courses can be completed, return True.
        Example:
        Input: numCourses = 2, prerequisites = [[1,0]]
        Output: true
        Explanation: There are a total of 2 courses to take. 
        To take course 1 you should have finished course 0. So it is possible.
        """
        preMap = defaultdict(list)
        for crs, pre in prerequisites:
            preMap[crs].append(pre)
        visited = set() #all courses along the curr DFS path

        def dfs(crs):
            if crs in visited:
                return False #visited course twice and loop detected
            if preMap[crs] == []:
                return True
            visited.add(crs)
            for pre in preMap[crs]:
                if not dfs(pre):
                    return False
            visited.remove(crs) #we no longer visiting the course or we have finished visiting the course
            preMap[crs] = []
            return True
        
        for crs in range(numCourses):
            if not dfs(crs):
                return False
        return True

    def canFinishBFS(self, numCourses, prerequisites):
        """
        Approach:
        - Use Kahn's algorithm for topological sorting to determine if all courses can be completed.
        - Maintain an in-degree array to count the number of prerequisites for each course.
        - Use a queue to process courses with zero in-degree (no prerequisites).
        - For each course processed, reduce the in-degree of its dependent courses.
        - If all courses can be processed (i.e., the count of processed courses equals numCourses), return True; 
            otherwise, return False.
        Why Kahn's Algorithm?
        Kahn's algorithm is used here because it provides an efficient way to perform topological sorting
        on a directed graph. By tracking in-degrees and processing nodes with zero in-degree,
        we can determine if a valid ordering of courses exists without cycles.
        What is in-degree?
        In-degree of a node (course) is the number of edges (prerequisites) directed into that node. 
        In this context, it represents the number of prerequisites for a course.
        Time Complexity: O(Number of nodes + pre-requisites) ie. O(N+P)
        Space Complexity: O(Number of nodes + pre-requisites) ie. O(N+P) due to the in-degree array and the queue.
        Steps:
        1. Build an in-degree array and a mapping of each course to its dependent courses.
        2. Initialize a queue with courses that have zero in-degree (no prerequisites).
        3. Process each course in the queue:
            a. Decrease the in-degree of its dependent courses.
            b. If any dependent course's in-degree becomes zero, add it to the queue.
        4. Keep a count of the number of courses processed.
        5. If the count of processed courses equals numCourses, return True; otherwise, return False.
        Example:
        Input: numCourses = 2, prerequisites = [[1,0]]
        Output: true
        Explanation: There are a total of 2 courses to take. 
        To take course 1 you should have finished course 0. So it is possible.
        """
        preMap = defaultdict(list)
        inDegree = [0] * numCourses
        for crs, pre in prerequisites:
            preMap[pre].append(crs)
            inDegree[crs] += 1
        
        queue = [i for i in range(numCourses) if inDegree[i] == 0]
        count = 0
        
        while queue:
            crs = queue.pop(0)
            count += 1
            for next_crs in preMap[crs]:
                inDegree[next_crs] -= 1
                if inDegree[next_crs] == 0: #if inDegree of next course is 0 then add it to queue
                    queue.append(next_crs)
        
        return count == numCourses