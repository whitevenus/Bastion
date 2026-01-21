from datetime import datetime
from typing import Optional
from sqlalchemy import String, DateTime, Boolean, JSON, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Mapped, mapped_column

Base = declarative_base()


class WorkflowTable(Base):
    """营销流程表"""
    __tablename__ = 'workflow'

    # 主键列
    id: Mapped[str] = mapped_column(String(40), primary_key=True, comment='流程ID')
    
    # 基本信息列
    name: Mapped[Optional[str]] = mapped_column(String(64), index=True, nullable=True, comment='流程名称')
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment='流程描述')
    type: Mapped[str] = mapped_column(String(64), default="schedule_once", index=True, comment='流程类型')
    tags: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment='标签')
    
    # JSON 数据列（画布数据）
    draft: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True, comment='画布数据JSON')
    
    # 状态标志列
    status: Mapped[str] = mapped_column(String(20), default='draft', index=True, comment='状态: draft/published/archived')
    lock: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True, comment='是否锁定')
    
    # 审计字段
    created_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True, server_default=func.now(), comment='创建时间'
    )
    created_by: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, comment='创建人')
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True, onupdate=func.now(), comment='更新时间'
    )
    updated_by: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, comment='更新人')
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment='发布时间')
    
    # 运行时属性（不是数据库列）
    running: bool = False