from typing import List, Dict, Any, Optional

from pydantic import BaseModel
class ContentDTO(BaseModel):
    content_id: int
    content_name: str
    created_at: str
    created_user_name: str

