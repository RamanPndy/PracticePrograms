class Solution(object):
    def getDistances(self, arr):
        """
        :type arr: List[int]
        :rtype: List[int]
        You are given a 0-indexed array of n integers arr.
        The interval between two elements in arr is defined as the absolute difference between their indices. 
        More formally, the interval between arr[i] and arr[j] is |i - j|.
        Return an array intervals of length n where intervals[i] is the sum of intervals between arr[i] and 
        each element in arr with the same value as arr[i].
        Note: |x| is the absolute value of x.
        Example 1:
            Input: arr = [2,1,3,1,2,3,3]
            Output: [4,2,7,2,4,5,6]
            Explanation:
            - For index 0: arr[0] = 2, the other element with value 2 is at index 4. The interval is |0 - 4| = 4.
            - For index 1: arr[1] = 1, the other element with value 1 is at index 3. The interval is |1 - 3| = 2.
            - For index 2: arr[2] = 3, the other elements with value 3 are at indices 5 and 6. 
                The intervals are |2 - 5| + |2 - 6| = 3 + 4 = 7
            - For index 3: arr[3] = 1, the other element with value 1 is at index 1. The interval is |3 - 1| = 2.
            - For index 4: arr[4] = 2, the other element with value 2 is at index 0. The interval is |4 - 0| = 4.
            - For index 5: arr[5] = 3, the other elements with value 3 are at indices 2 and 6. 
                The intervals are |5 - 2| + |5 - 6| = 3 + 1 = 4
            - For index 6: arr[6] = 3, the other elements with value 3 are at indices 2 and 5. 
                The intervals are |6 - 2| + |6 - 5| = 4 + 1 = 5
        Intuition:
        1. The problem can be visualized as a mapping of each unique value in the array to its corresponding indices. 
            By maintaining a record of the indices for each unique value, we can efficiently calculate the 
            sum of intervals for each element in the array.
        2. The use of a dictionary to store the indices of each unique value allows for quick access and 
            aggregation of intervals. 
            By iterating through the array and populating this dictionary, we can then compute the sum of intervals 
            for each element based on its recorded indices.
        3. The approach ensures that we only consider elements with the same value when calculating intervals, 
            thereby optimizing the computation and avoiding unnecessary calculations.
        
        Steps:
        1. Initialize a dictionary to map each unique value in the array to a list of its corresponding indices.
        2. Iterate through the array and populate the dictionary with the indices for each unique value.
        3. For each unique value, calculate the sum of intervals for each of its indices by iterating through 
            the list of indices and computing the absolute differences.
        4. Store the computed sum of intervals in the result array at the corresponding indices.
        5. Return the result array containing the sum of intervals for each element in the original array.

        Time Complexity: O(n^2) for calculating the sum of intervals for each unique value, 
            where n is the length of the array.
        Space Complexity: O(n) for storing the indices of each unique value in the dictionary, 
            where n is the length of the array.
        """
        n = len(arr)
        intervals = [0] * n
        value_indices = {}
        
        for i, val in enumerate(arr):
            if val not in value_indices:
                value_indices[val] = []
            value_indices[val].append(i)
        
        for val, indices in value_indices.items():
            for i in range(len(indices)):
                intervals[indices[i]] = sum(abs(indices[i] - idx) for idx in indices)
        
        return intervals