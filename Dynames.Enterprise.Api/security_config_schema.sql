-- ============================================
-- 安全配置表（全账号通用）
-- ============================================
CREATE TABLE IF NOT EXISTS security_config (
    config_id BIGSERIAL PRIMARY KEY,
    
    -- 密码策略
    min_password_length INTEGER DEFAULT 8,
    require_uppercase BOOLEAN DEFAULT true,
    require_lowercase BOOLEAN DEFAULT true,
    require_numbers BOOLEAN DEFAULT true,
    require_special_chars BOOLEAN DEFAULT true,
    password_expiration_days INTEGER DEFAULT 90,
    
    -- 登录策略
    max_login_attempts INTEGER DEFAULT 5,
    account_lockout_duration INTEGER DEFAULT 30,  -- 分钟
    session_timeout INTEGER DEFAULT 120,  -- 分钟
    enable_two_factor_auth BOOLEAN DEFAULT false,
    
    -- 数据加密
    enable_data_encryption BOOLEAN DEFAULT true,
    
    -- 审计字段
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_user_id BIGINT,
    updated_user_id BIGINT
    -- 注意：全账号通用，只允许一条配置记录
);

COMMENT ON TABLE security_config IS '安全配置表（全账号通用）';
COMMENT ON COLUMN security_config.config_id IS '配置ID，主键';
COMMENT ON COLUMN security_config.min_password_length IS '最小密码长度';
COMMENT ON COLUMN security_config.require_uppercase IS '要求大写字母';
COMMENT ON COLUMN security_config.require_lowercase IS '要求小写字母';
COMMENT ON COLUMN security_config.require_numbers IS '要求数字';
COMMENT ON COLUMN security_config.require_special_chars IS '要求特殊字符';
COMMENT ON COLUMN security_config.password_expiration_days IS '密码过期天数';
COMMENT ON COLUMN security_config.max_login_attempts IS '最大登录尝试次数';
COMMENT ON COLUMN security_config.account_lockout_duration IS '账户锁定时长（分钟）';
COMMENT ON COLUMN security_config.session_timeout IS '会话超时时间（分钟）';
COMMENT ON COLUMN security_config.enable_two_factor_auth IS '启用双因素认证';
COMMENT ON COLUMN security_config.enable_data_encryption IS '启用数据加密';
COMMENT ON COLUMN security_config.created_at IS '创建时间';
COMMENT ON COLUMN security_config.updated_at IS '更新时间';
COMMENT ON COLUMN security_config.created_user_id IS '创建用户ID';
COMMENT ON COLUMN security_config.updated_user_id IS '更新用户ID';

-- 注意：全账号通用配置，不需要租户索引

-- 创建更新时间触发器
CREATE OR REPLACE FUNCTION update_security_config_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_security_config_updated_at
    BEFORE UPDATE ON security_config
    FOR EACH ROW
    EXECUTE FUNCTION update_security_config_updated_at();

