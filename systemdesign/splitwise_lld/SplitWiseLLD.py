from abc import ABC, abstractmethod
from enum import Enum
import uuid

class Notification(ABC):
    @abstractmethod
    def notify(msg):
        pass

class User:
    def __init__(self, name):
        self.id = uuid.uuid1()
        self.name = name
        self.balances = dict() # map of user_id and balances to which current user belonged to

class Expense:
    def __init__(self, desc, paid_by, amount, splits, group_id):
        self.id - uuid.uuid1()
        self.desc = desc
        self.paid_by = paid_by
        self.amount = amount
        self.splits = splits #all the splits belongs to an expense. list of objects of SplitAmount
        self.group_id = group_id

class SplitAmount:
    def __init__(self, user_id, amount):
        self.user_id = user_id
        self.amount = amount

class SplitStrategyType(Enum):
    EQUAL = 0
    EXACT = 1
    PERCENTAGE = 2

class SplitStrategy(ABC):
    @abstractmethod
    def split(self, total_amount, users, splits):
        pass

class EqualStrategy(SplitStrategy):
    def split(self, total_amount, users, splits):
        return super().split(total_amount, users, splits)

class ExactStrategy(SplitStrategy):
    def split(self, total_amount, users, splits):
        return super().split(total_amount, users, splits)

class PercentageStrategy(SplitStrategy):
    def split(self, total_amount, users, splits):
        return super().split(total_amount, users, splits)

class SplitStrategyFactory:
    def GetSplitStrategy(self, strategy_type):
        if strategy_type == SplitStrategyType.EQUAL:
            return EqualStrategy()
        elif strategy_type == SplitStrategyType.EXACT:
            return ExactStrategy()
        elif strategy_type == SplitStrategyType.PERCENTAGE:
            return PercentageStrategy()
        else:
            return TypeError("invalid strategy type")

class Group:
    def __init__(self, name):
        self.id = uuid.uuid1()
        self.name = name
        self.users = dict()
        self.expenses = dict() #map of pair of Splits
        self.balance = dict()

class Splitwise:
    def __init__(self):
        self.groups = dict()
        self.users = dict()

