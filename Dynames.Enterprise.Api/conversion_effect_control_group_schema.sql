-- ============================================
-- 控制组功能 - 数据库结构更新
-- ============================================
-- 说明：控制组是10%的人数，不发送营销内容，用来和正常组（90%）做对比

-- 1. 更新 KPI 汇总表，增加控制组字段
ALTER TABLE "conversionEffectKpi" 
ADD COLUMN IF NOT EXISTS group_type VARCHAR(20) DEFAULT 'normal',  -- 'normal'=正常组, 'control'=控制组
ADD COLUMN IF NOT EXISTS control_group_users BIGINT DEFAULT 0,      -- 控制组用户数（10%）
ADD COLUMN IF NOT EXISTS control_group_converted_users BIGINT DEFAULT 0,  -- 控制组转化用户数
ADD COLUMN IF NOT EXISTS control_group_user_conversion_rate DECIMAL(10, 4) DEFAULT 0,  -- 控制组用户转化率
ADD COLUMN IF NOT EXISTS control_group_order_conversion_rate DECIMAL(10, 4) DEFAULT 0,  -- 控制组订单转化率
ADD COLUMN IF NOT EXISTS control_group_avg_order_value DECIMAL(12, 2) DEFAULT 0,  -- 控制组平均订单价值
ADD COLUMN IF NOT EXISTS control_group_roi DECIMAL(10, 4) DEFAULT 0,  -- 控制组ROI
ADD COLUMN IF NOT EXISTS lift_rate DECIMAL(10, 4) DEFAULT 0;  -- 提升率 = (正常组转化率 - 控制组转化率) / 控制组转化率 * 100

-- 更新唯一约束，包含 group_type
ALTER TABLE "conversionEffectKpi" DROP CONSTRAINT IF EXISTS "conversionEffectKpi_stat_date_channel_key";
ALTER TABLE "conversionEffectKpi" ADD CONSTRAINT "conversionEffectKpi_stat_date_channel_group_key" 
  UNIQUE(stat_date, channel, group_type);

-- 更新索引
CREATE INDEX IF NOT EXISTS "idxKpiGroupType" ON "conversionEffectKpi"(group_type);
CREATE INDEX IF NOT EXISTS "idxKpiDateChannelGroup" ON "conversionEffectKpi"(stat_date, channel, group_type);

-- 2. 更新策略详情表，增加控制组字段
ALTER TABLE "conversionEffectDetail" 
ADD COLUMN IF NOT EXISTS group_type VARCHAR(20) DEFAULT 'normal',  -- 'normal'=正常组, 'control'=控制组
ADD COLUMN IF NOT EXISTS control_group_users BIGINT DEFAULT 0,      -- 控制组用户数
ADD COLUMN IF NOT EXISTS control_group_converted_users BIGINT DEFAULT 0,  -- 控制组转化用户数
ADD COLUMN IF NOT EXISTS control_group_user_conversion_rate DECIMAL(10, 4) DEFAULT 0,  -- 控制组用户转化率
ADD COLUMN IF NOT EXISTS control_group_order_conversion_rate DECIMAL(10, 4) DEFAULT 0,  -- 控制组订单转化率
ADD COLUMN IF NOT EXISTS control_group_avg_order_value DECIMAL(12, 2) DEFAULT 0,  -- 控制组平均订单价值
ADD COLUMN IF NOT EXISTS control_group_roi DECIMAL(10, 4) DEFAULT 0,  -- 控制组ROI
ADD COLUMN IF NOT EXISTS lift_rate DECIMAL(10, 4) DEFAULT 0;  -- 提升率

-- 更新索引
CREATE INDEX IF NOT EXISTS "idxDetailGroupType" ON "conversionEffectDetail"(group_type);
CREATE INDEX IF NOT EXISTS "idxDetailStrategyGroup" ON "conversionEffectDetail"(strategy_id, group_type);
CREATE INDEX IF NOT EXISTS "idxDetailDateChannelGroup" ON "conversionEffectDetail"(stat_date, channel, group_type);

-- ============================================
-- 插入控制组 Demo 数据
-- ============================================

-- 插入控制组 KPI 数据（控制组用户数约为正常组的10%）
INSERT INTO "conversionEffectKpi" (
  stat_date, channel, group_type, 
  sent_users, converted_users, user_conversion_rate, order_conversion_rate, avg_order_value, roi,
  control_group_users, control_group_converted_users, control_group_user_conversion_rate,
  control_group_order_conversion_rate, control_group_avg_order_value, control_group_roi, lift_rate
)
SELECT 
  CURRENT_DATE - (30 - generate_series(1, 30)) AS stat_date,
  NULL AS channel,
  'control' AS group_type,
  -- 控制组数据（约为正常组的10%）
  (1000 + random() * 5000)::BIGINT AS sent_users,
  (30 + random() * 200)::BIGINT AS converted_users,
  (1.0 + random() * 2.0)::DECIMAL(10, 4) AS user_conversion_rate,  -- 控制组转化率通常较低
  (0.5 + random() * 1.5)::DECIMAL(10, 4) AS order_conversion_rate,
  (80 + random() * 150)::DECIMAL(12, 2) AS avg_order_value,
  (0.5 + random() * 1.0)::DECIMAL(10, 4) AS roi,
  -- 控制组字段（这里控制组就是自己，所以值相同）
  (1000 + random() * 5000)::BIGINT AS control_group_users,
  (30 + random() * 200)::BIGINT AS control_group_converted_users,
  (1.0 + random() * 2.0)::DECIMAL(10, 4) AS control_group_user_conversion_rate,
  (0.5 + random() * 1.5)::DECIMAL(10, 4) AS control_group_order_conversion_rate,
  (80 + random() * 150)::DECIMAL(12, 2) AS control_group_avg_order_value,
  (0.5 + random() * 1.0)::DECIMAL(10, 4) AS control_group_roi,
  -- 提升率 = (正常组 - 控制组) / 控制组 * 100
  (20 + random() * 80)::DECIMAL(10, 4) AS lift_rate
