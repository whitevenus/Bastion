# models/wecom_media.py
from sqlalchemy import Column, String, BigInteger,func
from sqlalchemy.orm import declarative_base

# from models.entity.content import Base
Base = declarative_base()
class WeComMediaEntity(Base):
    #  前端需要 media_id, path
    __tablename__ = "WecomMedia"
    id = Column(BigInteger, primary_key=True)
    file_id   = Column(String, nullable=False)
    created_at    = Column(default=func.now())
    title   = Column(String, nullable=False)
    oss_url   = Column(String, nullable=False)
    type  = Column(String, nullable=False)
    def __repr__(self):
        return f"<WeComMedia(path={self.file_path}, mid={self.file_id})>"
