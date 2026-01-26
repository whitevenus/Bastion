
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base
from sqlalchemy import BigInteger,SmallInteger,TIMESTAMP

Base = declarative_base()
class MemberMessageTemplateEntity(Base):
    __tablename__ = "member_message_template"
   
    id            = Column(BigInteger, primary_key=True)
    member_id     = Column(String(60),    primary_key=True)
    channel       = Column(SmallInteger,  primary_key=True)
    template_id   = Column(String(600),   primary_key=True)
    open_id       = Column(String(150),   nullable=False)
    app_id        = Column(String(150))
    partner_id    = Column(String(60))
    mobile        = Column(String(60),    nullable=False)
    template_type = Column(String(192))
    count         = Column(Integer)
    ext           = Column(String(300))
    create_time   = Column(TIMESTAMP)
    update_time   = Column(TIMESTAMP)