from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional, List, Union, Any

class GoalDetail(BaseModel):
    goal_id: Optional[str] = Field(None, description="Unique identifier for the goal")
    goal_name: Optional[str] = Field(None, description="Name of the goal")
    goal_description: Optional[str] = Field(None, description="Description of the goal")
    goal_target_amount: Optional[float] = Field(None, description="Target amount for the goal")
    goal_current_amount: Optional[float] = Field(None, description="Current amount towards the goal")
    goal_remaining_amount: Optional[float] = Field(None, description="Remaining amount to reach the goal")
    goal_percentage: Optional[float] = Field(None, description="Percentage of the goal achieved")
    is_goal_reached: Optional[bool] = Field(None, description="Indicates if the goal has been reached")

class AddGoalDetailDBRequest(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    goal_id: str = Field(..., description="Unique identifier for the goal")
    goal_name: str = Field(..., description="Name of the goal")
    goal_description: str = Field(..., description="Description of the goal")
    goal_target_amount: float = Field(..., description="Target amount for the goal")
    goal_current_amount: float = Field(..., description="Current amount towards the goal", ge=0.0)


class EditGoalDetailDBRequest(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    goal_id: str = Field(..., description="Unique identifier for the goal")
    goal_name: Optional[str] = Field(None, description="Name of the goal")
    goal_description: Optional[str] = Field(None, description="Description of the goal")
    goal_target_amount: Optional[float] = Field(None, description="Target amount for the goal")
    goal_current_amount: Optional[float] = Field(None, description="Current amount towards the goal", ge=0.0)


class UpdateGoalDetail(BaseModel):
    goal_id: str = Field(..., description="Unique identifier for the goal")
    goal_name: Optional[str] = Field(None, description="Name of the goal")
    goal_description: Optional[str] = Field(None, description="Description of the goal")
    goal_target_amount: Optional[float] = Field(None, description="Target amount for the goal")
    goal_current_amount: Optional[float] = Field(None, description="Current amount towards the goal", ge=0.0)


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


class DeleteGoalDetailRequest(BaseModel):
    goal_id: str = Field(
        ...,
        description="ID of the goal to delete",
        examples=["7c1f4a90-3b2e-5d18-9f6a-2e8b4c0d1a35"],
    )

class AddAmountToGoalDetailPayload(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    goal_id: str = Field(..., description="Unique identifier for the goal")
    amount_to_add: int = Field(
        ..., description="Amount to be added to the goal", ge=0.0
    )


class AddAmountToGoalDetailRequest(BaseModel):
    goal_id: str = Field(
        ...,
        description="ID of the goal to add money to",
        examples=["7c1f4a90-3b2e-5d18-9f6a-2e8b4c0d1a35"],
    )
    amount_to_add: int = Field(
        ...,
        description="Whole amount to add to what is already saved",
        examples=[5000],
        ge=0.0,
    )


class AddAmountToGoalDetailDBRequest(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    goal_id: str = Field(..., description="Unique identifier for the goal")
    amount_to_add: float = Field(
        ..., description="Amount to be added to the goal", ge=0.0
    )


class GetGoalsDashboardRequest(BaseModel):
    limit: Optional[int] = Field(
        5,
        description="Maximum number of goals to return",
        examples=[5],
    )
    offset: Optional[int] = Field(
        0,
        description="Number of goals to skip, for pagination",
        examples=[0],
    )


class GetGoalsDashboardPayload(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    limit: Optional[int] = Field(5, description="Number of goals to return")
    offset: Optional[int] = Field(0, description="Offset for pagination")


class GetGoalsDashboardDBRequest(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    limit: Optional[int] = Field(5, description="Number of goals to return")
    offset: Optional[int] = Field(0, description="Offset for pagination")


class GetGoalsDBRequest(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    limit: Optional[int] = Field(None, description="Number of goals to return")
    offset: Optional[int] = Field(None, description="Offset for pagination")


class GetGoalDetailsPayload(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    limit: Optional[int] = Field(None, ge=1, description="Number of goals to return")
    offset: Optional[int] = Field(None, ge=0, description="Offset for pagination")


class CreateGoalDetailRequest(BaseModel):
    goal_name: str = Field(
        ...,
        description="Name of the savings goal",
        examples=["New laptop"],
    )
    goal_description: Optional[str] = Field(
        None,
        description="Optional note about the goal",
        examples=["Save for a work laptop"],
    )
    goal_target_amount: float = Field(
        ...,
        description="Amount to be saved, as a whole amount",
        examples=[80000],
    )

class CreateGoalDetailPayload(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    goal_name: str = Field(..., description="Name of the goal")
    goal_description: Optional[str] = Field(None, description="Description of the goal")
    goal_target_amount: float = Field(..., description="Target amount for the goal")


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


class UpdateGoalDetailRequest(BaseModel):
    goal_id: str = Field(
        ...,
        description="ID of the goal to update",
        examples=["7c1f4a90-3b2e-5d18-9f6a-2e8b4c0d1a35"],
    )
    goal_name: Optional[str] = Field(
        None,
        description="New name; leave out to keep the current one",
        examples=["Gaming laptop"],
    )
    goal_description: Optional[str] = Field(
        None,
        description="New description; leave out to keep the current one",
        examples=["Save for a gaming laptop"],
    )
    goal_target_amount: Optional[float] = Field(
        None,
        description="New target amount; leave out to keep the current one",
        examples=[90000],
    )
    goal_current_amount: Optional[float] = Field(
        None,
        description="New saved amount; leave out to keep the current one",
        examples=[25000],
        ge=0.0,
    )


class GoalDetailsDBResponse(BaseModel):
    goal_details: Optional[List[GoalDetail]] = None


class GoalsOverviewResponse(BaseModel):
    total_goals_count: int = Field(0, description="Total number of goals")
    total_goals_completed: int = Field(0, description="Total number of completed goals")
    total_amount_saved: float = Field(0.0, description="Total amount saved towards goals")
    total_goal_amount: float = Field(0.0, description="Total amount towards all goals")


class GoalsDetailsResponse(BaseModel):
    goal_details: Optional[List[GoalDetail]] = None
    has_more: bool = Field(False, description="Indicates if there are more goals available")


class CreateGoalResponse(BaseModel):
    status: str = Field(..., description="Status of the creation operation")


class EditGoalResponse(BaseModel):
    status: str = Field(..., description="Status of the edit operation")


class DeleteGoalResponse(BaseModel):
    status: str = Field(..., description="Status of the delete operation")
    goal_id: str = Field(..., description="Unique identifier of the deleted goal")


class AddAmountToGoalResponse(BaseModel):
    status: str = Field(..., description="Status of the add amount operation")