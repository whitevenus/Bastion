# # models/entity/content_wecom_entity.py
# from sqlalchemy import (
#     Column, String, Text, BigInteger, Integer, DateTime,
#     PrimaryKeyConstraint, func
# )
# from sqlalchemy.ext.declarative import declarative_base

# Base = declarative_base()

# class ContentWecomEntity(Base):
#     """
#     ORM 映射：public."ContentWecom"
#     """
#     __tablename__ = 'ContentWecom'
#     __table_args__ = (
#         # 复合主键与原表保持一致
#         PrimaryKeyConstraint('TenantId', 'ContentId', name='ContentWecom_PK'),
#         {'schema': 'public'}
#     )

#     id = Column('Id', BigInteger, autoincrement=True, nullable=False)
#     tenant_id = Column('TenantId', String(100), nullable=False)
#     content_id = Column('ContentId', BigInteger, nullable=False)
#     content_name = Column('ContentName', String(100))
#     content = Column('Content', Text)
#     link = Column('Link', String(255))
#     image_url = Column('ImageUrl', String(255))
#     created_at = Column(
#         'CreatedAt', DateTime, server_default=func.now(), nullable=True
#     )
#     status = Column('Status', Integer)
#     created_user_id = Column('CreatedUserId', BigInteger)
#     updated_at = Column('UpdatedAt', DateTime)
#     updated_user_id = Column('UpdatedUserId', BigInteger)
#     is_delete = Column('IsDelete', String(100))

#     def __repr__(self) -> str:          # noqa: D401
#         return (
#             f"<ContentWecomEntity(tenant_id={self.tenant_id}, "
#             f"content_id={self.content_id}, content_name={self.content_name})>"
#         )
