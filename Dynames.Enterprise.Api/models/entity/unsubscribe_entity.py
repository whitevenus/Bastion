from sqlalchemy import Column, Integer, String, Date, DateTime,Time,Enum as SqlEnum,BigInteger
from sqlalchemy.orm import declarative_base
from sqlalchemy.dialects.postgresql import ARRAY


Base = declarative_base()

class UnSubscribeEntity(Base):
    __tablename__ = 'UnSubscribe'
    
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    UnSubscribeStartTime = Column(DateTime)
    UnSubscribeEndTime = Column(DateTime)
    SubscribeValue = Column(String)
    IsDelete = Column(Integer)
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)
    CreatedUserId = Column(BigInteger)
    UpdatedUserId = Column(BigInteger)
    ValueType = Column(String)
    BlockType = Column(String)

    def as_dict(self):
        result = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        
        # 特殊处理 BlockType 字段
        if 'BlockType' in result and result['BlockType']:
            block_type_value = result['BlockType']
            # 如果是字符串且是 { } 格式，转换为列表
            if isinstance(block_type_value, str):
                if block_type_value.startswith('{') and block_type_value.endswith('}'):
                    block_type_str = block_type_value.strip('{}')
                    result['BlockType'] = block_type_str.split(',') if block_type_str else []
        
        return result
