class Bank(object):
    '''
    You are asked to implement a simple bank system. The bank has n accounts numbered from 1 to n. Each account has an initial balance, given by a 0-indexed integer array balance, where the i-th account has an initial balance of balance[i].
    Implement the Bank class:
    Bank(long[] balance) Initializes the object with the 0-indexed integer array balance.
    boolean transfer(int account1, int account2, long money) Transfers money from account1 to account2. Returns true if the transaction was successful, false otherwise. 
        A transaction is successful if account1 has at least money in its balance and account2 is a valid account number.
        boolean deposit(int account, long money) Deposits money into account. Returns true if the transaction was successful, false otherwise.
        boolean withdraw(int account, long money) Withdraws money from account. Returns true if the transaction was successful, false otherwise.
    Example 1:
        Input
            ["Bank", "withdraw", "transfer", "deposit", "transfer", "withdraw"]
            [[[10, 100, 20, 50, 30]], [3, 10], [5, 1, 20], [5, 20], [3, 4, 15], [10, 50]]
        Output
            [null, true, true, true, false, false]
        Explanation
            Bank bank = new Bank([10, 100, 20, 50, 30]); // Initializes the bank with 5 accounts with the given initial balances.
            bank.withdraw(3, 10); // return true, account 3 has enough balance.
            bank.transfer(5, 1, 20); // return true, account 5 has enough balance and account 1 is a valid account number.
            bank.deposit(5, 20); // return true, account 5 is a valid account number.
            bank.transfer(3, 4, 15); // return false, account 3 has only 10 left.
            bank.withdraw(10, 50); // return false, account 10 is not a valid account number.
    Intuition:
    1. The problem can be visualized as a simple banking system where we need to manage multiple accounts and 
        perform transactions such as transfers, deposits, and withdrawals. 
        By maintaining an array of balances for each account, we can efficiently check the validity of transactions 
        and update the balances accordingly.
    2. The use of a list to store the balances allows for constant time access and updates to the account balances. 
        By implementing methods for each type of transaction, we can encapsulate the logic for validating and 
        processing transactions, ensuring that the bank system operates correctly and efficiently.
        
    Steps:
    1. Initialize the Bank class with a list of balances for each account.
    2. Implement the transfer method to check if both accounts are valid and if the source account has sufficient funds. 
        If valid, deduct the amount from the source account and add it to the destination account.
    3. Implement the deposit method to check if the account is valid. If valid, add the amount to the account's balance.
    4. Implement the withdraw method to check if the account is valid and if it has sufficient funds. 
        If valid, deduct the amount from the account's balance.
    5. Return appropriate boolean values for each transaction based on the success or failure of the operation.

    Time Complexity: O(1) for each transaction operation (transfer, deposit, withdraw)
    Space Complexity: O(n) for storing the balances of n accounts
    '''

    def __init__(self, balance):
        """
        :type balance: List[int]
        """
        self.balance = balance

    def transfer(self, account1, account2, money):
        """
        :type account1: int
        :type account2: int
        :type money: int
        :rtype: bool
        """
        if 1 <= account1 <= len(self.balance) and 1 <= account2 <= len(self.balance):
            if self.balance[account1 - 1] >= money:
                self.balance[account1 - 1] -= money
                self.balance[account2 - 1] += money
                return True
        return False

    def deposit(self, account, money):
        """
        :type account: int
        :type money: int
        :rtype: bool
        """
        if 1 <= account <= len(self.balance):
            self.balance[account - 1] += money
            return True
        return False

    def withdraw(self, account, money):
        """
        :type account: int
        :type money: int
        :rtype: bool
        """
        if 1 <= account <= len(self.balance):
            if self.balance[account - 1] >= money:
                self.balance[account - 1] -= money
                return True
        return False    


# Your Bank object will be instantiated and called as such:
# obj = Bank(balance)
# param_1 = obj.transfer(account1,account2,money)
# param_2 = obj.deposit(account,money)
# param_3 = obj.withdraw(account,money)