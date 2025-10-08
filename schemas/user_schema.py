from pydantic import BaseModel

class UserSchema(BaseModel):
    login: str
    name: str
    password: str
    role: int

class UserCreateSchema(UserSchema):
    confirm_password: str

class UserResponseSchema(UserSchema):
    id: int
    class Config:
        from_attributes = True

class LoginSchema(BaseModel):
    login: str
    password: str
