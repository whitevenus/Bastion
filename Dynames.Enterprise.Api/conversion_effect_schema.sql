-- ============================================
-- 转化效果看板 PostgreSQL 表结构
-- ============================================

-- 1. KPI 汇总数据表（按日期、渠道汇总）
CREATE TABLE IF NOT EXISTS "conversionEffectKpi" (
    id BIGSERIAL PRIMARY KEY,
    stat_date DATE NOT NULL,                    -- 统计日期
    channel VARCHAR(50),                         -- 渠道: sms, app_push, wechat, wecom, email, NULL表示全部
    sent_users BIGINT DEFAULT 0,                -- 发送用户数
    converted_users BIGINT DEFAULT 0,            -- 转化用户数
    user_conversion_rate DECIMAL(10, 4) DEFAULT 0,  -- 用户转化率 (%)
    order_conversion_rate DECIMAL(10, 4) DEFAULT 0, -- 订单转化率 (%)
    avg_order_value DECIMAL(12, 2) DEFAULT 0,   -- 平均订单价值
    roi DECIMAL(10, 4) DEFAULT 0,               -- ROI
    sms_roi DECIMAL(10, 4) DEFAULT 0,           -- 短信ROI
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(stat_date, channel)
);

-- 创建索引
CREATE INDEX "idxKpiDate" ON "conversionEffectKpi"(stat_date);
CREATE INDEX "idxKpiChannel" ON "conversionEffectKpi"(channel);
CREATE INDEX "idxKpiDateChannel" ON "conversionEffectKpi"(stat_date, channel);

