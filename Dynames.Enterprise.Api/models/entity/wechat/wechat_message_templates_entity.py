from sqlalchemy import Column, String, Integer, Text, Boolean, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class WechatMessageTemplatesEntity(Base):
    """
    微信消息模板实体类
    对应数据库表: wechat_message_templates
    """

    __tablename__ = 'wechat_message_templates'

    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True, comment='主键ID')

    # 企微API原始字段
    pri_tmpl_id = Column(String(128), nullable=False, comment='模板ID（企微字段：priTmplId）')
    temp_id = Column(String(128), nullable=False, comment='模板ID')
    title = Column(String(100), nullable=False, comment='模板标题')
    content = Column(Text, comment='模板内容，包含变量占位符')
    example = Column(Text, comment='示例内容')
    type = Column(Integer, default=2, comment='模板类型（2：小程序模板消息）')

    # 解析后的字段
    kv_list = Column(JSON, comment='解析后的键值对列表，格式：[{"label":"字段名","key":"变量名"}]')

    # 租户信息
    tenant_id = Column(String(50), nullable=False, comment='租户ID')

    # 系统字段
    is_deleted = Column(Boolean, default=False, comment='删除标记（false：未删除，true：已删除）')
    created_time = Column(DateTime, default=datetime.now, comment='创建时间')
    updated_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    def __repr__(self):
        return f"<WechatMessageTemplatesEntity(id={self.id}, title='{self.title}', tenant_id='{self.tenant_id}')>"

    def to_dict(self):
        """
        将实体转换为字典
        """
        return {
            "id": self.id,
            "pri_tmpl_id": self.pri_tmpl_id,
            "temp_id": self.temp_id,
            "title": self.title,
            "content": self.content,
            "example": self.example,
            "type": self.type,
            "kv_list": self.kv_list,
            "tenant_id": self.tenant_id,
            "is_deleted": self.is_deleted,
            "created_time": self.created_time.isoformat() if self.created_time else None,
            "updated_time": self.updated_time.isoformat() if self.updated_time else None
        }