
from pydantic import BaseModel, Field, ConfigDict, EmailStr


# User creation schema
class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr


# User response schema
class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


# Note creation schema
class NoteCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    content: str = Field(min_length=1)


# Note update schema
class NoteUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=150)
    content: str | None = None


# Note response schema
class NoteResponse(BaseModel):
    id: int
    title: str
    content: str
    user_id: int

    model_config = ConfigDict(from_attributes=True)