ON CONFLICT (stat_date, channel, group_type) DO NOTHING;

-- 更新正常组数据，添加控制组对比字段和提升率
UPDATE "conversionEffectKpi" n
SET 
  control_group_users = c.sent_users,
  control_group_converted_users = c.converted_users,
  control_group_user_conversion_rate = c.user_conversion_rate,
  control_group_order_conversion_rate = c.order_conversion_rate,
  control_group_avg_order_value = c.avg_order_value,
  control_group_roi = c.roi,
  lift_rate = CASE 
    WHEN c.user_conversion_rate > 0 THEN 
      ROUND(((n.user_conversion_rate - c.user_conversion_rate) / c.user_conversion_rate * 100)::DECIMAL, 2)
    ELSE 0 
  END
FROM "conversionEffectKpi" c
WHERE n.stat_date = c.stat_date 
  AND (n.channel = c.channel OR (n.channel IS NULL AND c.channel IS NULL))
  AND n.group_type = 'normal'
  AND c.group_type = 'control';

-- 插入策略详情控制组数据
INSERT INTO "conversionEffectDetail" (
  strategy_id, strategy_name, channel, stat_date, group_type,
  sent_users, converted_users, user_conversion_rate, order_conversion_rate, 
  avg_order_value, roi, last_7days_conversion_rate,
  control_group_users, control_group_converted_users, control_group_user_conversion_rate,
  control_group_order_conversion_rate, control_group_avg_order_value, control_group_roi, lift_rate
)
SELECT 
  'strategy_' || s.strategy_num AS strategy_id,
  CASE (s.strategy_num % 5)
    WHEN 0 THEN '双十一促销活动策略'
    WHEN 1 THEN '新用户注册优惠策略'
    WHEN 2 THEN '会员积分兑换策略'
    WHEN 3 THEN '商品推荐策略'
    ELSE '节日营销策略'
  END || '_' || s.strategy_num || '_控制组' AS strategy_name,
  (ARRAY['sms', 'app_push', 'wechat', 'wecom', 'email'])[(s.strategy_num % 5) + 1] AS channel,
  CURRENT_DATE - (30 - d.day_offset) AS stat_date,
  'control' AS group_type,
  -- 控制组数据（约为正常组的10%）
  (50 + random() * 300)::BIGINT AS sent_users,
  (2 + random() * 20)::BIGINT AS converted_users,
  (0.8 + random() * 2.5)::DECIMAL(10, 4) AS user_conversion_rate,
  (0.5 + random() * 1.5)::DECIMAL(10, 4) AS order_conversion_rate,
  (40 + random() * 100)::DECIMAL(12, 2) AS avg_order_value,
  (0.3 + random() * 1.2)::DECIMAL(10, 4) AS roi,
  (0.9 + random() * 2.8)::DECIMAL(10, 4) AS last_7days_conversion_rate,
  -- 控制组字段（自己）
  (50 + random() * 300)::BIGINT AS control_group_users,
  (2 + random() * 20)::BIGINT AS control_group_converted_users,
  (0.8 + random() * 2.5)::DECIMAL(10, 4) AS control_group_user_conversion_rate,
  (0.5 + random() * 1.5)::DECIMAL(10, 4) AS control_group_order_conversion_rate,
  (40 + random() * 100)::DECIMAL(12, 2) AS control_group_avg_order_value,
  (0.3 + random() * 1.2)::DECIMAL(10, 4) AS control_group_roi,
  (15 + random() * 60)::DECIMAL(10, 4) AS lift_rate
FROM generate_series(1, 20) AS s(strategy_num)
CROSS JOIN generate_series(1, 30) AS d(day_offset)
ON CONFLICT DO NOTHING;

-- 更新正常组数据，关联控制组数据
UPDATE "conversionEffectDetail" n
SET 
  control_group_users = c.sent_users,
  control_group_converted_users = c.converted_users,
  control_group_user_conversion_rate = c.user_conversion_rate,
  control_group_order_conversion_rate = c.order_conversion_rate,
  control_group_avg_order_value = c.avg_order_value,
  control_group_roi = c.roi,
  lift_rate = CASE 
    WHEN c.user_conversion_rate > 0 THEN 
      ROUND(((n.user_conversion_rate - c.user_conversion_rate) / c.user_conversion_rate * 100)::DECIMAL, 2)
    ELSE 0 
  END
FROM "conversionEffectDetail" c
WHERE n.strategy_id = c.strategy_id
  AND n.stat_date = c.stat_date
  AND n.channel = c.channel
  AND n.group_type = 'normal'
  AND c.group_type = 'control';

-- 查询验证
SELECT 
  '正常组数据' AS description, 
  COUNT(*) AS count,
  AVG(lift_rate) AS avg_lift_rate
FROM "conversionEffectKpi"
WHERE group_type = 'normal'
UNION ALL
SELECT 
  '控制组数据', 
  COUNT(*),
  0
FROM "conversionEffectKpi"
WHERE group_type = 'control';

