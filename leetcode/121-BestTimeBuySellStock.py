class Solution(object):
    def maxProfit(self, prices):
        """
        :type prices: List[int]
        :rtype: int
        Input: prices = [7,1,5,3,6,4]
        Output: 5
        You want to maximize your profit by choosing a single day to buy one stock and choosing a different day in the 
        future to sell that stock.
        Atmost 1 Transaction - Kadane's algorithm
        Explanation: Buy on day 2 (price = 1) and sell on day 5 (price = 6), profit = 6-1 = 5.
        Note that buying on day 2 and selling on day 1 is not allowed because you must buy before you sell.
        Question: Find the maximum profit from a single buy and sell transaction in a list of stock prices.
        Approach:
        - Use two pointers to track the minimum buying price and the potential selling price.
        - Initialize the left pointer at the start and the right pointer at the next day.
        - Traverse the list, updating the maximum profit whenever a higher profit is found.
        - If the current price at the right pointer is lower than the price at the left pointer, move the left pointer 
            to the right pointer's position.
        - Continue until the end of the list.
        Why Two Pointers?
        The two-pointer approach allows us to efficiently track the minimum buying price and the potential selling price
        in a single pass through the list. 
        By maintaining the left pointer at the minimum price seen so far and the right pointer at the current price, 
        we can calculate the profit and update the maximum.
        Example:
        Input: prices = [7,6,4,3,1]
        Output: 0
        Explanation: No transaction is done, i.e., max profit = 0.
        Time : O(n)
        Space: O(1)
        Steps:
        1. create left and right pointer with value 0 and 1 respectively.
        2. variable maxP will hold maximum profit value
        3. traverse using right point with lenth of prices:
            - if price[left] < price[right]
                - update profit by max of maxP and (prices[right] - prices[left])
            - otherwise left pointer will become right pointer
            - increase right pointer
        4. return maxP
        """
        l , r = 0, 1
        maxP = 0
        while r < len(prices):
            if prices[l] < prices[r]: # If the price at the left pointer is less than the price at the right pointer, calculate profit
                profit = prices[r] - prices[l]
                maxP = max(maxP, profit)
            else:
                l = r # Move the left pointer to the right pointer
            r += 1 # Move the right pointer to the next day
        return maxP

    def maxProfitKadane(self, prices):
        """
        :type prices: List[int]
        :rtype: int
        Input: prices = [7,1,5,3,6,4]
        Output: 5
        You want to maximize your profit by choosing a single day to buy one stock and choosing a different day in the 
        future to sell that stock.
        Atmost 1 Transaction - Kadane's algorithm
        Explanation: Buy on day 2 (price = 1) and sell on day 5 (price = 6), profit = 6-1 = 5.
        Note that buying on day 2 and selling on day 1 is not allowed because you must buy before you sell.
        Question: Find the maximum profit from a single buy and sell transaction in a list of stock prices.
        Approach:
        - Use Kadane's algorithm to find the maximum subarray sum of the differences between consecutive prices.
        - Initialize variables for the current maximum profit and the overall maximum profit.
        - Traverse the list of prices, calculating the difference between consecutive days.
        - Update the current maximum profit and overall maximum profit accordingly.
        Example:
        Input: prices = [7,6,4,3,1]
        Output: 0
        Explanation: No transaction is done, i.e., max profit = 0.
        Time : O(n)
        Space: O(1)
        Steps:
        1. Initialize max_current and max_global to 0.
        2. Traverse through prices from index 1 to end:
            - Calculate difference between current price and previous price.
            - Update max_current with max of (max_current + difference) and 0.
            - Update max_global with max of max_global and max_current.
        3. Return max_global as the maximum profit.
        """
        max_current = max_global = 0
        for i in range(1, len(prices)):
            diff = prices[i] - prices[i - 1]
            max_current = max(max_current + diff, 0)
            max_global = max(max_global, max_current)
        return max_global