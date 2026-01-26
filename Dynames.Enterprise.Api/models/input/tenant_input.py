from pydantic import BaseModel


class tenantInput(BaseModel):
    time_zone: str
