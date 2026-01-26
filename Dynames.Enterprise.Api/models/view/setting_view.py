from pydantic import BaseModel

from lib.utils.utils import camel_to_snake


class SettingViewBaseModel(BaseModel):
    @classmethod
    def from_entity(cls, entity_model):
        model_dict = entity_model.__dict__
        model_dict = {camel_to_snake(k): str(v) for k, v in model_dict.items()}
        return cls(**model_dict)

    class Config:
        from_attributes = True


class UserView(SettingViewBaseModel):
    id: str
    user_id: str | None = None
    tenant_id: str | None = None
    user_name: str | None = None
    type: str | None = None
    email: str | None = None
    role_id: str | None = None
    role_name: str | None = None
    created_user_id: str | None = None
    created_user_name: str | None = None
    updated_user_id: str | None = None
    updated_user_name: str | None = None
    created_at: str | None = None
    updated_at: str | None = None
    try_count: str | None = None
    last_login_at: str | None = None
    avatar: str | None = None
    style: str | None = None
    status: str | None = None
    is_delete: str | None = None


class RoleView(SettingViewBaseModel):
    role_id: str
    role_name: str | None = None
    role_descp: str | None = None
    created_user_name: str | None = None
    updated_user_name: str | None = None
    created_at: str | None = None
    updated_at: str | None = None
    parent_role_id: str | None = None
    role_level: str | None = None
    inherit_permissions: str | None = None
    # status: str | None = None
    # is_delete: str | None = None

    @classmethod
    def from_entity(cls, entity_model):
        model_dict = entity_model.__dict__
        model_dict = {camel_to_snake(k): str(v) for k, v in model_dict.items()}
        model_dict = {('role_descp' if k == 'role_desc' else k): v for k, v in model_dict.items()}
        return cls(**model_dict)


class RoleSelectView(SettingViewBaseModel):
    role_id: str
    role_name: str | None = None


class ResourceSelectView(SettingViewBaseModel):
    resource_id: str
    resource_name: str | None = None


class ButtonSelectView(SettingViewBaseModel):
    button_id: str
    button_name: str | None = None


if __name__ == '__main__':
    print(help(BaseModel.model_validate))