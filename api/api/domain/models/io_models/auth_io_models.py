from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional, List, Union, Any

class LoginRequest(BaseModel):
    user_email: str = Field(
        ...,
        description="Email address the user signed up with",
        examples=["jane@example.com"],
    )
    password: str = Field(
        ...,
        description="Password of the account, in plain text",
        examples=["MyPassw0rd!"],
    )


class LoginPayload(BaseModel):
    user_email: str = Field(..., description="Email of the user")
    password: str = Field(..., description="Password of the user")


class LoginDBRequest(BaseModel):
    user_email: str = Field(..., description="Email of the user")


class LoginDBResponse(BaseModel):
    user_id: Optional[str] = Field(None, description="Unique identifier for the user")
    user_password: Optional[str] = Field(None, description="Encrypted password of the user")


class LoginResponse(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")


class SignupRequest(BaseModel):
    user_email: str = Field(
        ...,
        description="Email address for the new account; must not be in use",
        examples=["jane@example.com"],
    )
    password: str = Field(
        ...,
        description="Password for the new account, in plain text",
        examples=["MyPassw0rd!"],
    )
    user_name: str = Field(
        ...,
        description="Display name for the new account; must be unique",
        examples=["Jane Doe"],
    )


class SignupPayload(BaseModel):
    user_email: str = Field(..., description="Email of the user")
    password: str = Field(..., description="Password of the user")
    user_name: str = Field(..., description="Username of the user")


class SignupDBRequest(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user")
    user_email: str = Field(..., description="Email of the user")
    user_name: str = Field(..., description="Username of the user")
    password: str = Field(..., description="Password of the user")

class SignupResponse(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the newly created user")


class ForgotPasswordRequest(BaseModel):
    user_email: str = Field(
        ...,
        description="Email of the account whose password is being reset",
        examples=["jane@example.com"],
    )
    password: str = Field(
        ...,
        description="New password for the account, in plain text",
        examples=["MyNewPassw0rd!"],
    )


class ForgotPasswordPayload(BaseModel):
    user_email: str = Field(..., description="Email of the user")
    password: str = Field(..., description="New plain-text password")


class ForgotPasswordDBRequest(BaseModel):
    user_email: str = Field(..., description="Email of the user")
    password: str = Field(..., description="Encrypted password to store")


class ForgotPasswordResponse(BaseModel):
    user_id: str = Field(..., description="Id of the user whose password was reset")
