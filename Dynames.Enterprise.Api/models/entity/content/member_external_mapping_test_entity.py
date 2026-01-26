
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base
from sqlalchemy import BigInteger

Base = declarative_base()


class MemberExternalMappingManually(Base):
    __tablename__ = 'MemberExternalMappingManually'
    Id = Column(BigInteger, primary_key=True)
    MemberId = Column(String)
    UnionId = Column(String)
    ExternalUserId = Column(String)
    Name = Column(String)
    Sender = Column(String)
    Status = Column(Integer)
