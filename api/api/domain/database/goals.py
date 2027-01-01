from sqlalchemy import *
from shared.logger import Logger
from domain.models.tables.goal import Goal
from domain.models.tables.user import User
from shared.Utility.db_base import MySQLDatabase
from constants import LimitConstants
from domain.models.io_models.goals_io_models import (
    GetGoalsDBResponse,
    GoalSummary,
    GoalDetail,
    GetGoalDBRequest,
    EditGoalDetailDBRequest,
    AddGoalDetailDBRequest,
    DeleteGoalDetailDBRequest,
    DeleteGoalDetailDBRequest,
    AddAmountToGoalDetailDBRequest,
    GetGoalsDBRequest,
    CreateGoalResponse,
    EditGoalResponse,
    DeleteGoalResponse,
    AddAmountToGoalResponse
)
from domain.models.io_models.dashboard_io_models import (
    DashboardGoalSort,
    GetDashboardGoalsDBRequest,
    GetDashboardGoalsDBResponse
)
from domain.exceptions import (
    GoalNotFoundException,
    GoalAlreadyExistsException,
    UserNotFoundException,
    AmountLimitExceededException
)
from domain.interfaces.goals_interface import GoalsInterface
from typing import Optional

logger = Logger(__name__)

_mysql_db_session = MySQLDatabase()


