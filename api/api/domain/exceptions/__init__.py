from fastapi import HTTPException
from starlette import status

class BudgetNotFoundException(HTTPException):
    def __init__(self, detail: str = "Budget not found."):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail
        )

class GoalNotFoundException(HTTPException):
    def __init__(self, detail: str = "Goal not found."):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail
        )

class TransactionNotFoundException(HTTPException):
    def __init__(self, detail: str = "Transaction not found."):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail
        )

class TransactionChangedException(HTTPException):
    def __init__(self, detail: str = "The transaction was changed by another request. Please try again."):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail
        )

class BudgetRequiredException(HTTPException):
    def __init__(self, detail: str = "A budget is required for an expense."):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail
        )

class UserNotFoundException(HTTPException):
    def __init__(self, detail: str = "User not found."):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail
        )

class InvalidCredentialsException(HTTPException):
    def __init__(self, detail: str = "Invalid credentials."):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail
        )

class UserAlreadyExistsException(HTTPException):
    def __init__(self, detail: str = "User already exists."):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail
        )

class BudgetAlreadyExistsException(HTTPException):
    def __init__(self, detail: str = "Budget already exists."):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail
        )

class BudgetHasTransactionsException(HTTPException):
    def __init__(self, detail: str = "Budget cannot be deleted because there are transaction entries related to this budget."):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail
        )

class GoalAlreadyExistsException(HTTPException):
    def __init__(self, detail: str = "Goal already exists."):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail
        )

class InvalidGoalDateException(HTTPException):
    def __init__(self, detail: str = "Target month cannot be before the start month."):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail
        )

class AmountLimitExceededException(HTTPException):
    def __init__(self, detail: str = "Total would exceed the largest supported amount."):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail
        )
