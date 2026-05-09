from pydantic import BaseModel, EmailStr, Field, field_validator


class LoginRequest(BaseModel):
    user_name: str = Field(alias="userName", min_length=3, max_length=64)
    password: str = Field(min_length=6, max_length=64)


class RegisterRequest(BaseModel):
    user_name: str = Field(alias="userName", min_length=3, max_length=64)
    display_name: str = Field(alias="displayName", min_length=2, max_length=64)
    password: str = Field(min_length=6, max_length=64)
    phone: str | None = None
    email: EmailStr | None = None

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str | None):
        if value is None or value == "":
            return None
        if len(value) < 6 or len(value) > 20:
            raise ValueError("手机号格式不正确")
        return value


class UpdateProfileRequest(BaseModel):
    display_name: str = Field(alias="displayName", min_length=2, max_length=64)
    phone: str | None = None
    email: EmailStr | None = None

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str | None):
        if value is None or value == "":
            return None
        if len(value) < 6 or len(value) > 20:
            raise ValueError("手机号格式不正确")
        return value


class ChangePasswordRequest(BaseModel):
    old_password: str = Field(alias="oldPassword", min_length=6, max_length=64)
    new_password: str = Field(alias="newPassword", min_length=6, max_length=64)


class TokenResponse(BaseModel):
    access_token: str = Field(alias="accessToken")

