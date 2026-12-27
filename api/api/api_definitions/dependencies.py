from uuid import UUID
from fastapi import Header
from constants import APIConstants


def get_user_id(
    x_user_id: UUID = Header(
        ...,
        alias=APIConstants.KEY_USER_ID_HEADER.value,
        description="ID of the user, as returned by signup or login",
        examples=["ae27e3c0-452c-5b5f-85b8-5fccb0272813"],
    )
) -> str:
    """ID of the calling user. A missing or malformed header is rejected with 422."""
    return str(x_user_id)
