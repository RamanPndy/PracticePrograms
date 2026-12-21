class Solution(object):
    def lengthOfLongestSubsequence(self, nums, target):
        """
        :type nums: List[int]
        :type target: int
        :rtype: int
        You are given a 0-indexed array of integers nums, and an integer target.
        Return the length of the longest subsequence of nums that sums up to target. 
        If no such subsequence exists, return -1.

        A subsequence is an array that can be derived from another array by deleting 
        some or no elements without changing the order of the remaining elements.

        Example 1:
            Input: nums = [4,3,1,2,5], target = 6
            Output: 2
            Explanation:
            The longest subsequence that sums up to 6 is [4,2].
        Example 2:
            Input: nums = [1,2,3], target = 7
            Output: -1
            Explanation:
            There is no subsequence that sums up to 7.
        Intuition:
        1. The problem can be visualized as a dynamic programming problem where we need to find the longest subsequence 
            that sums up to a specific target. 
            By maintaining a mapping of sums to their corresponding maximum lengths, we can efficiently track the 
            longest subsequence for each possible sum.
        2. The use of a dictionary to store the maximum length of subsequences for each sum allows us to avoid 
            redundant calculations and efficiently update the lengths as we iterate through the array.
        
        Steps:
        1. Initialize a dictionary dp where the keys are sums and the values are the maximum lengths of subsequences 
            that achieve those sums. Start with dp[0] = 0, representing the empty subsequence.
        2. Iterate through each number in the nums array. For each number, create a new dictionary new_dp to store 
            the updated sums and lengths.
        3. For each existing sum in dp, calculate the new sum by adding the current number. 
            If the new sum is less than or equal to the target, update new_dp with the maximum length for that new sum.
        4. After processing all existing sums for the current number, update dp to be new_dp. 
            This ensures that we only consider subsequences that include the current number.
        5. After processing all numbers in nums, check if the target sum exists in dp. If it does, 
            return the corresponding length; otherwise, return -1 to indicate that no valid subsequence exists.

        Time Complexity: O(n * m) where n is the length of nums and m is the number of unique sums encountered.
        Space Complexity: O(m) where m is the number of unique sums stored in dp.

        Dry Run:
        Input: nums = [4,3,1,2,5], target = 6
        1. Initialize dp = {0: 0}
        2. Process number 4:
            - new_dp = {0: 0}
            - For sum 0: new_sum = 0 + 4 = 4, update new_dp[4] = max(0, 0 + 1) = 1
            - dp = {0: 0, 4: 1}
        3. Process number 3:
            - new_dp = {0: 0, 4: 1}
            - For sum 0: new_sum = 0 + 3 = 3, update new_dp[3] = max(0, 0 + 1) = 1
            - For sum 4: new_sum = 4 + 3 = 7 (exceeds target, skip)
            - dp = {0: 0, 4: 1, 3: 1}
        4. Process number 1:
            - new_dp = {0: 0, 4: 1, 3: 1}
            - For sum 0: new_sum = 0 + 1 = 1, update new_dp[1] = max(0, 0 + 1) = 1
            - For sum 4: new_sum = 4 + 1 = 5, update new_dp[5] = max(0, 1 + 1) = 2
            - For sum 3: new_sum = 3 + 1 = 4, update new_dp[4] = max(1, 1 + 1) = 2
            - dp = {0: 0, 4: 2, 3: 1, 1: 1, 5: 2}
        5. Process number 2:
            - new_dp = {0: 0, 4: 2, 3: 1, 1: 1, 5: 2}
            - For sum 0: new_sum = 0 + 2 = 2, update new_dp[2] = max(0, 0 + 1) = 1
            - For sum 4: new_sum = 4 + 2 = 6, update new_dp[6] = max(0, 2 + 1) = 3
            - For sum 3: new_sum = 3 + 2 = 5, update new_dp[5] = max(2, 1 + 1) = 2
            - For sum 1: new_sum = 1 + 2 = 3, update new_dp[3] = max(1, 1 + 1) = 2
            - For sum 5: new_sum = 5 + 2 = 7 (exceeds target, skip)
            - dp = {0: 0, 4: 2, 3: 2, 1: 1, 5: 2, 2: 1, 6: 3}
        6. Process number 5:
            - new_dp = {0: 0, 4: 2, 3: 2, 1: 1, 5: 2, 2: 1, 6: 3}
            - For sum 0: new_sum = 0 + 5 = 5, update new_dp[5] = max(2, 0 + 1) = 2
            - For sum 4: new_sum = 4 + 5 = 9 (exceeds target, skip)
            - For sum 3: new_sum = 3 + 5 = 8 (exceeds target, skip)
            - For sum 1: new_sum = 1 + 5 = 6, update new_dp[6] = max(3, 1 + 1) = 3
            - For sum 5: new_sum = 5 + 5 = 10 (exceeds target, skip)
            - For sum 2: new_sum = 2 + 5 = 7 (exceeds target, skip)
            - For sum 6: new_sum = 6 + 5 = 11 (exceeds target, skip)
            - dp = {0: 0, 4: 2, 3: 2, 1: 1, 5: 2, 2: 1, 6: 3}
        7. Check dp for target 6: dp[6] = 3, so return 3 as the length of the longest subsequence that sums to target.
        """
        dp = {0: 0}  # Dictionary to store the maximum length of subsequence for each sum

        for num in nums:
            new_dp = dp.copy()  # Create a copy of the current state of dp
            for s in dp:
                new_sum = s + num
                if new_sum <= target:
                    # Update the maximum length for the new sum in new_dp
                    new_dp[new_sum] = max(new_dp.get(new_sum, 0), dp[s] + 1)
            dp = new_dp  # Update dp to the new state

        return dp.get(target, -1)  # Return the length of the longest subsequence that sums to target, or -1 if it doesn't exist