

from typing import Optional, Type, TypeVar
from pydantic import BaseModel

T = TypeVar('T')


class RecordMetadata(BaseModel):
    id: str
    # index: str

class StorageRecord(dict):

    @staticmethod
    def build_from_base_model(model: BaseModel, exclude=None) -> 'StorageRecord':
        return StorageRecord(**model.model_dump(exclude=exclude))

    @staticmethod
    def build_from_dict(data: dict) -> 'StorageRecord':
        return StorageRecord(**data)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._meta = None

    def set_meta_data(self, meta: RecordMetadata) -> 'StorageRecord':
        self._meta = meta
        return self

    def get_meta_data(self) -> Optional[RecordMetadata]:
        return self._meta

    def has_meta_data(self) -> bool:
        return self._meta is not None

    def to_entity(self, model: Type[T]) -> T:
        _object = model(**self)
        return _object.set_meta_data(self.get_meta_data())

    def serialize(self):
        return {
            "profile": self,
            "storage": self.get_meta_data().model_dump()
        }