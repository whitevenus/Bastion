from fastapi import APIRouter, Request
from loguru import logger  
from models.entity.user_entity import UserEntity
from models.entity.role_entity import RoleEntity
from models.entity.resource_entity import ResourceEntity
from models.input.setting_input import userInput, roleInput, passwordInput
from models.input.tenant_input import tenantInput
from models.input.setting_switch import SettingSwitch
from models.entity.tenant.tenant_entity import TenantEntity
from models.response import RespData
from models.view.setting_view import UserView, RoleSelectView, RoleView, ResourceSelectView
from services.setting_service import SettingService

router = APIRouter()
setting_service = SettingService()


@router.api_route("/dynames/v1/role/getRoleById", methods=["OPTIONS", "GET"], tags=["Role"])
async def getRoleByIdRouter(tenantId: str, roleId: str):
    logger.info(f"get request:/dynames/v1/user/getRoleById")
    condition = [RoleEntity.TenantId == tenantId, RoleEntity.RoleId == roleId]
    role_info = setting_service.get_info_list(
        input_model=RoleEntity,
        output_model=RoleView,
        tenant_id=tenantId,
        condition=condition,
    )["data"]

    resource_list = setting_service.get_resource_by_id(tenantId, roleId)["data"]

    button_data = setting_service.get_button_data(tenantId, roleId, button_id_list=True)

    res_data = role_info[0]
    res_data["resources_data"] = resource_list
    res_data["buttons_data"] = button_data["button_data"]
    res_data["button_id_list"] = button_data["button_id_list"]
    return RespData().success(data=res_data)


@router.api_route("/dynames/v1/user/getAllUserList", methods=["OPTIONS", "GET"], tags=["User"])
async def getAllUserListRouter(tenantId,user_id,email,role_id, curPage, pageSize):

    logger.info(f"get request:/dynames/v1/user/getAllUserList")
    condition = [UserEntity.TenantId == tenantId]
    if user_id and user_id != "null":
        condition.append(UserEntity.UserId.like("%" + user_id + "%"))
    if email and email != "null":
        condition.append(UserEntity.Email.like("%" + email + "%"))
    if role_id and role_id != "null":
        condition.append(UserEntity.RoleId == role_id)
    resp = setting_service.get_info_list(
        input_model=UserEntity,
        output_model=UserView,
        tenant_id=tenantId,
        condition=condition,
        page_num=int(curPage),
        page_size=int(pageSize),
        get_created=True,
        get_role_name=True
    )
    return resp


@router.api_route("/dynames/v1/role/getAllRoleList", methods=["OPTIONS", "GET"], tags=["Role"])
async def getAllRoleListRouter(tenantId, curPage, pageSize):
    logger.info(f"get request:/dynames/v1/role/getAllRoleList")
    condition = [RoleEntity.TenantId == tenantId, RoleEntity.IsDelete == "0"]
    resp = setting_service.get_info_list(
        input_model=RoleEntity,
        output_model=RoleView,
        tenant_id=tenantId,
        condition=condition,
        page_num=int(curPage),
        page_size=int(pageSize),
        get_created=True
    )
    return resp


@router.api_route("/dynames/v1/role/getRoleSelectOption", methods=["OPTIONS", "GET"], tags=["Role"])
async def getRoleSelectOptionRouter(tenantId: str):
    logger.info(f"get request:/dynames/v1/role/getRoleSelectOption")
    condition = [RoleEntity.TenantId == tenantId, RoleEntity.IsDelete != "1"]
    resp = setting_service.get_info_list(
        input_model=RoleEntity,
        output_model=RoleSelectView,
        tenant_id=tenantId,
        condition=condition
    )
    return resp


@router.api_route("/dynames/v1/resource/getResourcesOption", methods=["OPTIONS", "GET"], tags=["Resource"])
async def getResourcesOptionRouter(tenantId: str):
    logger.info(f"get request:/dynames/v1/resource/getResourcesOption")
    condition = [ResourceEntity.TenantId == tenantId]
    resp = setting_service.get_info_list(
        input_model=ResourceEntity,
        output_model=ResourceSelectView,
        tenant_id=tenantId,
        condition=condition
    )
    return resp


