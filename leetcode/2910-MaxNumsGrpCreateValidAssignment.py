from collections import Counter

class Solution(object):
    def minGroupsForValidAssignment(self, balls):
        """
        :type balls: List[int]
        :rtype: int
        You are given a collection of numbered balls and instructed to sort them into boxes for a nearly 
        balanced distribution. 
        There are two rules you must follow:
        1. Balls with the same box must have the same value. But, if you have more than one ball with the same number, 
        you can put them in different boxes.
        2. The biggest box can only have one more ball than the smallest box.
        Return the fewest number of boxes to sort these balls following these rules.
        Example 1:
            Input: balls = [3,2,3,2,3]
            Output: 2

            Explanation:
            We can sort balls into boxes as follows:

            [3,3,3]
            [2,2]
            The size difference between the two boxes doesn't exceed one.
        Example 2:
            Input: balls = [1,2,3,4]
            Output: 4

            Each value occurs once, and a box cannot contain different values.
        Example 3:
            Input: balls = [10,10,10,3,1,1]
            Output: 4

            Explanation:

            We can sort balls into boxes as follows:

            [10]
            [10,10]
            [3]
            [1,1]

        Intuition:
        1. The problem can be visualized as a distribution problem where we need to allocate balls into boxes 
            while adhering to specific constraints. 
            The key is to recognize that the frequency of each ball value plays a crucial role in determining 
            the minimum number of boxes required.
        2. By counting the occurrences of each ball value, we can determine how many boxes are needed for each 
            unique value. 
            The challenge is to ensure that the size difference between the largest and smallest boxes does not 
            exceed one, which can be achieved by carefully distributing the balls based on their frequencies.
        Steps:
        1. Count the frequency of each unique ball value using a Counter.
        2. Iterate through possible group sizes, starting from the largest possible size down to 1. 
            For each group size, calculate how many groups can be formed for each unique ball value
            based on its frequency. 
            Ensure that the total number of groups formed does not violate the size difference constraint.

            How to calculate the number of groups for a given frequency and group size ?
            - For a given frequency f and group size k, the number of groups needed can be calculated as:
                groups = (f + k) // (k + 1)
            - This formula ensures that the groups are distributed in a way that adheres to the size difference constraint. 
            - If the calculated number of groups exceeds the available frequency, we break out of the loop and 
                try the next smaller group size.

            Why this formula works ?
            - The formula (f + k) // (k + 1) effectively distributes the frequency f into groups of size k or k + 1.
            - The addition of k in the numerator accounts for the possibility of having one extra ball in some groups, 
                ensuring that the size difference constraint is satisfied.
            - The integer division by (k + 1) gives the number of complete groups that can be formed, while also 
                considering any remaining balls that may need to be placed in an additional group.

        3. If a valid distribution is found for a particular group size, return the total number of groups formed. 
            If no valid distribution is found for any group size, return 0 (though this case should not occur given the problem constraints).

        4. Return the minimum number of groups that can be formed while satisfying the constraints.

        Time Complexity: O(n) for counting frequencies and O(k) for iterating through possible group sizes, 
        where n is the number of balls and k is the maximum frequency of any ball value
        Space Complexity: O(k) for storing frequencies, where k is the number of unique ball values.

        Dry Run:
        Input: balls = [3,2,3,2,3]
        1. Count frequencies: {3: 3, 2: 2}
        2. Try group sizes from 3 down to 1:
            - For group size 3:
                - For frequency 3: groups = (3 + 3) // (3 + 1) = 1
                - For frequency 2: groups = (2 + 3) // (3 + 1) = 1
                - Total groups = 2 (valid)
            - For group size 2:
                - For frequency 3: groups = (3 + 2) // (2 + 1) = 1
                - For frequency 2: groups = (2 + 2) // (2 + 1) = 1
                - Total groups = 2 (valid)
            - For group size 1:
                - For frequency 3: groups = (3 + 1) // (1 + 1) = 2
                - For frequency 2: groups = (2 + 1) // (1 + 1) = 1
                - Total groups = 3 (valid)
        3. The minimum number of groups is 2.
        """
        frequencies = list(Counter(balls).values())

        if not frequencies:
            return 0

        # Try the largest possible smaller group size first. For a candidate
        # size k, each value's groups must have size k or k + 1.
        for group_size in range(min(frequencies), 0, -1):
            total_groups = 0

            for frequency in frequencies:
                # Calculate the number of groups for the current frequency
                groups = (frequency + group_size) // (group_size + 1) 
                if groups * group_size > frequency: # If the calculated groups exceed the available frequency
                    break

                total_groups += groups
            else:
                return total_groups

# Example usage:
solution = Solution()
balls1 = [3, 2, 3, 2, 3]
assert solution.minGroupsForValidAssignment(balls1) == 2  # Output: 2
assert solution.minGroupsForValidAssignment([1, 2, 3, 4]) == 4
balls2 = [10, 10, 10, 3, 1, 1]
assert solution.minGroupsForValidAssignment(balls2) == 4  # Output: 4
assert solution.minGroupsForValidAssignment([7, 7, 7, 7, 7]) == 1