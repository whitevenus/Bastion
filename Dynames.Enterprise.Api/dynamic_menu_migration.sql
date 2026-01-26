-- 动态菜单数据库迁移脚本
-- 完整更新 Resource 表：添加 Name 字段、更新所有资源信息、设置排序、清理无用资源

-- ============================================
-- 第一部分：表结构更新
-- ============================================

-- 1. 添加 Name 字段到 Resource 表
ALTER TABLE "Resource" ADD COLUMN IF NOT EXISTS "Name" VARCHAR(255);

-- 2. 添加排序字段（如果不存在）
ALTER TABLE "Resource" ADD COLUMN IF NOT EXISTS "SortOrder" INTEGER DEFAULT 0;

-- ============================================
-- 第二部分：定义有效的资源路径（白名单）
-- ============================================

-- 创建临时表存储有效资源路径
CREATE TEMP TABLE IF NOT EXISTS valid_resources (
    path VARCHAR(255) PRIMARY KEY,
    resource_name_zh VARCHAR(255),
    resource_name_en VARCHAR(255),
    name VARCHAR(255),
    component VARCHAR(255),
    icon VARCHAR(255),
    parent_path VARCHAR(255),
    sort_order INTEGER,
    is_hide BOOLEAN DEFAULT FALSE
);

-- 插入所有有效资源
INSERT INTO valid_resources (path, resource_name_zh, resource_name_en, name, component, icon, parent_path, sort_order, is_hide) VALUES
-- ============================================
-- 一级菜单（按业务逻辑排序）
-- ============================================
('/audience', '人群管理', 'Audience Management', 'Audience', NULL, 'pie-chart', NULL, 1, FALSE),
('/strategy', '策略管理', 'Strategy Management', 'Strategy', NULL, 'bulb', NULL, 2, FALSE),
('/report/conversionEffect', '转化效果', 'Conversion Effect', 'ConversionEffectDashboard', 'report/ConversionEffectDashboard', 'line-chart', NULL, 3, FALSE),
('/authority', '权限管理', 'Authority Management', 'Authority', NULL, 'safety', NULL, 4, FALSE),
('/system', '系统设置', 'System Settings', 'System', NULL, 'setting', NULL, 5, FALSE),

-- ============================================
-- /audience 人群管理 - 子菜单（按使用频率排序）
-- ============================================
('/audience/userGroupList', '人群管理', 'Audience Management', 'UserGroupList', 'crowd/UserGroupList', 'usergroup-add', '/audience', 1, FALSE),
('/audience/userAnalysis', '人群分析', 'User Analysis', 'UserAnalysis', 'crowd/UserGroupAnalysis', 'bar-chart', '/audience', 2, FALSE),
('/audience/customGroup', '自定义人群', 'Custom Group', 'CustomGroup', 'crowd/customGroup', 'user', '/audience', 3, FALSE),
('/audience/uploadPackage', '上传人群包', 'Upload Package', 'UploadPackage', 'crowd/UploadUserGroupPackage', 'upload', '/audience', 4, FALSE),
('/audience/crmDetail', 'CRM详情', 'CRM Detail', 'CrmDetail', 'crowd/crmDetail', 'file-text', '/audience', 5, FALSE),
('/audience/addUserGroup', '添加人群', 'Add User Group', 'AddUserGroup', 'crowd/AddUserGroup', 'plus', '/audience', 6, TRUE), -- 不在菜单显示
('/audience/userGroupDetail', '人群详情', 'User Group Detail', 'UserGroupDetail', 'crowd/UserGroupDetail', 'file', '/audience', 7, TRUE), -- 不在菜单显示

