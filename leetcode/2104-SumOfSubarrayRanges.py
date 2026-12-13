class Solution(object):
    def subArrayRanges(self, nums):
        """
        :type nums: List[int]
        :rtype: int
        You are given an integer array nums. The range of a subarray of nums is the difference between the 
        largest and smallest element in the subarray.
        Return the sum of all subarray ranges of nums.
        A subarray is a contiguous non-empty sequence of elements within an array.
        Example 1:
            Input: nums = [1,2,3]
            Output: 4
            Explanation: The 6 subarrays of nums are the following:
            [1], range = largest - smallest = 1 - 1 = 0
            [2], range = 2 - 2 = 0
            [3], range = 3 - 3 = 0
            [1,2], range = 2 - 1 = 1
            [2,3], range = 3 - 2 = 1
            [1,2,3], range = 3 - 1 = 2
            So the sum of all ranges is 0 + 0 + 0 + 1 + 1 + 2 = 4.
        Example 2:
            Input: nums = [1,3,3]
            Output: 4
            Explanation: The 6 subarrays of nums are the following:
            [1], range = 1 - 1 = 0
            [3], range = 3 - 3 = 0
            [3], range = 3 - 3 = 0
            [1,3], range = 3 - 1 = 2
            [3,3], range = 3 - 3 = 0
            [1,3,3], range = 3 - 1 = 2
            So the sum of all ranges is 0 + 0 + 0 + 2 + 0 + 2 = 4.
        Intuition:
        1. The problem can be visualized as a brute-force approach where we need to calculate the range for 
            every possible subarray of the given array. 
            By iterating through all possible starting and ending indices of subarrays, we can determine 
            the minimum and maximum values for each subarray and compute the range accordingly.
        2. The use of nested loops allows us to systematically explore all subarrays, ensuring that we 
            capture every possible combination of elements. 
            By maintaining variables to track the minimum and maximum values within each subarray, 
            we can efficiently compute the range without needing to create additional data structures or 
            perform unnecessary computations.
        Steps:
        1. Initialize a variable total to accumulate the sum of all subarray ranges.
        2. Use two nested loops to iterate through all possible subarrays of nums.
            - The outer loop iterates through each starting index i of the subarray.
            - The inner loop iterates through each ending index j of the subarray, 
                starting from the current starting index i.
        3. For each subarray defined by the indices i and j, maintain two variables min_val and max_val 
            to track the minimum and maximum values within that subarray.
            - Update min_val and max_val as you iterate through the elements of the subarray
        4. Calculate the range for the current subarray as max_val - min_val and add it to the total.
        5. After iterating through all possible subarrays, return the accumulated total as the final result.

        Time Complexity: O(n^2) for iterating through all possible subarrays, where n is the length of nums.
        Space Complexity: O(1) for using a constant amount of space to store the total
        """
        total = 0
        n = len(nums)
        for i in range(n):
            min_val = nums[i]
            max_val = nums[i]
            for j in range(i, n):
                min_val = min(min_val, nums[j])
                max_val = max(max_val, nums[j])
                total += max_val - min_val
        return total