-- 2. 策略详情数据表
CREATE TABLE IF NOT EXISTS "conversionEffectDetail" (
    id BIGSERIAL PRIMARY KEY,
    strategy_id VARCHAR(100) NOT NULL,          -- 策略ID
    strategy_name VARCHAR(255) NOT NULL,        -- 策略名称
    channel VARCHAR(50) NOT NULL,                -- 渠道: sms, app_push, wechat, wecom, email
    stat_date DATE NOT NULL,                    -- 统计日期
    sent_users BIGINT DEFAULT 0,                -- 发送用户数
    converted_users BIGINT DEFAULT 0,            -- 转化用户数
    user_conversion_rate DECIMAL(10, 4) DEFAULT 0,  -- 用户转化率 (%)
    order_conversion_rate DECIMAL(10, 4) DEFAULT 0,  -- 订单转化率 (%)
    avg_order_value DECIMAL(12, 2) DEFAULT 0,  -- 平均订单价值
    roi DECIMAL(10, 4) DEFAULT 0,              -- ROI
    sms_roi DECIMAL(10, 4) DEFAULT 0,           -- 短信ROI
    last_7days_conversion_rate DECIMAL(10, 4) DEFAULT 0, -- 最近7天转化率 (%)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引
CREATE INDEX "idxDetailStrategy" ON "conversionEffectDetail"(strategy_id);
CREATE INDEX "idxDetailDate" ON "conversionEffectDetail"(stat_date);
CREATE INDEX "idxDetailChannel" ON "conversionEffectDetail"(channel);
CREATE INDEX "idxDetailName" ON "conversionEffectDetail"(strategy_name);
CREATE INDEX "idxDetailDateChannel" ON "conversionEffectDetail"(stat_date, channel);

-- 更新时间触发器函数
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 创建触发器
CREATE TRIGGER "updateKpiUpdatedAt" BEFORE UPDATE ON "conversionEffectKpi"
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER "updateDetailUpdatedAt" BEFORE UPDATE ON "conversionEffectDetail"
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- 插入 Demo 数据
-- ============================================

-- 插入 KPI 汇总数据（最近30天的数据）
INSERT INTO "conversionEffectKpi" (stat_date, channel, sent_users, converted_users, user_conversion_rate, order_conversion_rate, avg_order_value, roi, sms_roi)
SELECT 
    CURRENT_DATE - (30 - generate_series(1, 30)) AS stat_date,
    NULL AS channel,
    (10000 + random() * 50000)::BIGINT AS sent_users,
    (500 + random() * 3000)::BIGINT AS converted_users,
    (2.5 + random() * 5.0)::DECIMAL(10, 4) AS user_conversion_rate,
    (1.5 + random() * 3.0)::DECIMAL(10, 4) AS order_conversion_rate,
    (100 + random() * 200)::DECIMAL(12, 2) AS avg_order_value,
    (1.2 + random() * 2.0)::DECIMAL(10, 4) AS roi,
    (1.0 + random() * 1.5)::DECIMAL(10, 4) AS sms_roi
ON CONFLICT (stat_date, channel) DO NOTHING;

-- 按渠道插入 KPI 数据（最近7天）
INSERT INTO "conversionEffectKpi" (stat_date, channel, sent_users, converted_users, user_conversion_rate, order_conversion_rate, avg_order_value, roi, sms_roi)
SELECT 
    CURRENT_DATE - (7 - generate_series(1, 7)) AS stat_date,
    channel,
    (1000 + random() * 5000)::BIGINT AS sent_users,
    (50 + random() * 300)::BIGINT AS converted_users,
    (2.0 + random() * 4.0)::DECIMAL(10, 4) AS user_conversion_rate,
    (1.0 + random() * 2.5)::DECIMAL(10, 4) AS order_conversion_rate,
    (80 + random() * 150)::DECIMAL(12, 2) AS avg_order_value,
    (1.1 + random() * 1.8)::DECIMAL(10, 4) AS roi,
    (0.9 + random() * 1.3)::DECIMAL(10, 4) AS sms_roi
FROM (VALUES ('sms'), ('app_push'), ('wechat'), ('wecom'), ('email')) AS channels(channel)
ON CONFLICT (stat_date, channel) DO NOTHING;

-- 插入策略详情数据（最近30天，多个策略）
INSERT INTO "conversionEffectDetail" (strategy_id, strategy_name, channel, stat_date, sent_users, converted_users, user_conversion_rate, order_conversion_rate, avg_order_value, roi, sms_roi, last_7days_conversion_rate)
SELECT 
    'strategy_' || generate_series(1, 20) AS strategy_id,
    CASE (generate_series(1, 20) % 5)
        WHEN 0 THEN '双十一促销活动策略'
        WHEN 1 THEN '新用户注册优惠策略'
        WHEN 2 THEN '会员积分兑换策略'
        WHEN 3 THEN '商品推荐策略'
        ELSE '节日营销策略'
    END || '_' || generate_series(1, 20) AS strategy_name,
    (ARRAY['sms', 'app_push', 'wechat', 'wecom', 'email'])[(generate_series(1, 20) % 5) + 1] AS channel,
    CURRENT_DATE - (30 - (random() * 30)::INT) AS stat_date,
    (500 + random() * 3000)::BIGINT AS sent_users,
    (20 + random() * 200)::BIGINT AS converted_users,
    (1.5 + random() * 6.0)::DECIMAL(10, 4) AS user_conversion_rate,
    (1.0 + random() * 4.0)::DECIMAL(10, 4) AS order_conversion_rate,
    (50 + random() * 250)::DECIMAL(12, 2) AS avg_order_value,
    (0.8 + random() * 2.5)::DECIMAL(10, 4) AS roi,
    (0.7 + random() * 2.0)::DECIMAL(10, 4) AS sms_roi,
    (1.2 + random() * 5.5)::DECIMAL(10, 4) AS last_7days_conversion_rate;

-- 为每个策略插入多条历史数据（模拟30天的数据）
INSERT INTO "conversionEffectDetail" (strategy_id, strategy_name, channel, stat_date, sent_users, converted_users, user_conversion_rate, order_conversion_rate, avg_order_value, roi, sms_roi, last_7days_conversion_rate)
SELECT 
    'strategy_' || s.strategy_num AS strategy_id,
    CASE (s.strategy_num % 5)
        WHEN 0 THEN '双十一促销活动策略'
        WHEN 1 THEN '新用户注册优惠策略'
        WHEN 2 THEN '会员积分兑换策略'
        WHEN 3 THEN '商品推荐策略'
        ELSE '节日营销策略'
    END || '_' || s.strategy_num AS strategy_name,
    (ARRAY['sms', 'app_push', 'wechat', 'wecom', 'email'])[(s.strategy_num % 5) + 1] AS channel,
    CURRENT_DATE - (30 - d.day_offset) AS stat_date,
    (500 + random() * 3000)::BIGINT AS sent_users,
    (20 + random() * 200)::BIGINT AS converted_users,
    (1.5 + random() * 6.0)::DECIMAL(10, 4) AS user_conversion_rate,
    (1.0 + random() * 4.0)::DECIMAL(10, 4) AS order_conversion_rate,
    (50 + random() * 250)::DECIMAL(12, 2) AS avg_order_value,
    (0.8 + random() * 2.5)::DECIMAL(10, 4) AS roi,
    (0.7 + random() * 2.0)::DECIMAL(10, 4) AS sms_roi,
    (1.2 + random() * 5.5)::DECIMAL(10, 4) AS last_7days_conversion_rate
FROM generate_series(1, 20) AS s(strategy_num)
CROSS JOIN generate_series(1, 30) AS d(day_offset)
ON CONFLICT DO NOTHING;

-- 查询验证数据
SELECT 'KPI数据总数' AS description, COUNT(*) AS count FROM "conversionEffectKpi"
UNION ALL
SELECT '策略详情数据总数', COUNT(*) FROM "conversionEffectDetail";

