from pydantic import BaseModel


class UserCreate(BaseModel):
    name: str
    age: int
    password: str

# Response Schemas

class UserResponse(BaseModel):
    id: int
    name: str
    age: int

class UserResponsePs(UserResponse):
    password: str