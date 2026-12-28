from enum import Enum


class BudgetConstants(Enum):
    KEY_BUDGET_MONTH = "budget_month"
    KEY_USER_ID = "user_id"
    KEY_BUDGET_ID = "budget_id"
    KEY_NEW_BUDGET_LIMIT = "new_budget_limit"
    KEY_BUDGET_NAME = "budget_name"
    KEY_TRANSACTION_TYPE = "transaction_type"
    KEY_DESCRIPTION = "description"
    KEY_BUDGET_LIMIT = "budget_limit"


class APIConstants(Enum):    
    KEY_GET_METHOD = "GET"
    KEY_POST_METHOD = "POST"
    KEY_PUT_METHOD = "PUT"
    KEY_PATCH_METHOD = "PATCH"
    KEY_DELETE_METHOD = "DELETE"
    KEY_USER_ID_HEADER = "X-User-ID"
    

class GoalConstants(Enum):
    KEY_GOAL_ID = "goal_id"
    KEY_USER_ID = "user_id"
    KEY_GOAL_NAME = "goal_name"
    KEY_GOAL_DESCRIPTION = "goal_description"
    KEY_GOAL_TARGET_AMOUNT = "goal_target_amount"
    KEY_GOAL_CURRENT_AMOUNT = "goal_current_amount"
    KEY_GOAL_COMPLETED = "is_goal_completed"


class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"


class LimitConstants(Enum):
    KEY_MAX_AMOUNT = 2147483647
    KEY_MAX_TEXT_LENGTH = 255
    KEY_MAX_PAGE_NUMBER = 1000000000
    KEY_MAX_PAGE_SIZE = 1000
