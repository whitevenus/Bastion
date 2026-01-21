


from typing import Optional, Type, TypeVar
from uuid import uuid4

from pydantic import BaseModel, PrivateAttr

from app.service.domain.storage_record import RecordMetadata, StorageRecord

T = TypeVar('T')


class Creatable(BaseModel):

    @classmethod
    def create(cls: Type[T], record: Optional[StorageRecord]) -> Optional[T]:
        if not record:
            return None

        obj = cls(**dict(record))

        if hasattr(obj, 'set_meta_data'):
            obj.set_meta_data(record.get_meta_data())
        return obj
    
    

class Entity(Creatable):
    id: str
    _metadata: Optional[RecordMetadata] = PrivateAttr(None)

    def set_meta_data(self, metadata: RecordMetadata = None) -> 'Entity':
        self._metadata = metadata
        return self

    def get_meta_data(self) -> Optional[RecordMetadata]:
        return self._metadata if isinstance(self._metadata, RecordMetadata) else None

    def _fill_meta_data(self):
        if not self.has_meta_data():
            self.set_meta_data(RecordMetadata(id=self.id))

    def dump_meta_data(self) -> Optional[dict]:
        return self._metadata.model_dump(mode='json') if isinstance(self._metadata, RecordMetadata) else None

    def has_meta_data(self) -> bool:
        return self._metadata is not None

    @staticmethod
    def new() -> 'Entity':
        return Entity(id=str(uuid4()))

    def __hash__(self):
        return hash(self.id)

    def __eq__(self, other):
        return self.id == other.id if isinstance(other, Entity) else False