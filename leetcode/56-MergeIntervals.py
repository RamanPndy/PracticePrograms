class Solution(object):
    def merge(self, intervals):
        """
        :type intervals: List[List[int]]
        :rtype: List[List[int]]
        Input: intervals = [[1,3],[2,6],[8,10],[15,18]]
        Output: [[1,6],[8,10],[15,18]]
        Explanation: Since intervals [1,3] and [2,6] overlap, merge them into [1,6].

        Question: Can you merge all overlapping intervals in the given list of intervals?
        Approach:
        - Sort the intervals based on the start time.
        - Initialize the result array with the first interval.
        - Iterate through the remaining intervals and merge them if they overlap with the last interval in the result array.
        - If they do not overlap, simply append the current interval to the result array.
        - Return the result array containing the merged intervals.

        Why Sorting?
        Sorting the intervals based on their start times allows us to easily identify overlapping intervals.
        By processing the intervals in order, we can efficiently merge them without needing to check every 
        pair of intervals, which would be less efficient.

        Why this Approach?
        This approach is efficient because it reduces the problem to a single pass through the sorted intervals.
        By maintaining a result array and only checking the last interval for overlaps, we minimize the number 
        of comparisons needed, leading to a time complexity of O(n log n) due to the sorting step.

        Time complexity: O(n log n), where n is the number of intervals, due to the sorting step.
        Space complexity: O(n), as we are using a result array to store the merged intervals.
        Steps:
        1. sort all given intervals
        2. put first in result array
        3. iterate through all remaining intervals
            - get end of last interval from last entry of result array
            - if last interval end >= current interval start then update last interval end with maximum of current 
                interval end and last interval end
            - else append current interval in result array
        4. return result
        """
        intervals = sorted(intervals)
        res = [intervals[0]]
        for start, end in intervals[1:]:
            lastEnd = res[-1][1]
            # If the last interval's end is greater than or equal to the current interval's start, they overlap
            if lastEnd >= start:
                res[-1][1] = max(lastEnd, end)
            else:
                res.append([start, end])
        return res