class GoalsDatabase(GoalsInterface):
    def __init__(self):
        self.mysql_db = _mysql_db_session
        self.db_session = None
        self.user_id = None

    def get_total_goals_count(self, user_id:str) -> int:
        log_context = {
            "layer": "database",
            "function": "get_total_goals_count",
            "input": {"user_id": user_id},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = user_id

                filter_group = [
                    Goal.user_id == self.user_id
                ]

                total_goals_count = self.db_session.query(
                    func.count(Goal.goal_id)
                ).filter(
                    *filter_group
                ).scalar()

                if not total_goals_count:
                    total_goals_count = 0

                logger.debug("Response", {**log_context, "response": total_goals_count})
                return total_goals_count
        except Exception as e:
            logger.error(f"Error in get_goals_overview: {e}")
            raise e

    def get_total_goals_completed(self, user_id: str) -> int:
        log_context = {
            "layer": "database",
            "function": "get_total_goals_completed",
            "input": {"user_id": user_id},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = user_id

                filter_group = [
                    Goal.user_id == self.user_id,
                    Goal.goal_current_amount >= Goal.goal_target_amount
                ]

                total_goals_completed = self.db_session.query(
                    func.count(Goal.goal_id)
                ).filter(
                    *filter_group
                ).scalar()

                if not total_goals_completed:
                    total_goals_completed = 0

                logger.debug("Response", {**log_context, "response": total_goals_completed})
                return total_goals_completed
        except Exception as e:
            logger.error(f"Error in get_total_goals_completed: {e}")
            raise e

    def get_total_amount_saved(self, user_id: str) -> int:
        log_context = {
            "layer": "database",
            "function": "get_total_amount_saved",
            "input": {"user_id": user_id},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = user_id

                filter_group = [
                    Goal.user_id == self.user_id,
                ]

                total_amount_saved = self.db_session.query(
                    func.sum(Goal.goal_current_amount)
                ).filter(
                    *filter_group,
                ).scalar()

                if not total_amount_saved:
                    total_amount_saved = 0

                logger.debug("Response", {**log_context, "response": total_amount_saved})
                return total_amount_saved
        except Exception as e:
            logger.error(f"Error in get_total_amount_saved: {e}")
            raise e

    def get_total_goals_amount(self, user_id: str) -> int:
        log_context = {
            "layer": "database",
            "function": "get_total_goals_amount",
            "input": {"user_id": user_id},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = user_id

                filter_group = [
                    Goal.user_id == self.user_id,
                ]

                total_goal_amount = self.db_session.query(
                    func.sum(Goal.goal_target_amount)
                ).filter(
                    *filter_group,
                ).scalar()

                if not total_goal_amount:
                    total_goal_amount = 0

                logger.debug("Response", {**log_context, "response": total_goal_amount})
                return total_goal_amount
        except Exception as e:
            logger.error(f"Error in get_total_goals_amount: {e}")
            raise e

    def get_goals(self, db_request: GetGoalsDBRequest) -> GetGoalsDBResponse:
        log_context = {
            "layer": "database",
            "function": "get_goals",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = db_request.user_id

                filter_group = [
                    Goal.user_id == self.user_id
                ]

                query = self.db_session.query(
                    Goal.goal_id,
                    Goal.goal_name
                ).filter(
                    *filter_group
                ).order_by(
                    Goal.goal_name,
                    Goal.goal_id
                )

                if db_request.limit:
                    query = query.limit(db_request.limit)

                if db_request.offset:
                    query = query.offset(db_request.offset)

                db_response = query.all()

                response = GetGoalsDBResponse(
                    goals=[
                        GoalSummary(
                            goal_id=goal_id,
                            goal_name=goal_name
                        ) for (
                            goal_id,
                            goal_name
                        ) in db_response
                    ]
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except Exception as e:
            logger.error(f"Error in get_goals: {e}")
            raise e

    def get_goal_by_id(self, db_request: GetGoalDBRequest) -> GoalDetail:
        log_context = {
            "layer": "database",
            "function": "get_goal_by_id",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = db_request.user_id
                self.goal_id = db_request.goal_id

                filter_group = [
                    Goal.user_id == self.user_id,
                    Goal.goal_id == self.goal_id
                ]

                goal = self.db_session.query(
                    Goal
                ).filter(
                    *filter_group
                ).first()

                if not goal:
                    logger.error(f"Goal with goal_id {self.goal_id} does not exist.")
                    raise GoalNotFoundException(detail="Goal does not exist")

                response = GoalDetail(
                    goal_id=goal.goal_id,
                    goal_name=goal.goal_name,
                    goal_description=goal.goal_description,
                    goal_target_amount=goal.goal_target_amount,
                    goal_current_amount=goal.goal_current_amount,
                    is_goal_reached=goal.is_goal_reached,
                    goal_start_date=goal.goal_start_date,
                    goal_target_date=goal.goal_target_date
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except GoalNotFoundException as e:
            raise e
        except Exception as e:
            logger.error(f"Error in get_goal_by_id: {e}")
            raise e

    def create_goal(self, db_request: AddGoalDetailDBRequest) -> CreateGoalResponse:
        log_context = {
            "layer": "database",
            "function": "create_goal",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                # Locking the user row stops two requests from creating the same goal at once
                user = self.db_session.query(
                    User
                ).filter(
                    User.user_id == db_request.user_id
                ).with_for_update().first()

                if not user:
                    raise UserNotFoundException(detail="User not found.")

                existing_goal = self.db_session.query(
                    Goal
                ).filter(
                    Goal.goal_id == db_request.goal_id
                ).first()

                # A renamed goal's ID no longer matches its name, so the name is checked too
                name_filter_group = [
                    Goal.user_id == db_request.user_id,
                    Goal.goal_name == db_request.goal_name
                ]

                same_name_goal = self.db_session.query(
                    Goal.goal_id
                ).filter(
                    *name_filter_group
                ).first()

                if existing_goal or same_name_goal:
                    logger.warning(f"Goal named {db_request.goal_name} already exists. Goal not created.")
                    response = CreateGoalResponse(
                        status="Goal already exists",
                    )

                    logger.debug("Response", {**log_context, "response": response})
                    return response

                new_goal = Goal(
                    user_id=db_request.user_id,
                    goal_id=db_request.goal_id,
                    goal_name=db_request.goal_name,
                    goal_description=db_request.goal_description,
                    goal_target_amount=db_request.goal_target_amount,
                    goal_current_amount=db_request.goal_current_amount,
                    is_goal_reached=False,
                    goal_start_date=db_request.goal_start_date,
                    goal_target_date=db_request.goal_target_date
                )

                self.db_session.add(new_goal)
                self.db_session.commit()

                response = CreateGoalResponse(
                    status="success"
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except UserNotFoundException as e:
            raise e
        except Exception as e:
            logger.error(f"Error in create_goal: {e}")
            raise e

    def edit_goal(self, db_request: EditGoalDetailDBRequest) -> EditGoalResponse:
        log_context = {
            "layer": "database",
            "function": "edit_goal",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = db_request.user_id
                self.goal_id = db_request.goal_id
                self.goal_name = db_request.goal_name
                self.goal_description = db_request.goal_description
                self.goal_target_amount = db_request.goal_target_amount
                self.goal_current_amount = db_request.goal_current_amount

                filter_group = [
                    Goal.user_id == self.user_id,
                    Goal.goal_id == self.goal_id
                ]

                # Same user lock as create_goal, so a rename cannot race with a new goal
                self.db_session.query(
                    User
                ).filter(
                    User.user_id == self.user_id
                ).with_for_update().first()

                existing_goal = self.db_session.query(
                        Goal
                    ).filter(
                        *filter_group
                    ).with_for_update().first()

                if not existing_goal:
                    logger.error(
                        f"Goal with goal_id {self.goal_id} does not exist. Goal not updated."
                    )
                    raise GoalNotFoundException(detail="Goal does not exist")

                if self.goal_name is not None:
                    name_filter_group = [
                        Goal.user_id == self.user_id,
                        Goal.goal_id != self.goal_id,
                        Goal.goal_name == self.goal_name
                    ]

                    same_name_goal = self.db_session.query(
                        Goal.goal_id
                    ).filter(
                        *name_filter_group
                    ).first()

                    if same_name_goal:
                        raise GoalAlreadyExistsException(detail="Another goal already has this name.")

                    existing_goal.goal_name = self.goal_name

                if self.goal_description is not None:
                    existing_goal.goal_description = self.goal_description

                if self.goal_target_amount is not None:
                    existing_goal.goal_target_amount = self.goal_target_amount

                if self.goal_current_amount is not None:
                    existing_goal.goal_current_amount = self.goal_current_amount

                if db_request.goal_target_date is not None:
                    existing_goal.goal_target_date = db_request.goal_target_date

                if existing_goal.goal_current_amount >= existing_goal.goal_target_amount:
                    existing_goal.is_goal_reached = True
                else:
                    existing_goal.is_goal_reached = False

                self.db_session.commit()

                response = EditGoalResponse(
                    status="success",
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except (GoalNotFoundException, GoalAlreadyExistsException) as e:
            raise e
        except Exception as e:
            logger.error(f"Error in update_goal: {e}")
            raise e

    def delete_goal(self, db_request: DeleteGoalDetailDBRequest) -> DeleteGoalResponse:
        log_context = {
            "layer": "database",
            "function": "delete_goal",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                goal_id = db_request.goal_id
                user_id = db_request.user_id

                filter_group = [
                    Goal.user_id == user_id,
                    Goal.goal_id == goal_id
                ]

                goal = self.db_session.query(
                    Goal
                    ).filter(
                        *filter_group
                    ).first()

                if not goal:
                    logger.error(f"Goal with goal_id {goal_id} does not exist. Goal not deleted.")
                    raise GoalNotFoundException(detail="Goal does not exist")

                self.db_session.delete(goal)
                self.db_session.commit()
                response = DeleteGoalResponse(
                    status="success",
                    goal_id=goal_id
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except GoalNotFoundException as e:
            raise e
        except Exception as e:
            logger.error(f"Error in delete_goal: {e}")
            raise e

    def add_amount_to_goal(self, db_request: AddAmountToGoalDetailDBRequest) -> AddAmountToGoalResponse:
        log_context = {
            "layer": "database",
            "function": "add_amount_to_goal",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                user_id = db_request.user_id
                goal_id = db_request.goal_id
                amount_to_add = db_request.amount_to_add

                filter_group = [
                    Goal.user_id == user_id,
                    Goal.goal_id == goal_id
                ]

                goal = self.db_session.query(
                        Goal
                    ).filter(
                        *filter_group
                    ).with_for_update().first()

                if not goal:
                    logger.error(f"Goal with goal_id {goal_id} does not exist. Amount not added.")
                    raise GoalNotFoundException(detail="Goal does not exist")

                if goal.goal_current_amount + amount_to_add > LimitConstants.KEY_MAX_AMOUNT.value:
                    raise AmountLimitExceededException(detail="Saved total would exceed the largest supported amount.")

                goal.goal_current_amount += amount_to_add

                if goal.goal_current_amount >= goal.goal_target_amount:
                    goal.is_goal_reached = True
                else:
                    goal.is_goal_reached = False

                self.db_session.commit()

                response = AddAmountToGoalResponse(status="success")

                logger.debug("Response", {**log_context, "response": response})
                return response
        except (GoalNotFoundException, AmountLimitExceededException) as e:
            raise e
        except Exception as e:
            logger.error(f"Error in add_amount_to_goal: {e}")
            raise e

    def get_dashboard_goals(self, db_request: GetDashboardGoalsDBRequest) -> GetDashboardGoalsDBResponse:
        log_context = {
            "layer": "database",
            "function": "get_dashboard_goals",
            "input": {"db_request": db_request},
        }
        logger.debug("Input received", log_context)

        try:
            with self.mysql_db.get_session() as self.db_session:

                self.user_id = db_request.user_id

                filter_group = [
                    Goal.user_id == self.user_id,
                    Goal.is_goal_reached == False
                ]

                order_group = [
                    Goal.goal_name,
                    Goal.goal_id
                ]

                if db_request.sort == DashboardGoalSort.SOONEST.value:
                    # Goals without a target month go last
                    order_group = [
                        Goal.goal_target_date.is_(None),
                        Goal.goal_target_date
                    ] + order_group
                else:
                    order_group.insert(0, (Goal.goal_current_amount / Goal.goal_target_amount).desc())

                goals = self.db_session.query(
                    Goal
                ).filter(
                    *filter_group
                ).order_by(
                    *order_group
                ).limit(
                    db_request.limit
                ).all()

                response = GetDashboardGoalsDBResponse(
                    goals=[
                        GoalDetail(
                            goal_id=goal.goal_id,
                            goal_name=goal.goal_name,
                            goal_description=goal.goal_description,
                            goal_target_amount=goal.goal_target_amount,
                            goal_current_amount=goal.goal_current_amount,
                            is_goal_reached=goal.is_goal_reached,
                            goal_start_date=goal.goal_start_date,
                            goal_target_date=goal.goal_target_date
                        ) for goal in goals
                    ]
                )

                logger.debug("Response", {**log_context, "response": response})
                return response
        except Exception as e:
            logger.error(f"Error in get_dashboard_goals: {e}")
            raise e
