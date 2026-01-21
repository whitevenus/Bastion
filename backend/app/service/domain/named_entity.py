from typing import Any, Optional

from app.service.domain.entity import Entity


class NamedEntity(Entity):
    name: str

    def __init__(self, **data: Any):
        super().__init__(**data)
        self.id = self.id.lower()

    def is_empty(self):
        return self.id == '' or self.id is None or self.name is None or self.name == ''


class NamedEntityInContext(NamedEntity):
    running: Optional[bool] = False