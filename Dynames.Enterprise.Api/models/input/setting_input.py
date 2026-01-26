from pydantic import BaseModel


class userInput(BaseModel):
    userId: str = None
    tenantId: str = None
    userName: str = None
    email: str = None
    password: str = None
    roleId: str = None
    loginId: str = None
    status: str = None


class roleInput(BaseModel):
    roleId: str = None
    tenantId: str
    roleName: str = None
    roleDescp: str = None
    loginId: str = None
    resourceList: list = None
    buttonList: list = None


class passwordInput(BaseModel):
    oldPassword: str
    newPassword: str
    email: str = None  # 可选，用于未登录时通过邮箱修改密码
