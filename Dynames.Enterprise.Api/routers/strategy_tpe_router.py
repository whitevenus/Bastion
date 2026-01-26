from fastapi import APIRouter
import os
from typing import List, Dict, Any, Optional
BASE_DIR = "./"
router = APIRouter()

from services.strategy_type_service import StrategyTypeService
from models.input.strategy_input import StrategyTypeCreateDTO,StrategyTypeUpdateDTO

from loguru import logger  
from fastapi import Request


service = StrategyTypeService()
router = APIRouter(prefix="/strategy-types", tags=["StrategyType"])


@router.post("", response_model=dict)
def create_strategy_type(payload: StrategyTypeCreateDTO):
    return service.create(**payload.dict()).to_dict()


@router.put("/{id_}", response_model=dict)
def update_strategy_type(id_: int, payload: StrategyTypeUpdateDTO):
    return service.update(id_, **payload.dict(exclude_unset=True)).to_dict()


@router.delete("/{id_}")
def delete_strategy_type(id_: int):
    service.delete(id_)
    return {"detail": "deleted"}


@router.get("/{id_}", response_model=dict)
def get_strategy_type(id_: int):
    return service.get(id_).to_dict()


@router.get("", response_model=List[dict])
def list_strategy_types(tenant_id: Optional[str] = None):
    return [e.to_dict() for e in service.list(tenant_id=tenant_id)]


@router.get("/tree", response_model=List[dict])
def get_strategy_type_tree(tenant_id: Optional[str] = None):
    """Return the nested tree in the format the UI component expects."""
    return service.get_tree(tenant_id=tenant_id)