-- ============================================
-- /strategy 策略管理 - 子菜单（按功能分组排序）
-- ============================================
-- 策略核心功能
('/strategy/mgmt/mgmtStrategy', '策略管理', 'Strategy Management', 'MgmtStrategy', 'application/ai/StrategyPushMgt', 'tool', '/strategy', 1, FALSE),
('/strategy/store', '策略库', 'Strategy Store', 'StrategyStore', 'application/ai/PushStrategy', 'database', '/strategy', 2, FALSE),
('/strategy/mgmt/uploadStrategy', '上传策略', 'Upload Strategy', 'UploadStrategy', 'application/ai/UploadStrategy', 'upload', '/strategy', 3, FALSE),
('/strategy/StrategyCategory', '策略分类', 'Strategy Category', 'StrategyCategory', 'application/ai/StrategyCategory', 'folder', '/strategy', 4, FALSE),
('/strategy/workflow', '工作流', 'Workflow', 'Workflow', 'application/ai/StrategyTaskConfig', 'apartment', '/strategy', 5, FALSE),
('/strategy/UnSubscribe', '黑白名单', 'Black and White List', 'BlackAndWhiteList', 'application/ai/blackAndWhiteList/index', 'block', '/strategy', 6, FALSE),
-- 内容素材管理
('/strategy/content/txtManagement', '文本管理', 'Text Management', 'TxtManagement', 'material/textManagement', 'file-text', '/strategy', 7, FALSE),
('/strategy/coupon', '优惠券管理', 'Coupon Management', 'CouponManagement', 'material/couponMgt', 'gift', '/strategy', 8, FALSE),
('/strategy/wecom', '企微管理', 'WeCom Management', 'WecomManagement', 'material/wecomMgt', 'wechat', '/strategy', 9, FALSE),

-- ============================================
-- /authority 权限管理 - 子菜单
-- ============================================
('/authority/userManagement', '用户管理', 'User Management', 'UserManagement', 'system/UserMgt', 'user', '/authority', 1, FALSE),
('/authority/roleManagement', '角色管理', 'Role Management', 'RoleManagement', 'system/SysSettingMgt', 'team', '/authority', 2, FALSE),

-- ============================================
-- /system 系统设置 - 子菜单（按功能分组排序）
-- ============================================
-- 基础设置
('/system/systemManagement', '系统管理', 'System Management', 'SystemManagement', 'system/systemManagement/index', 'setting', '/system', 1, FALSE),
('/system/channelRoute', '渠道路由', 'Channel Route', 'ChannelRoute', 'system/ChannelRoute', 'swap', '/system', 2, FALSE),
('/system/tagManagement', '标签管理', 'Tag Management', 'TagManagement', 'data-setup/TagMgt', 'tags', '/system', 3, FALSE),
-- 日志与审计
('/system/operationLog', '操作日志', 'Operation Log', 'OperationLog', 'system/OperationLog', 'file-text', '/system', 4, FALSE),
('/system/securityAudit', '安全审计', 'Security Audit', 'SecurityAudit', 'system/SecurityAudit', 'safety', '/system', 5, FALSE),
('/system/securityConfig', '安全配置', 'Security Config', 'SecurityConfig', 'system/SecurityConfig', 'lock', '/system', 6, FALSE)
ON CONFLICT (path) DO NOTHING;

-- ============================================
-- 第三部分：更新现有资源
-- ============================================

-- 更新所有有效资源的完整信息
UPDATE "Resource" r
SET 
    "ResourceName" = vr.resource_name_zh || ' / ' || vr.resource_name_en,
    "Name" = vr.name,
    "Component" = vr.component,
    "Icon" = vr.icon,
    "SortOrder" = vr.sort_order,
    "Meta" = jsonb_build_object(
        'title', vr.resource_name_zh,
        'title_en', vr.resource_name_en,
        'isHide', vr.is_hide
    )::text,
    "UpdatedAt" = NOW()
FROM valid_resources vr
WHERE r."Path" = vr.path;

-- ============================================
-- 第四部分：插入缺失的资源
-- ============================================

DO $$
DECLARE
    tenant_record RECORD;
    vr_record RECORD;
    parent_resource_id BIGINT;
    new_resource_id BIGINT;