@router.api_route("/dynames/v1/resource/getButtonsOption", methods=["OPTIONS", "GET"], tags=["Button"])
async def getButtonsOptionRouter(tenantId: str):
    logger.info(f"get request:/dynames/v1/resource/getButtonsOption")

    button_data = setting_service.get_button_data(tenantId)

    return RespData().success(data=button_data["button_data"])


@router.api_route("/dynames/v1/resource/getUserMenu", methods=["OPTIONS", "GET"], tags=["Resource"])
async def getUserMenuRouter(tenantId: str, userId: str):
    logger.info(f"get request:/dynames/v1/resource/getUserMenu")

    resp = setting_service.get_user_menu(tenantId, userId)

    return resp


@router.api_route("/dynames/v1/user/disableUser", methods=["OPTIONS", "POST"], tags=["User"])
async def disableUserRouter(data: userInput):
    logger.info(f"get request:/dynames/v1/role/delRole")
    user_dict = data.dict()
    resp = setting_service.disable_user(
        tenant_id=user_dict["tenantId"],
        user_id=user_dict["userId"],
        status=user_dict["status"],
        login_id=user_dict["loginId"]
    )
    return resp


@router.api_route("/dynames/v1/user/updUser", methods=["OPTIONS", "POST"], tags=["User"])
async def updUserRouter(data: userInput):
    logger.info(f"get request:/dynames/v1/role/updUser")
    user_dict = data.dict()
    resp = setting_service.update_user(
        tenant_id=user_dict["tenantId"],
        user_id=user_dict["userId"],
        user_name=user_dict["userName"],
        email=user_dict["email"],
        role_id=user_dict["roleId"],
        login_id=user_dict["loginId"]
    )
    return resp


@router.api_route("/dynames/v1/user/createUser", methods=["OPTIONS", "POST"], tags=["User"])
async def createUserRouter(data: userInput):
    user_dict = data.dict()
    logger.info(f"get request:/dynames/v1/user/createUser")
    resp = setting_service.create_user(
        tenant_id=user_dict["tenantId"],
        user_name=user_dict["userName"],
        email=user_dict["email"],
        password=user_dict["password"],
        role_id=user_dict["roleId"],
        login_id=user_dict["loginId"]
    )
    return resp


@router.api_route("/dynames/v1/role/updRole", methods=["OPTIONS", "POST"], tags=["Role"])
async def updRoleRouter(data: roleInput):
    logger.info(f"get request:/dynames/v1/role/updRole")
    role_dict = data.dict()
    resp = setting_service.update_role(
        tenant_id=role_dict["tenantId"],
        role_id=role_dict["roleId"],
        role_name=role_dict["roleName"],
        role_desc=role_dict["roleDescp"],
        login_id=role_dict["loginId"],
        resource_list=role_dict["resourceList"],
        button_list=role_dict["buttonList"]
    )
    return resp


@router.api_route("/dynames/v1/role/createRole", methods=["OPTIONS", "POST"], tags=["Role"])
async def createRoleRouter(data: roleInput):
    logger.info(f"get request:/dynames/v1/role/addRole")
    role_dict = data.dict()
    resp = setting_service.create_role(
        tenant_id=role_dict["tenantId"],
        role_name=role_dict["roleName"],
        role_desc=role_dict["roleDescp"],
        login_id=role_dict["loginId"],
        resource_list=role_dict["resourceList"],
        button_list=role_dict["buttonList"])
    return resp


@router.api_route("/dynames/v1/role/delRole", methods=["OPTIONS", "POST"], tags=["Role"])
async def delRoleRouter(data: roleInput):
    logger.info(f"get request:/dynames/v1/role/delRole")
    role_dict = data.dict()
    resp = setting_service.delete_role(
        tenant_id=role_dict["tenantId"],
        role_id=role_dict["roleId"],
        login_id=role_dict["loginId"]
    )
    return resp


