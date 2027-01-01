from typing import Optional
from uuid import UUID

from constants import APIConstants, TransactionConstants
from models.transaction_models import (
    TransactionType,
    GetTransactionsResponse,
    CreateTransactionResponse,
    EditTransactionResponse,
    DeleteTransactionResponse,
    TransactionItem,
)
from utils.api_request import APIRequest
from utils.logger import Logger


logger = Logger(__name__)


class TransactionDomain:
    """
    Domain layer for transaction-related MCP tools.
    """

    def get_transactions(
        self,
        user_id: UUID,
        page_number: int = 1,
        page_size: int = 10,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        budget_id: Optional[UUID] = None,
        transaction_type: Optional[TransactionType] = None,
    ) -> GetTransactionsResponse:
        try:
            endpoint = "/transaction"

            params = {
                TransactionConstants.KEY_PAGE_NUMBER.value: page_number,
                TransactionConstants.KEY_PAGE_SIZE.value: page_size,
            }

            if from_date is not None:
                params[TransactionConstants.KEY_FROM_DATE.value] = from_date
            if to_date is not None:
                params[TransactionConstants.KEY_TO_DATE.value] = to_date
            if budget_id is not None:
                params[TransactionConstants.KEY_BUDGET_ID.value] = str(budget_id)
            if transaction_type is not None:
                params[TransactionConstants.KEY_TRANSACTION_TYPE.value] = transaction_type.value

            api_request = APIRequest(
                http_method=APIConstants.KEY_GET_METHOD.value,
                endpoint=endpoint,
                params=params,
                user_id=user_id,
            )

            response_data = api_request.send_request()

            transactions = [
                TransactionItem(
                    transaction_id=item.get(TransactionConstants.KEY_TRANSACTION_ID.value),
                    budget_id=item.get(TransactionConstants.KEY_BUDGET_ID.value),
                    budget_name=item.get(TransactionConstants.KEY_BUDGET_NAME.value),
                    transaction_type=item.get(TransactionConstants.KEY_TRANSACTION_TYPE.value),
                    transaction_info=item.get(TransactionConstants.KEY_TRANSACTION_INFO.value),
                    transaction_amount=item.get(TransactionConstants.KEY_TRANSACTION_AMOUNT.value),
                    transaction_date=item.get(TransactionConstants.KEY_TRANSACTION_DATE.value),
                )
                for item in response_data.get(TransactionConstants.KEY_TRANSACTIONS.value) or []
            ]

            return GetTransactionsResponse(
                transactions=transactions,
                has_more=response_data.get(TransactionConstants.KEY_HAS_MORE.value),
            )
        except Exception as e:
            logger.error(f"Error in TransactionDomain.get_transactions: {str(e)}")
            raise

    def create_transaction(
        self,
        user_id: UUID,
        budget_id: Optional[UUID],
        transaction_type: TransactionType,
        transaction_info: str,
        transaction_amount: int,
        transaction_date: str,
    ) -> CreateTransactionResponse:
        try:
            endpoint = "/transaction"

            payload = {
                TransactionConstants.KEY_TRANSACTION_TYPE.value: transaction_type.value,
                TransactionConstants.KEY_TRANSACTION_INFO.value: transaction_info,
                TransactionConstants.KEY_TRANSACTION_AMOUNT.value: transaction_amount,
                TransactionConstants.KEY_TRANSACTION_DATE.value: transaction_date,
            }
            if budget_id is not None:
                payload[TransactionConstants.KEY_BUDGET_ID.value] = str(budget_id)

            api_request = APIRequest(
                http_method=APIConstants.KEY_POST_METHOD.value,
                endpoint=endpoint,
                payload=payload,
                user_id=user_id,
            )

            response_data = api_request.send_request()

            return CreateTransactionResponse(
                transaction_id=response_data.get(TransactionConstants.KEY_TRANSACTION_ID.value),
                message=response_data.get(TransactionConstants.KEY_MESSAGE.value),
            )
        except Exception as e:
            logger.error(f"Error in TransactionDomain.create_transaction: {str(e)}")
            raise

    def edit_transaction(
        self,
        user_id: UUID,
        transaction_id: UUID,
        budget_id: Optional[UUID],
        transaction_type: Optional[TransactionType],
        transaction_info: Optional[str],
        transaction_amount: Optional[int],
        transaction_date: Optional[str],
    ) -> EditTransactionResponse:
        try:
            endpoint = f"/transaction/{transaction_id}"

            payload = {}

            if budget_id is not None:
                payload[TransactionConstants.KEY_BUDGET_ID.value] = str(budget_id)
            if transaction_type is not None:
                payload[TransactionConstants.KEY_TRANSACTION_TYPE.value] = transaction_type.value
            if transaction_info is not None:
                payload[TransactionConstants.KEY_TRANSACTION_INFO.value] = transaction_info
            if transaction_amount is not None:
                payload[TransactionConstants.KEY_TRANSACTION_AMOUNT.value] = transaction_amount
            if transaction_date is not None:
                payload[TransactionConstants.KEY_TRANSACTION_DATE.value] = transaction_date

            api_request = APIRequest(
                http_method=APIConstants.KEY_PUT_METHOD.value,
                endpoint=endpoint,
                payload=payload,
                user_id=user_id,
            )

            response_data = api_request.send_request()

            return EditTransactionResponse(
                transaction_id=response_data.get(TransactionConstants.KEY_TRANSACTION_ID.value),
                message=response_data.get(TransactionConstants.KEY_MESSAGE.value),
            )
        except Exception as e:
            logger.error(f"Error in TransactionDomain.edit_transaction: {str(e)}")
            raise

    def delete_transaction(
        self,
        user_id: UUID,
        transaction_id: UUID,
    ) -> DeleteTransactionResponse:
        try:
            endpoint = f"/transaction/{transaction_id}"

            api_request = APIRequest(
                http_method=APIConstants.KEY_DELETE_METHOD.value,
                endpoint=endpoint,
                user_id=user_id,
            )

            response_data = api_request.send_request()

            return DeleteTransactionResponse(
                transaction_id=response_data.get(TransactionConstants.KEY_TRANSACTION_ID.value),
                message=response_data.get(TransactionConstants.KEY_MESSAGE.value),
            )
        except Exception as e:
            logger.error(f"Error in TransactionDomain.delete_transaction: {str(e)}")
            raise
