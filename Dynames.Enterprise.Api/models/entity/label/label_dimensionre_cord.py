from sqlalchemy import Column, Integer, String, DateTime, CheckConstraint,Text
from sqlalchemy.orm import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class LabelDimensionRecord(Base):
    __tablename__ = "LabelDimensionRecord"
    
    ID = Column(Integer, primary_key=True, autoincrement=True)
    LabelID = Column(Integer, nullable=False)
    SubmittedUser = Column(String(50), nullable=False)
    SubmissionTime = Column(DateTime, nullable=False, server_default=func.now())
    OperationDetails = Column(Text, nullable=False)
    
    def __repr__(self):
        return f"<LabelDimensionRecord(ID={self.ID}, LabelID={self.LabelID}, SubmittedUser='{self.SubmittedUser}', OperationDetails='{self.OperationDetails}')>"