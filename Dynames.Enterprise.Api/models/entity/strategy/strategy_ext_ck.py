# models/ck/strategy_ext_ck.py
from dataclasses import dataclass, asdict
from datetime import datetime

@dataclass
class StrategyExtCKRow:
    StrategyId: int
    Condition: str = ""

    CouponId: int = 0

    InsertIntoAvoidTable: int = 0
    ExcludeFromAvoidTable: int = 0
    PriorityAdjustment: str = ""
    PriorityRank: int = 0
    StrategyTrackingPeriod: int = 0
    ControlRate: float = 0.0

    IfApp: int = 0
    IfSms: int = 0
    IfRgm: int = 0
    IfWx: int = 0
    IfEmail: int = 0
    if_miniprogram: int = 0
    IfQw: int = 0

    OnlyPushGroup: int = 0
    DeduplicateWithOtherStrategy: int = 0
    DailySmsLimit: int = 0
    ItemRecall: int = 0

    CreatedAt: datetime = datetime.utcnow()
    UpdatedAt: datetime = datetime.utcnow()

    

    def to_ck_dict(self):
        """转成 driver 可直接用的字典 / OrderedDict（按列顺序）"""
        return asdict(self)