BEGIN
    -- 遍历所有租户
    FOR tenant_record IN SELECT DISTINCT "TenantId" FROM "Resource" LOOP
        -- 遍历所有有效资源
        FOR vr_record IN SELECT * FROM valid_resources LOOP
            -- 检查该租户下是否已存在该资源
            IF NOT EXISTS (
                SELECT 1 FROM "Resource" 
                WHERE "Path" = vr_record.path 
                AND "TenantId" = tenant_record."TenantId"
            ) THEN
                -- 获取父资源的 ResourceId
                parent_resource_id := NULL;
                IF vr_record.parent_path IS NOT NULL THEN
                    SELECT "ResourceId" INTO parent_resource_id
                    FROM "Resource"
                    WHERE "Path" = vr_record.parent_path 
                    AND "TenantId" = tenant_record."TenantId"
                    LIMIT 1;
                END IF;
                
                -- 生成新的 ResourceId
                SELECT COALESCE(MAX("ResourceId"), 0) + 1 INTO new_resource_id
                FROM "Resource"
                WHERE "TenantId" = tenant_record."TenantId";
                
                -- 插入新资源
                INSERT INTO "Resource" (
                    "TenantId", 
                    "ResourceId", 
                    "ResourceName", 
                    "Path", 
                    "Name", 
                    "Component", 
                    "ParentId", 
                    "Type", 
                    "Meta", 
                    "Icon", 
                    "Status", 
                    "IsDelete",
                    "SortOrder",
                    "CreatedAt", 
                    "UpdatedAt"
                ) VALUES (
                    tenant_record."TenantId",
                    new_resource_id,
                    vr_record.resource_name_zh || ' / ' || vr_record.resource_name_en,
                    vr_record.path,
                    vr_record.name,
                    vr_record.component,
                    parent_resource_id,
                    'menu',
                    jsonb_build_object(
                        'title', vr_record.resource_name_zh,
                        'title_en', vr_record.resource_name_en,
                        'isHide', vr_record.is_hide
                    )::text,
                    vr_record.icon,
                    '1',
                    '0',
                    vr_record.sort_order,
                    NOW(),
                    NOW()
                );
                
                RAISE NOTICE '已为租户 % 插入资源 %', tenant_record."TenantId", vr_record.path;
            END IF;
        END LOOP;
    END LOOP;
END $$;

-- ============================================
-- 第五部分：清理无用资源（标记为删除）
-- ============================================

-- 标记不在有效资源列表中的资源为删除（但保留数据）
UPDATE "Resource" r
SET 
    "IsDelete" = '1',
    "UpdatedAt" = NOW()
WHERE NOT EXISTS (
    SELECT 1 FROM valid_resources vr WHERE vr.path = r."Path"
)
AND r."IsDelete" = '0'
AND r."Path" IS NOT NULL
AND r."Path" != '';

-- 统计清理结果
DO $$
DECLARE
    deleted_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO deleted_count
    FROM "Resource"
    WHERE "IsDelete" = '1'
    AND NOT EXISTS (
        SELECT 1 FROM valid_resources vr WHERE vr.path = "Resource"."Path"
    );
    RAISE NOTICE '已标记 % 个无用资源为删除状态', deleted_count;
END $$;

-- ============================================
-- 第六部分：更新父资源ID（确保关联正确）
-- ============================================

UPDATE "Resource" r
SET "ParentId" = (
    SELECT parent."ResourceId"
    FROM valid_resources vr
    JOIN "Resource" parent ON parent."Path" = vr.parent_path
    WHERE vr.path = r."Path"
    AND parent."TenantId" = r."TenantId"
    LIMIT 1
)
WHERE EXISTS (
    SELECT 1 FROM valid_resources vr 
    WHERE vr.path = r."Path" 
    AND vr.parent_path IS NOT NULL
)
AND r."IsDelete" = '0';

-- ============================================
-- 完成提示
-- ============================================

DO $$
BEGIN
    RAISE NOTICE '资源表迁移完成！';
    RAISE NOTICE '已更新所有有效资源的名称、图标、组件路径和排序';
    RAISE NOTICE '已标记无用资源为删除状态';
END $$;
