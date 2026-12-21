class Solution(object):
    def findMin(self, nums):
        """
        :type nums: List[int]
        :rtype: int
        Input: nums = [3,4,5,1,2]
        Output: 1
        Explanation: The original array was [1,2,3,4,5] rotated 3 times.
        Approach:
        - Use binary search to find the minimum element in the rotated sorted array.
        - Initialize two pointers, left and right, at the start and end of the array.
        - While left is less than right:
            - Calculate the mid index.
            - If the element at mid is greater than the element at right, the minimum is in the right half, 
                so move left to mid + 1.
            - Otherwise, the minimum is in the left half, so move right to mid.
        - Return the element at the left pointer, which will be the minimum element.
        Why Binary Search?
        Binary search is used here because the array is sorted and then rotated.
        By comparing the middle element with the rightmost element, we can determine which half of the 
        array contains the minimum element, allowing us to efficiently narrow down the search space.
        Steps:
        1. Initialize left and right pointers to the start and end of the array.
        2. While left is less than right:
            a. Calculate the mid index.
            b. If nums[mid] > nums[right], move left to mid + 1.
            c. Otherwise, move right to mid.
        3. Return nums[left], which is the minimum element.
        Complexity Analysis:
        - Time: O(log n) where n is the number of elements in the array,
          as we are halving the search space with each iteration.
        - Space: O(1) as we are using a constant amount of space.
        """
        left, right = 0, len(nums) - 1

        while left < right:
            mid = left + (right - left) // 2
            # If the middle element is greater than the rightmost element,
            # the minimum element must be in the right half of the array.
            if nums[mid] > nums[right]:
                left = mid + 1
            else:
                right = mid

        return nums[left]