@router.api_route("/dynames/v1/tenant/updateTimeZone", methods=["OPTIONS", "POST"], tags=["Tenant"])
async def updateTimeZoneRouter(data: tenantInput, request: Request):
    tenant_id = request.state.tenantId
    resp = setting_service.update_timezone(
        tenant_id=tenant_id,
        timezone=data.time_zone
    )
    return resp


@router.api_route("/dynames/v1/user/updatePassword", methods=["OPTIONS", "POST"], tags=["User"])
async def updatePasswordRouter(data: passwordInput, request: Request):
    # 支持已登录和未登录两种情况
    # 已登录：从 request.state 获取 tenant_id 和 user_id
    # 未登录：从请求参数获取 email，tenant_id 需要从 email 对应的用户中获取
    try:
        tenant_id = getattr(request.state, 'tenantId', None)
        user_id = getattr(request.state, 'userId', None)
        
        # 如果未登录，使用 email 查找用户
        if not user_id and data.email:
            from models.entity.user_entity import UserEntity
            from lib.db.pg_orm import postgres_utils
            user_condition = [UserEntity.Email == data.email, UserEntity.Status == 1]
            user_info = postgres_utils.get_unique(UserEntity, user_condition)
            if user_info:
                tenant_id = user_info.TenantId
                user_id = user_info.UserId
            else:
                from models.response import RespData
                return RespData().fail(errorCode="404", errorMessage="用户不存在")
        elif not user_id and not data.email:
            from models.response import RespData
            return RespData().fail(errorCode="480", errorMessage="未登录时必须提供邮箱")
        
        resp = setting_service.update_password(
            tenant_id=tenant_id,
            user_id=user_id,
            old_password=data.oldPassword,
            new_password=data.newPassword,
            email=data.email
        )
        return resp
    except Exception as e:
        from models.response import RespData
        from loguru import logger
        logger.error(f"修改密码失败: {str(e)}", exc_info=True)
        return RespData().fail(errorCode="500", errorMessage=str(e))

@router.api_route("/dynames/v1/tenant/getTenantInfo", methods=["OPTIONS", "GET"], tags=["Tenant"])
async def getTenantInfoRouter(tenantId: str):

    logger.info(f"get request:/dynames/v1/tenant/getTenantInfo")

    # 构建查询条件
    condition = [TenantEntity.TenantId == tenantId]

    # 调用服务层方法获取租户信息
    resp = setting_service.get_tenant_info(
        tenant_id=tenantId,
        condition=condition
    )
    return resp


@router.api_route("/dynames/v1/tenant/updateWechatSubscription", methods=["OPTIONS", "POST"], tags=["Tenant"])
async def updateWechatSubscriptionRouter(request: SettingSwitch):
    """
    更新微信订阅号API开关状态
    """
    logger.info(
        f"post request:/dynames/v1/tenant/updateWechatSubscription, tenantId: {request.tenantId}, is_enabled: {request.is_enabled}")

    try:
        # 构建查询条件
        condition = [TenantEntity.TenantId == request.tenantId]

        # 更新数据库
        result = setting_service.update_tenant_field(
            condition=condition,
            field_name="IsWechatAPISubscription",
            field_value=request.is_enabled
        )
        return result

    except Exception as e:
        logger.error(f"更新状态失败: {e}")
        return RespData().fail(errorCode=500, errorMessage=f"更新失败: {str(e)}")


@router.api_route("/dynames/v1/tenant/updateWechatOfficial", methods=["OPTIONS", "POST"], tags=["Tenant"])
async def updateWechatOfficialRouter(request: SettingSwitch):
    """
    更新微信公众号API开关状态
    """
    logger.info(f"post request:/dynames/v1/tenant/updateWechatOfficial, tenantId: {request.tenantId}, is_enabled: {request.is_enabled}")

    try:
        # 构建查询条件
        condition = [TenantEntity.TenantId == request.tenantId]

        # 更新数据库
        result = setting_service.update_tenant_field(
            condition=condition,
            field_name="IsWechatAPIOfficial",
            field_value=request.is_enabled
        )
        return result

    except Exception as e:
        logger.error(f"更新状态失败: {e}")
        return RespData().fail(errorCode=500, errorMessage=f"更新失败: {str(e)}")