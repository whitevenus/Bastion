from sqlalchemy import Column, BigInteger, String, DateTime, func
from lib.db.pg_orm import Base

class WeComAccessTokenEntity(Base):
    __tablename__ = "WecomAccessToken"

    id         = Column(BigInteger, primary_key=True, autoincrement=True)
    corp_id    = Column(String(64), unique=True, nullable=False)
    token      = Column(String(512), nullable=False)
    expires_at = Column(BigInteger, nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
