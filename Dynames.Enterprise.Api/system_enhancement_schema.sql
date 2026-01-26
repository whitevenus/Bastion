-- ============================================
-- 系统功能增强数据库表结构
-- ============================================

-- 1. 角色表增强（添加角色继承字段）
ALTER TABLE "Role" ADD COLUMN IF NOT EXISTS parent_role_id BIGINT NULL;
ALTER TABLE "Role" ADD COLUMN IF NOT EXISTS role_level INT DEFAULT 1;
ALTER TABLE "Role" ADD COLUMN IF NOT EXISTS inherit_permissions BOOLEAN DEFAULT true;

-- 添加外键约束（防止循环引用）
-- 注意：PostgreSQL中需要先检查约束是否存在
-- 使用主键Id作为外键引用（这是最可靠的方式）
-- 注意：parent_role_id存储的是主键Id的值，而不是RoleId的值
-- 在应用层，当需要设置parent_role_id时，先通过RoleId查找对应的Id，然后存储Id
-- 当需要获取父角色信息时，通过parent_role_id（存储的是Id）直接查找角色

DO $$
BEGIN
    -- 检查约束是否已存在
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'fk_role_parent'
    ) THEN
        -- 使用主键Id作为外键引用
        ALTER TABLE "Role" ADD CONSTRAINT fk_role_parent 
            FOREIGN KEY (parent_role_id) REFERENCES "Role"("Id") ON DELETE SET NULL;
        RAISE NOTICE '已创建外键约束 fk_role_parent (引用主键Id)';
    ELSE
        RAISE NOTICE '外键约束 fk_role_parent 已存在';
    END IF;
EXCEPTION WHEN OTHERS THEN
    RAISE NOTICE '创建外键约束失败: %', SQLERRM;
    RAISE NOTICE '将在应用层进行循环引用检查';
END $$;

-- 添加索引
CREATE INDEX IF NOT EXISTS idx_role_parent ON "Role"(parent_role_id);
CREATE INDEX IF NOT EXISTS idx_role_level ON "Role"(role_level);

-- ============================================
-- 2. 操作日志表
-- ============================================
CREATE TABLE IF NOT EXISTS operation_log (
    log_id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    user_name VARCHAR(100),
    operation_type VARCHAR(50) NOT NULL,
    operation_object VARCHAR(100),
    operation_action VARCHAR(50),
    operation_detail VARCHAR(500),
    request_url VARCHAR(500),
    request_method VARCHAR(10),
    request_params TEXT,
    request_body TEXT,
    response_code INT,
    response_data TEXT,
    ip_address VARCHAR(50),
    user_agent TEXT,
    operation_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    success BOOLEAN DEFAULT true,
    error_message TEXT,
    before_data TEXT,
    after_data TEXT,
    tenant_id VARCHAR(100) NOT NULL
);

COMMENT ON TABLE operation_log IS '操作日志表';
COMMENT ON COLUMN operation_log.log_id IS '日志ID，主键';
COMMENT ON COLUMN operation_log.user_id IS '操作人ID';
COMMENT ON COLUMN operation_log.user_name IS '操作人姓名';
COMMENT ON COLUMN operation_log.operation_type IS '操作类型：CREATE,UPDATE,DELETE,QUERY,LOGIN,LOGOUT,EXPORT,IMPORT';
COMMENT ON COLUMN operation_log.operation_object IS '操作对象：user,role,strategy等';
COMMENT ON COLUMN operation_log.operation_action IS '操作动作：createUser,updateUser等';
COMMENT ON COLUMN operation_log.operation_detail IS '操作详情描述';
COMMENT ON COLUMN operation_log.request_url IS '请求URL';
COMMENT ON COLUMN operation_log.request_method IS '请求方法：GET,POST,PUT,DELETE';
COMMENT ON COLUMN operation_log.request_params IS '请求参数（JSON格式）';
COMMENT ON COLUMN operation_log.request_body IS '请求体（JSON格式）';
COMMENT ON COLUMN operation_log.response_code IS '响应状态码';
COMMENT ON COLUMN operation_log.response_data IS '响应数据（JSON格式，可截断）';
COMMENT ON COLUMN operation_log.ip_address IS 'IP地址';
COMMENT ON COLUMN operation_log.user_agent IS 'User-Agent';
COMMENT ON COLUMN operation_log.operation_time IS '操作时间';
COMMENT ON COLUMN operation_log.success IS '操作是否成功';
COMMENT ON COLUMN operation_log.error_message IS '错误信息';
COMMENT ON COLUMN operation_log.before_data IS '操作前数据（JSON格式，用于对比）';
COMMENT ON COLUMN operation_log.after_data IS '操作后数据（JSON格式，用于对比）';
COMMENT ON COLUMN operation_log.tenant_id IS '租户ID';

