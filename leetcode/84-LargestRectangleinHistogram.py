class Solution(object):
    def largestRectangleArea(self, heights):
        """
        :type heights: List[int]
        :rtype: int
        Input: heights = [2,1,5,6,2,3]
        Output: 10
        Explanation: The largest rectangle has area = 10 (5*2).
        Intuition: 
        Use a stack to keep track of the indices of the bars in the histogram. 
        When we encounter a bar that is shorter than the bar at the index stored at the top of the stack, 
        we pop from the stack and calculate the area of the rectangle that can be formed with the popped bar 
        as the shortest bar. 
        We continue this process until we have processed all bars in the histogram.
        Why Stack?
        The stack helps us keep track of the indices of the bars in the histogram in a way that allows us to 
        efficiently calculate the area of rectangles formed by the bars. 
        By maintaining the indices of the bars in the stack, we can easily determine the width of the rectangle 
        that can be formed with the popped bar as the shortest bar, which is essential for calculating the area.
        Why Append a Zero Height?
        Appending a zero height to the end of the heights list ensures that all bars are processed and the stack is 
        emptied by the end of the iteration. 
        This allows us to calculate the area for all bars in the histogram, including those that may not have been 
        processed if they were taller than the last bar in the original heights list. 
        By appending a zero height, we guarantee that the stack will be emptied and all areas will be calculated, 
        ensuring that we find the maximum area of the rectangle that can be formed in the histogram.
        Steps:
        1. Initialize an empty stack and a variable to keep track of the maximum area.
        2. Append a zero height to the end of the heights list to ensure that all bars are processed.
        3. Iterate through the heights list:
            a. While the stack is not empty and the current height is less than the height of the bar at the 
                index stored at the top of the stack, pop from the stack and calculate the area of the rectangle 
                that can be formed with the popped bar as the shortest bar. 
                Update the maximum area if the calculated area is larger.
            b. Push the current index onto the stack.
        4. Return the maximum area found.
        Time Complexity: O(n), where n is the number of bars in the histogram, 
        as we process each bar at most twice (once when pushing onto the stack and once when popping from the stack).
        Space Complexity: O(n), where n is the number of bars in the histogram, 
        as we may store all indices in the stack in the worst case.
        Note: The appended zero height ensures that all bars are processed and the stack is emptied by the end of the 
        iteration, allowing us to calculate the area for all bars in the histogram.
        """
        stack = []
        max_area = 0
        heights.append(0)  # Append a zero height to flush out remaining bars in the stack

        for i in range(len(heights)):
            while stack and heights[i] < heights[stack[-1]]:
                h = heights[stack.pop()]
                w = i if not stack else i - stack[-1] - 1 # Calculate the width of the rectangle
                max_area = max(max_area, h * w)
            stack.append(i)

        return max_area