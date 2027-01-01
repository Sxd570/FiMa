from enum import Enum
from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Optional, List, Union, Any
from constants import LimitConstants
from domain.models.io_models.field_types import NAME_PATTERN, MONTH_PATTERN, reject_boolean

class GoalDetail(BaseModel):
    goal_id: Optional[str] = Field(None, description="Unique identifier for the goal")
    goal_name: Optional[str] = Field(None, description="Name of the goal")
    goal_description: Optional[str] = Field(None, description="Description of the goal")
    goal_target_amount: Optional[float] = Field(None, description="Target amount for the goal")
    goal_current_amount: Optional[float] = Field(None, description="Current amount towards the goal")
    goal_remaining_amount: Optional[float] = Field(None, description="Remaining amount to reach the goal")
    goal_percentage: Optional[float] = Field(None, description="Percentage of the goal achieved")
    is_goal_reached: Optional[bool] = Field(None, description="Indicates if the goal has been reached")
    goal_start_date: Optional[str] = Field(None, description="Month the goal was started, in YYYY-MM format")
    goal_target_date: Optional[str] = Field(None, description="Month to reach the goal by, in YYYY-MM format")

class AddGoalDetailDBRequest(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    goal_id: str = Field(..., description="Unique identifier for the goal")
    goal_name: str = Field(..., description="Name of the goal")
    goal_description: Optional[str] = Field(None, description="Description of the goal")
    goal_target_amount: float = Field(..., description="Target amount for the goal")
    goal_current_amount: float = Field(..., description="Current amount towards the goal", ge=0.0)
    goal_start_date: str = Field(..., description="Month the goal was started, in YYYY-MM format")
    goal_target_date: Optional[str] = Field(None, description="Month to reach the goal by, in YYYY-MM format")


class EditGoalDetailDBRequest(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    goal_id: str = Field(..., description="Unique identifier for the goal")
    goal_name: Optional[str] = Field(None, description="Name of the goal")
    goal_description: Optional[str] = Field(None, description="Description of the goal")
    goal_target_amount: Optional[float] = Field(None, description="Target amount for the goal")
    goal_current_amount: Optional[float] = Field(None, description="Current amount towards the goal", ge=0.0)
    goal_target_date: Optional[str] = Field(None, description="Month to reach the goal by, in YYYY-MM format")


class DeleteGoalDetailPayload(BaseModel):
    goal_id: str = Field(..., description="Unique identifier for the goal to be deleted")
    user_id: Optional[str] = Field(
        None, description="Unique identifier for the user, if applicable"
    )


class DeleteGoalDetailDBRequest(BaseModel):
    goal_id: str = Field(
        ..., description="Unique identifier for the goal to be deleted"
    )
    user_id: Optional[str] = Field(
        None, description="Unique identifier for the user, if applicable"
    )


class AddAmountToGoalDetailPayload(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    goal_id: str = Field(..., description="Unique identifier for the goal")
    amount_to_add: int = Field(
        ..., description="Amount to be added to the goal", ge=0.0
    )


class AddAmountToGoalDetailRequest(BaseModel):
    amount_to_add: int = Field(
        ...,
        description="Whole amount to add to what is already saved",
        examples=[5000],
        ge=0,
        le=LimitConstants.KEY_MAX_AMOUNT.value,
    )

    @field_validator("amount_to_add", mode="before")
    @classmethod
    def amount_is_not_boolean(cls, value):
        return reject_boolean(value)


class AddAmountToGoalDetailDBRequest(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    goal_id: str = Field(..., description="Unique identifier for the goal")
    amount_to_add: float = Field(
        ..., description="Amount to be added to the goal", ge=0.0
    )


class GetGoalsDBRequest(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    limit: Optional[int] = Field(None, description="Number of goals to return")
    offset: Optional[int] = Field(None, description="Offset for pagination")


class GetGoalDetailsPayload(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    page_number: Optional[int] = Field(None, ge=1, description="Page to return, default 1")
    page_size: Optional[int] = Field(None, ge=1, description="Number of items per page, default 10")


class CreateGoalDetailRequest(BaseModel):
    # Names are saved without the spaces around them, and cannot be only spaces
    model_config = ConfigDict(str_strip_whitespace=True)

    goal_name: str = Field(
        ...,
        description="Name of the savings goal",
        examples=["New laptop"],
        min_length=1,
        max_length=LimitConstants.KEY_MAX_TEXT_LENGTH.value,
        pattern=NAME_PATTERN,
    )
    goal_description: Optional[str] = Field(
        None,
        description="Optional note about the goal",
        examples=["Save for a work laptop"],
        max_length=LimitConstants.KEY_MAX_TEXT_LENGTH.value,
    )
    goal_target_amount: int = Field(
        ...,
        description="Amount to be saved, as a whole amount",
        examples=[80000],
        gt=0,
        le=LimitConstants.KEY_MAX_AMOUNT.value,
    )
    goal_target_date: Optional[str] = Field(
        None,
        description="Optional month to reach the goal by, in YYYY-MM format",
        examples=["2027-06"],
        pattern=MONTH_PATTERN,
    )

    @field_validator("goal_target_amount", mode="before")
    @classmethod
    def amount_is_not_boolean(cls, value):
        return reject_boolean(value)

class CreateGoalDetailPayload(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    goal_name: str = Field(..., description="Name of the goal")
    goal_description: Optional[str] = Field(None, description="Description of the goal")
    goal_target_amount: float = Field(..., description="Target amount for the goal")
    goal_target_date: Optional[str] = Field(None, description="Month to reach the goal by, in YYYY-MM format")


class UpdateGoalDetailPayload(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    goal_id: str = Field(..., description="Unique identifier for the goal")
    goal_name: Optional[str] = Field(None, description="Name of the goal")
    goal_description: Optional[str] = Field(None, description="Description of the goal")
    goal_target_amount: Optional[float] = Field(
        None, description="Target amount for the goal"
    )
    goal_current_amount: Optional[float] = Field(
        None, description="Current amount towards the goal", ge=0.0
    )
    goal_target_date: Optional[str] = Field(None, description="Month to reach the goal by, in YYYY-MM format")


class UpdateGoalDetailRequest(BaseModel):
    # Names are saved without the spaces around them, and cannot be only spaces
    model_config = ConfigDict(str_strip_whitespace=True)

    goal_name: Optional[str] = Field(
        None,
        description="New name; leave out to keep the current one",
        examples=["Gaming laptop"],
        min_length=1,
        max_length=LimitConstants.KEY_MAX_TEXT_LENGTH.value,
        pattern=NAME_PATTERN,
    )
    goal_description: Optional[str] = Field(
        None,
        description="New description; leave out to keep the current one",
        examples=["Save for a gaming laptop"],
        max_length=LimitConstants.KEY_MAX_TEXT_LENGTH.value,
    )
    goal_target_amount: Optional[int] = Field(
        None,
        description="New target amount; leave out to keep the current one",
        examples=[90000],
        gt=0,
        le=LimitConstants.KEY_MAX_AMOUNT.value,
    )
    goal_current_amount: Optional[int] = Field(
        None,
        description="New saved amount; leave out to keep the current one",
        examples=[25000],
        ge=0,
        le=LimitConstants.KEY_MAX_AMOUNT.value,
    )
    goal_target_date: Optional[str] = Field(
        None,
        description="New month to reach the goal by, in YYYY-MM format; leave out to keep the current one",
        examples=["2027-12"],
        pattern=MONTH_PATTERN,
    )

    @field_validator("goal_target_amount", "goal_current_amount", mode="before")
    @classmethod
    def amount_is_not_boolean(cls, value):
        return reject_boolean(value)


class GoalsOverviewResponse(BaseModel):
    total_goals_count: int = Field(0, description="Total number of goals")
    total_goals_completed: int = Field(0, description="Total number of completed goals")
    total_amount_saved: float = Field(0.0, description="Total amount saved towards goals")
    total_goal_amount: float = Field(0.0, description="Total amount towards all goals")


class GoalSummary(BaseModel):
    goal_id: str = Field(..., description="Unique identifier for the goal")
    goal_name: str = Field(..., description="Name of the goal")


class GetGoalsDBResponse(BaseModel):
    goals: List[GoalSummary] = Field(..., description="Goals of the user")


class GetGoalListResponse(BaseModel):
    goals: List[GoalSummary] = Field(..., description="Goals of the user")
    has_more: bool = Field(False, description="Indicates if there are more goals available")


class GetGoalPayload(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    goal_id: str = Field(..., description="Unique identifier for the goal")


class GetGoalDBRequest(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    goal_id: str = Field(..., description="Unique identifier for the goal")


class CreateGoalResponse(BaseModel):
    status: str = Field(..., description="Status of the creation operation")


class EditGoalResponse(BaseModel):
    status: str = Field(..., description="Status of the edit operation")


class DeleteGoalResponse(BaseModel):
    status: str = Field(..., description="Status of the delete operation")
    goal_id: str = Field(..., description="Unique identifier of the deleted goal")


class AddAmountToGoalResponse(BaseModel):
    status: str = Field(..., description="Status of the add amount operation")