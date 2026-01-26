# from sqlalchemy import select, JSON
# from sqlalchemy import Column, Integer, String, Date, DateTime, Time
# from sqlalchemy.orm import declarative_base
# from sqlalchemy import BigInteger

# Base = declarative_base()



# class ContentSMSEntity(Base):

#     __tablename__ = 'ContentSMS'
#     Id = Column(BigInteger, primary_key=True)
#     TenantId = Column(String)
#     ContentId = Column(BigInteger)
#     ContentName = Column(String)
#     Content = Column(String)
#     Link = Column(String)
#     ChannelId = Column(BigInteger)
#     Type = Column(String)
#     Status = Column(Integer)
#     CreatedAt = Column(DateTime)
#     CreatedUserId = Column(BigInteger)
#     UpdatedAt = Column(DateTime)
#     UpdatedUserId = Column(BigInteger)
#     IsDelete = Column(Integer)


# class ContentEmailEntity(Base):
#     __tablename__ = 'ContentEmail'
#     Id = Column(BigInteger, primary_key=True)
#     TenantId = Column(String)
#     ContentId = Column(BigInteger)
#     ContentName = Column(String)
#     Subject = Column(String)
#     Content = Column(String)
#     ChannelId = Column(BigInteger)
#     Type = Column(String)
#     Status = Column(Integer)
#     CreatedAt = Column(DateTime)
#     CreatedUserId = Column(BigInteger)
#     UpdatedAt = Column(DateTime)
#     UpdatedUserId = Column(BigInteger)
#     IsDelete = Column(String)
#     ContentValue = Column(String)
#     TemplateId = Column(BigInteger)


# class ContentTemplateEntity(Base):
#     __tablename__ = 'ContentTemplate'
#     Id = Column(BigInteger, primary_key=True)
#     TenantId = Column(String)
#     TemplateId = Column(BigInteger)
#     TemplateName = Column(String)
#     TemplateContent = Column(String)

