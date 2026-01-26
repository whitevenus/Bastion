# models/entity/content_all_entity.py
from datetime import datetime
from typing import Optional

from sqlalchemy import String, Text, BigInteger, Integer, UniqueConstraint, func,Column
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """项目里已有 Base 就直接用现成的。"""


class ContentAllEntity(Base):
    """
    对应表：public."ContentAll"
    """
    __tablename__ = "ContentAll"
    __table_args__ = (
        UniqueConstraint("TenantId", "ContentId", name="contentall_unique"),
        {"schema": "public"},
    )

    # ─────────────────── 字段定义 ────────────────────
    Id            = Column(BigInteger, primary_key=True, autoincrement=True)
    TenantId      = Column(String(100), nullable=False)
    ContentId     = Column(String(100), nullable=False)
    ContentName  = Column(String(100))
    Content       = Column(Text)
    Type          = Column(String(100))
    Link          = Column(String(100))
    ChannelId     = Column(BigInteger)
    StartDate    = Column(String(100))
    EndDate      = Column(String(100))
    Status       = Column(Integer)
    CreatedUserId = Column(BigInteger)
    CreatedAt    = Column(default=func.now())          # server_default 也可
    UpdatedAt    = Column()
    UpdatedUserId = Column(BigInteger)
    IsDelete     = Column(Integer, default=0)
    ImageUrl      = Column(String(200))
    MediaId     = Column(String(255))  # 用于存储 WeCom 的 media_id
    ContentType     = Column(String(100))  # 文案类型
    ContentValue    = Column(String(255))  # 文案类型
    TemplateCode = Column(String(100))  # 文案审核编码
    TemplateStatus = Column(Integer, default=0) # 文案审核状态
    LinkImgUrl   = Column(String(255))  # 链接图片
    MsgType = Column(String(100))  # 消息类型
    MinHeadImg = Column(String(255))  # 小程序头图
    LinkImgUrlId = Column(String(255))  # 链接图片ID
    MinHeadImgId = Column(String(255))  # 小程序头图ID
    

    # ─────────────────── 实用方法(可选) ────────────────
    def __repr__(self) -> str:
        return (
            f"<ContentAllEntity(Id={self.Id!r}, TenantId={self.TenantId!r}, "
            f"ContentId={self.ContentId!r}, ContentName={self.ContentName!r})>"
        )
    
class ContentTemplateEntity(Base):
    __tablename__ = 'ContentTemplate'
    Id = Column(BigInteger, primary_key=True)
    TenantId = Column(String)
    TemplateId = Column(BigInteger)
    TemplateName = Column(String)
    TemplateContent = Column(String)
