class Solution(object):
    def maxProduct(self, nums):
        """
        :type nums: List[int]
        :rtype: int
        Input: nums = [2,3,-2,4]
        Output: 6
        Explanation: [2,3] has the largest product 6.
        The intuition behind this approach is that a subarray with maximum product can be obtained by multiplying 
        the maximum product of its previous subarray with the current element 
        (if the current element is positive) or the minimum product of its previous subarray with the 
        current element (if the current element is negative). 
        We keep track of both the maximum and minimum products because a negative number can also 
        result in a maximum product if multiplied by another negative number.
        Question:
        Find the contiguous subarray within an array (containing at least one number) which has the largest product.

        Approach:
        - Use dynamic programming to keep track of the maximum and minimum products ending at each index.
        - Update the result with the maximum product found so far.
        Why Dynamic Programming?
        Dynamic programming is used here because the maximum product subarray ending at a particular index
        depends on the maximum and minimum products of the previous index.
        By storing these values, we can efficiently compute the maximum product for each index in a single pass 
        through the array, leading to an optimal solution.
        Steps:
        1. create 2 arrays maxProd and minProd of the same length as nums and fill 0 in it
        2. put num[0] in both maxProd and minProd at first index and assign same to result
        3. traverse remaining nums from index 1 by index
            - if current num is positive
                maxProd[i] = max(current num, previous value from maxProd * current num)
                minProd[i] = min(current num, previous value from minProd * current num)
            else
                maxProd[i] = max(current num, previous value from minProd * current num)
                minProd[i] = min(current num, previous value from maxProd * current num)
        4. update result with maxProd with current index
        Complexity Analysis:
        - Time: O(n) where n is the number of elements in the array.
        - Space: O(n) due to the use of two additional arrays maxProd and minProd.
        """
        maxProd = [0 for i in range(len(nums))]
        minProd = [0 for i in range(len(nums))]
        maxProd[0] = minProd[0] = result = nums[0]
        for i in range(1, len(nums)):
            current_num = nums[i]
            if current_num >= 0:
                # If the current number is positive, the maximum product ending at this index is 
                # either the current number itself or the product of the current number and the 
                # maximum product ending at the previous index.
                maxProd[i] = max(current_num, maxProd[i-1] * current_num) 
                # If the current number is positive, the minimum product ending at this index is 
                # either the current number itself or the product of the current number and the 
                # minimum product ending at the previous index.
                minProd[i] = min(current_num, minProd[i-1] * current_num)
            else:
                # If the current number is negative, the maximum product ending at this index is 
                # either the current number itself or the product of the current number and the 
                # minimum product ending at the previous index.
                maxProd[i] = max(current_num, minProd[i-1] * current_num)
                # If the current number is negative, the minimum product ending at this index is 
                # either the current number itself or the product of the current number and the 
                # maximum product ending at the previous index.
                minProd[i] = min(current_num, maxProd[i-1] * current_num)
            result = max(result, maxProd[i])
        return result