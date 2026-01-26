-- ============================================
-- 用户表安全字段迁移脚本
-- ============================================

-- 添加密码过期时间字段
ALTER TABLE "Users" ADD COLUMN IF NOT EXISTS password_expired_at TIMESTAMP;

-- 添加账户锁定到期时间字段
ALTER TABLE "Users" ADD COLUMN IF NOT EXISTS locked_until TIMESTAMP;

-- 修改 TryCount 字段类型为 INTEGER（如果原来是 String）
-- 注意：如果 TryCount 字段已有数据，需要先转换
DO $$
BEGIN
    -- 检查 TryCount 字段类型
    IF EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'Users' 
        AND column_name = 'TryCount' 
        AND data_type = 'character varying'
    ) THEN
        -- 如果 TryCount 是字符串类型，先转换为整数
        ALTER TABLE "Users" ALTER COLUMN "TryCount" TYPE INTEGER USING 
            CASE 
                WHEN "TryCount" ~ '^[0-9]+$' THEN "TryCount"::INTEGER
                ELSE 0
            END;
    ELSIF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'Users' 
        AND column_name = 'TryCount'
    ) THEN
        -- 如果 TryCount 字段不存在，创建它
        ALTER TABLE "Users" ADD COLUMN "TryCount" INTEGER DEFAULT 0;
    ELSE
        -- 如果已经是 INTEGER 类型，确保默认值为 0
        ALTER TABLE "Users" ALTER COLUMN "TryCount" SET DEFAULT 0;
    END IF;
END $$;

-- 确保 TryCount 默认值为 0
ALTER TABLE "Users" ALTER COLUMN "TryCount" SET DEFAULT 0;

-- 更新现有记录的 TryCount 为 0（如果为 NULL）
UPDATE "Users" SET "TryCount" = 0 WHERE "TryCount" IS NULL;

COMMENT ON COLUMN "Users".password_expired_at IS '密码过期时间';
-- 添加注释
COMMENT ON COLUMN "Users".locked_until IS '账户锁定到期时间（超过此时间后自动解锁）';
COMMENT ON COLUMN "Users"."TryCount" IS '当前登录尝试次数';

