from pydantic import BaseModel

class SettingSwitch(BaseModel):
    tenantId: str
    is_enabled: bool