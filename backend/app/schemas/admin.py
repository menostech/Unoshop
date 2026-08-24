from pydantic import BaseModel


class TransitionIn(BaseModel):
    status: str


class RoleIn(BaseModel):
    role: str


class PublishIn(BaseModel):
    published: bool
