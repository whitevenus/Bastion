from sqlalchemy import Column, String
from sqlalchemy.orm import declarative_base
from sqlalchemy import BigInteger
Base = declarative_base()


class PlatformSMSEntity(Base):
    __tablename__ = 'PlatformSMS'
    Id = Column(BigInteger, primary_key=True)
    APIHost = Column(String)
    APIKey = Column(String)

    def toServiceParam(self):
        return {
            "auth_token": self.APIKey,
            "url": self.APIHost
        }
