class StockPrice(object):
    '''
    You are given a stream of records about a particular stock. Each record contains a timestamp and the corresponding price of the stock at that timestamp. The records may not be in chronological order, and there may be multiple records with the same timestamp.
    You are asked to implement a data structure that supports the following operations:
    1. update(timestamp, price): Updates the price of the stock at the given timestamp. If there are multiple records with the same timestamp, the latest update should be considered.
    2. current(): Returns the latest price of the stock based on the latest timestamp.
    3. maximum(): Returns the maximum price of the stock based on the records received so far.
    4. minimum(): Returns the minimum price of the stock based on the records received so far.
    Example 1:
        Input
            ["StockPrice", "update", "update", "current", "maximum", "update", "maximum", "update", "minimum"]
            [[], [1, 10], [2, 5], [], [], [1, 3], [], [4, 2], []]
        Output
            [null, null, null, 5, 10, null, 5, null, 2]
        Explanation
            StockPrice stockPrice = new StockPrice(); // Initializes the StockPrice object.
            stockPrice.update(1, 10); // Updates the price of the stock at timestamp 1 to 10.
            stockPrice.update(2, 5); // Updates the price of the stock at timestamp 2 to 5.
            stockPrice.current(); // return 5, the latest price is at timestamp 2.
            stockPrice.maximum(); // return 10, the maximum price is 10 at timestamp 1.
            stockPrice.update(1, 3); // Updates the price of the stock at timestamp 1 to 3.
            stockPrice.maximum(); // return 5, the maximum price is 5 at timestamp 2.
            stockPrice.update(4, 2); // Updates the price of the stock at timestamp 4 to 2.
            stockPrice.minimum(); // return 2, the minimum price is 2 at timestamp 4.
    Intuition:
    1. The problem can be visualized as a time series data structure where we need to maintain the latest price, 
        maximum price, and minimum price of a stock based on incoming records.
    2. By using a dictionary to store the prices at each timestamp, we can efficiently update the prices and 
        retrieve the latest price. 
        Additionally, we can maintain variables to track the maximum and minimum prices as we process the updates.
    3. The use of a dictionary allows for constant time complexity for updates and retrievals, while maintaining 
        the maximum and minimum prices can be done in linear time by iterating through the dictionary values 
        when necessary.

    Steps:
    1. Initialize a dictionary to store the prices at each timestamp, and variables to track the latest timestamp, 
        maximum price, and minimum price.
    2. Implement the update method to update the price at the given timestamp in the dictionary. 
        If the timestamp is greater than the latest timestamp, update the latest timestamp. 
        Update the maximum and minimum prices accordingly.
    3. Implement the current method to return the price at the latest timestamp from the dictionary.
    4. Implement the maximum method to return the maximum price tracked so far.
    5. Implement the minimum method to return the minimum price tracked so far.
    6. Return the results of the current, maximum, and minimum methods as needed based on the operations performed.

    Time Complexity: O(1) for update, current, maximum, and minimum operations, as we are using a dictionary for 
        constant time access and maintaining variables for maximum and minimum prices.
    Space Complexity: O(n) for storing the prices at each timestamp in the dictionary, where n is the number of 
        unique timestamps.
    '''

    def __init__(self):
        """
        Initialize your data structure here.
        """
        self.prices = {}
        self.latest_timestamp = 0
        self.max_price = float('-inf')
        self.min_price = float('inf')
        
    def update(self, timestamp, price):
        """
        :type timestamp: int
        :type price: int
        :rtype: None
        """
        if timestamp > self.latest_timestamp:
            self.latest_timestamp = timestamp
        self.prices[timestamp] = price
        self.max_price = max(self.max_price, price)
        self.min_price = min(self.min_price, price)
        
    def current(self):
        """
        :rtype: int
        """
        return self.prices.get(self.latest_timestamp, 0)
        
    def maximum(self):
        """
        :rtype: int
        """
        return self.max_price

    def minimum(self):
        """
        :rtype: int
        """
        return self.min_price
        


# Your StockPrice object will be instantiated and called as such:
# obj = StockPrice()
# obj.update(timestamp,price)
# param_2 = obj.current()
# param_3 = obj.maximum()
# param_4 = obj.minimum()