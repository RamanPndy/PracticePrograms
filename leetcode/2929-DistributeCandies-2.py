class Solution(object):
    def distributeCandies(self, n, limit):
        """
        :type n: int
        :type limit: int
        :rtype: int
        You are given two positive integers n and limit.
        Return the total number of ways to distribute n candies among 3 children such that no child gets 
        more than limit candies.
        Example 1:
            Input: n = 7, limit = 4
            Output: 6
            Explanation:
            The valid distributions are:
            (3, 3, 1)
            (3, 1, 3)
            (1, 3, 3)
            (2, 2, 3)
            (2, 3, 2)
            (3, 2, 2)
        Example 2:
            Input: n = 8, limit = 4
            Output: 5
            Explanation:
            The valid distributions are:
            (4, 4, 0)
            (4, 0, 4)
            (0, 4, 4)
            (3, 3, 2)
            (3, 2, 3)
        Intuition:
        1. The problem can be visualized as a combinatorial distribution problem where we need to allocate a 
            fixed number of candies (n) among a fixed number of children (3) while adhering to a maximum limit 
            on the number of candies each child can receive. 
            The goal is to count the number of valid distributions that satisfy these constraints.
        2. By iterating through all possible distributions of candies to the first two children, we can calculate 
            the number of candies that would be left for the third child. 
            If the number of candies left for the third child is within the specified limit, 
            we can count that distribution as valid.
        3. The use of nested loops allows us to systematically explore all possible combinations of candy 
            distributions for the first two children, while ensuring that the total number of candies does not 
            exceed n and that no child receives more than the specified limit of candies.
        Steps:
        1. Initialize a counter to keep track of the number of valid distributions.
        2. Use two nested loops to iterate through all possible distributions of candies to the first two children, 
            ensuring that the number of candies given to each child does not exceed the specified limit.
        3. For each valid distribution of the first two children, calculate the number of candies left for the 
            third child.
        4. If the number of candies left for the third child is within the specified limit, increment the counter.
        5. Return the counter as the total number of valid distributions.

        Time Complexity: O(n^2) for iterating through all possible distributions of candies to the first two children,
        where n is the total number of candies.
        Space Complexity: O(1) for using a constant amount of space to store the counter
        """
        count = 0

        for i in range(min(n, limit) + 1):
            for j in range(min(n - i, limit) + 1):
                k = n - i - j
                if 0 <= k <= limit:
                    count += 1

        return count
        