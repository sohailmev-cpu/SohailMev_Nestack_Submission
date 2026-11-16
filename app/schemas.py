
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator
)


class RegisterRequest(BaseModel):

    model_config = ConfigDict(extra="ignore")

    username: str = Field(
        min_length=3,
        max_length=30,
        pattern=r"^[a-zA-Z0-9_.-]+$"
    )

    password: str = Field(min_length=8)

    @model_validator(mode="before")
    @classmethod
    def reject_role_assignment(cls, data):
        if isinstance(data, dict) and "role" in data:
            from fastapi import HTTPException
            raise HTTPException(
                status_code=403,
                detail="Users cannot assign their own role."
            )
        return data

    @field_validator("password")
    @classmethod
    def validate_password_bytes(cls, value: str) -> str:
        if len(value.encode("utf-8")) > 72:
            raise ValueError(
                "Password must not exceed 72 UTF-8 bytes."
            )
        return value


class LoginRequest(BaseModel):

    username: str = Field(
        min_length=3,
        max_length=30
    )

    password: str = Field(
        min_length=1,
        max_length=256
    )


class CreateRecordRequest(BaseModel):

    title: str = Field(
        min_length=1,
        max_length=100
    )

    body: str = Field(
        min_length=1,
        max_length=5000
    )
