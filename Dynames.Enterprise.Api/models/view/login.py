
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class loginView(BaseModel):
    tenant_id: str
    user_id: str
    role_id: str|None = None
    user_name: str
    email: str|None = None
    type: str|None = None
    time_zone: str|None = None
    exp: str|None = None
    iat: str|None = None
    token: str | None = None

    class Config:
        from_attributes = True  # Allow Pydant models to load data from instances of ORM models 
    @classmethod
    def from_entity(cls, token_payload,timezone):
        token_payload = {k:str(v) for k,v in token_payload.items()}
        return cls(
            tenant_id=token_payload['TenantId'],
            user_id=token_payload['UserId'],
            user_name=token_payload['UserName'],
            role_id=token_payload['RoleId'],
            email=token_payload['Email'],
            type=token_payload['Type'],
            time_zone=timezone,
            exp=token_payload['exp'],
            iat=token_payload['iat'],
            token=token_payload['token'],
        )