-- 索引
CREATE INDEX IF NOT EXISTS idx_operation_log_user ON operation_log(user_id);
CREATE INDEX IF NOT EXISTS idx_operation_log_type ON operation_log(operation_type);
CREATE INDEX IF NOT EXISTS idx_operation_log_object ON operation_log(operation_object);
CREATE INDEX IF NOT EXISTS idx_operation_log_time ON operation_log(operation_time);
CREATE INDEX IF NOT EXISTS idx_operation_log_tenant ON operation_log(tenant_id);
CREATE INDEX IF NOT EXISTS idx_operation_log_success ON operation_log(success);
CREATE INDEX IF NOT EXISTS idx_operation_log_user_time ON operation_log(user_id, operation_time);

-- ============================================
-- 3. 安全审计日志表
-- ============================================
CREATE TABLE IF NOT EXISTS security_audit_log (
    audit_id BIGSERIAL PRIMARY KEY,
    event_type VARCHAR(50) NOT NULL,
    event_level VARCHAR(20) NOT NULL,
    user_id BIGINT,
    user_name VARCHAR(100),
    event_detail TEXT,
    ip_address VARCHAR(50),
    user_agent TEXT,
    event_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'PENDING',
    handler_id BIGINT,
    handler_name VARCHAR(100),
    handle_time TIMESTAMP,
    handle_remark TEXT,
    tenant_id VARCHAR(100) NOT NULL
);

COMMENT ON TABLE security_audit_log IS '安全审计日志表';
COMMENT ON COLUMN security_audit_log.audit_id IS '审计ID，主键';
COMMENT ON COLUMN security_audit_log.event_type IS '事件类型：LOGIN_FAILED,PERMISSION_DENIED,SENSITIVE_OPERATION等';
COMMENT ON COLUMN security_audit_log.event_level IS '事件等级：LOW,MEDIUM,HIGH,CRITICAL';
COMMENT ON COLUMN security_audit_log.user_id IS '触发用户ID';
COMMENT ON COLUMN security_audit_log.user_name IS '触发用户姓名';
COMMENT ON COLUMN security_audit_log.event_detail IS '事件详情描述';
COMMENT ON COLUMN security_audit_log.ip_address IS 'IP地址';
COMMENT ON COLUMN security_audit_log.user_agent IS 'User-Agent';
COMMENT ON COLUMN security_audit_log.event_time IS '事件时间';
COMMENT ON COLUMN security_audit_log.status IS '处理状态：PENDING,PROCESSED,IGNORED';
COMMENT ON COLUMN security_audit_log.handler_id IS '处理人ID';
COMMENT ON COLUMN security_audit_log.handler_name IS '处理人姓名';
COMMENT ON COLUMN security_audit_log.handle_time IS '处理时间';
COMMENT ON COLUMN security_audit_log.handle_remark IS '处理备注';
COMMENT ON COLUMN security_audit_log.tenant_id IS '租户ID';

-- 索引
CREATE INDEX IF NOT EXISTS idx_security_audit_type ON security_audit_log(event_type);
CREATE INDEX IF NOT EXISTS idx_security_audit_level ON security_audit_log(event_level);
CREATE INDEX IF NOT EXISTS idx_security_audit_time ON security_audit_log(event_time);
CREATE INDEX IF NOT EXISTS idx_security_audit_status ON security_audit_log(status);
CREATE INDEX IF NOT EXISTS idx_security_audit_user ON security_audit_log(user_id);
CREATE INDEX IF NOT EXISTS idx_security_audit_tenant ON security_audit_log(tenant_id);
CREATE INDEX IF NOT EXISTS idx_security_audit_user_time ON security_audit_log(user_id, event_time);

-- ============================================
-- 4. 安全告警规则表
-- ============================================
CREATE TABLE IF NOT EXISTS security_alert_rule (
    rule_id BIGSERIAL PRIMARY KEY,
    rule_name VARCHAR(100) NOT NULL,
    event_type VARCHAR(50) NOT NULL,
    event_level VARCHAR(20) NOT NULL,
    threshold INT NOT NULL,
    time_window INT NOT NULL,
    enabled BOOLEAN DEFAULT true,
    notification_types JSONB,
    recipients JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    tenant_id VARCHAR(100) NOT NULL
);

COMMENT ON TABLE security_alert_rule IS '安全告警规则表';
COMMENT ON COLUMN security_alert_rule.rule_id IS '规则ID，主键';
COMMENT ON COLUMN security_alert_rule.rule_name IS '规则名称';
COMMENT ON COLUMN security_alert_rule.event_type IS '事件类型';
COMMENT ON COLUMN security_alert_rule.event_level IS '事件等级';
COMMENT ON COLUMN security_alert_rule.threshold IS '触发阈值';
COMMENT ON COLUMN security_alert_rule.time_window IS '时间窗口（秒）';
COMMENT ON COLUMN security_alert_rule.enabled IS '是否启用';
COMMENT ON COLUMN security_alert_rule.notification_types IS '通知方式：["EMAIL","SMS","WEBHOOK"]';
COMMENT ON COLUMN security_alert_rule.recipients IS '接收人：["email1@example.com","email2@example.com"]';
COMMENT ON COLUMN security_alert_rule.created_at IS '创建时间';
COMMENT ON COLUMN security_alert_rule.updated_at IS '更新时间';
COMMENT ON COLUMN security_alert_rule.tenant_id IS '租户ID';

-- 索引
CREATE INDEX IF NOT EXISTS idx_alert_rule_type ON security_alert_rule(event_type);
CREATE INDEX IF NOT EXISTS idx_alert_rule_tenant ON security_alert_rule(tenant_id);

-- ============================================
-- 5. 渠道路由配置表
-- ============================================
CREATE TABLE IF NOT EXISTS channel_route (
    route_id BIGSERIAL PRIMARY KEY,
    route_name VARCHAR(100) NOT NULL,
    match_rules JSONB NOT NULL,
    enabled BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by BIGINT,
    tenant_id VARCHAR(100) NOT NULL
);

COMMENT ON TABLE channel_route IS '渠道路由配置表';
COMMENT ON COLUMN channel_route.route_id IS '路由ID，主键';
COMMENT ON COLUMN channel_route.route_name IS '路由名称';
COMMENT ON COLUMN channel_route.match_rules IS '匹配规则：{"path":"/api/user/*","methods":["GET","POST"]}';
COMMENT ON COLUMN channel_route.enabled IS '是否启用';
COMMENT ON COLUMN channel_route.created_at IS '创建时间';
COMMENT ON COLUMN channel_route.updated_at IS '更新时间';
COMMENT ON COLUMN channel_route.created_by IS '创建人ID';
COMMENT ON COLUMN channel_route.tenant_id IS '租户ID';

-- 索引
CREATE INDEX IF NOT EXISTS idx_route_tenant ON channel_route(tenant_id);
CREATE INDEX IF NOT EXISTS idx_route_enabled ON channel_route(enabled);

-- ============================================
-- 6. 渠道表
-- ============================================
CREATE TABLE IF NOT EXISTS channel (
    channel_id BIGSERIAL PRIMARY KEY,
    channel_name VARCHAR(100) NOT NULL,
    channel_url VARCHAR(500) NOT NULL,
    route_id BIGINT NOT NULL,
    weight INT DEFAULT 100,
    timeout INT DEFAULT 5000,
    retry_config JSONB,
    health_status VARCHAR(20) DEFAULT 'UNKNOWN',
    last_health_check TIMESTAMP,
    enabled BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    tenant_id VARCHAR(100) NOT NULL,
    CONSTRAINT fk_channel_route 
        FOREIGN KEY (route_id) REFERENCES channel_route(route_id) ON DELETE CASCADE
);

COMMENT ON TABLE channel IS '渠道表';
COMMENT ON COLUMN channel.channel_id IS '渠道ID，主键';
COMMENT ON COLUMN channel.channel_name IS '渠道名称';
COMMENT ON COLUMN channel.channel_url IS '渠道URL';
COMMENT ON COLUMN channel.route_id IS '所属路由ID';
COMMENT ON COLUMN channel.weight IS '权重（用于负载均衡）';
COMMENT ON COLUMN channel.timeout IS '超时时间（毫秒）';
COMMENT ON COLUMN channel.retry_config IS '重试配置：{"enabled":true,"maxAttempts":3,"retryDelay":1000}';
COMMENT ON COLUMN channel.health_status IS '健康状态：UNKNOWN,HEALTHY,UNHEALTHY';
COMMENT ON COLUMN channel.last_health_check IS '最后健康检查时间';
COMMENT ON COLUMN channel.enabled IS '是否启用';
COMMENT ON COLUMN channel.created_at IS '创建时间';
COMMENT ON COLUMN channel.updated_at IS '更新时间';
COMMENT ON COLUMN channel.tenant_id IS '租户ID';

-- 索引
CREATE INDEX IF NOT EXISTS idx_channel_route ON channel(route_id);
CREATE INDEX IF NOT EXISTS idx_channel_tenant ON channel(tenant_id);
CREATE INDEX IF NOT EXISTS idx_channel_health ON channel(health_status);

