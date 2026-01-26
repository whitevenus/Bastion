# -*- coding: utf-8 -*-
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from lib.db.pg_orm import postgres_utils
from models.view.conversion_effect_view import (
    ConversionKpiDataView,
    ConversionTableDataView,
    StrategyDetailView,
    ChannelOptionView,
)
from models.response import RespData
from loguru import logger
from lib.utils.date_util import DateUtils


class ConversionEffectService:
    """转化效果看板服务类"""
    
    def __init__(self):
        self.conn = postgres_utils
    
    def get_kpi_data(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        channel: Optional[str] = None,
        include_control_group: bool = False
    ) -> Dict[str, Any]:
        """
        获取KPI数据
        
        Args:
            start_date: 开始日期，格式: YYYY-MM-DD，默认: 7天前
            end_date: 结束日期，格式: YYYY-MM-DD，默认: 今天
            channel: 渠道筛选: sms, app_push, wechat, wecom, email，不传表示全部
        
        Returns:
            ConversionKpiDataView 字典
        """
        resp = RespData()
        
        try:
            # 处理默认日期
            if not end_date:
                end_date = DateUtils.new_date().strftime('%Y-%m-%d')
            if not start_date:
                start_date = (DateUtils.new_date() - timedelta(days=7)).strftime('%Y-%m-%d')
            
            # 计算上期日期范围（环比，往前推相同天数）
            start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
            end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
            days_diff = (end_date_obj - start_date_obj).days + 1
            
            prev_start_date = (start_date_obj - timedelta(days=days_diff)).strftime('%Y-%m-%d')
            prev_end_date = (start_date_obj - timedelta(days=1)).strftime('%Y-%m-%d')
            
            # 构建SQL查询
            sql = """
                WITH current_period AS (
                    SELECT 
                        COALESCE(SUM(sent_users), 0) AS sent_users,
                        COALESCE(SUM(converted_users), 0) AS converted_users,
                        CASE 
                            WHEN SUM(sent_users) > 0 THEN 
                                ROUND(SUM(converted_users)::DECIMAL / SUM(sent_users) * 100, 2)
                            ELSE 0 
                        END AS user_conversion_rate,
                        COALESCE(AVG(order_conversion_rate), 0) AS order_conversion_rate,
                        COALESCE(AVG(avg_order_value), 0) AS avg_order_value,
                        COALESCE(AVG(roi), 0) AS roi,
                        COALESCE(AVG(sms_roi), 0) AS sms_roi
                    FROM "conversionEffectKpi"
                    WHERE stat_date BETWEEN CAST(:start_date AS DATE) AND CAST(:end_date AS DATE)
                        AND group_type = 'normal'
            """
            
            # 添加渠道筛选条件
            if channel:
                sql += "                        AND channel = :channel\n"
            
            sql += """                ),
                control_group_data AS (
                    SELECT 
                        COALESCE(SUM(sent_users), 0) AS control_group_users,
                        COALESCE(SUM(converted_users), 0) AS control_group_converted_users,
                        CASE 
                            WHEN SUM(sent_users) > 0 THEN 
                                ROUND(SUM(converted_users)::DECIMAL / SUM(sent_users) * 100, 2)
                            ELSE 0 
                        END AS control_group_user_conversion_rate,
                        COALESCE(AVG(order_conversion_rate), 0) AS control_group_order_conversion_rate,
                        COALESCE(AVG(avg_order_value), 0) AS control_group_avg_order_value,
                        COALESCE(AVG(roi), 0) AS control_group_roi
                    FROM "conversionEffectKpi"
                    WHERE stat_date BETWEEN CAST(:start_date AS DATE) AND CAST(:end_date AS DATE)
                        AND group_type = 'control'
            """
            
            # 添加渠道筛选条件
            if channel:
                sql += "                        AND channel = :channel\n"
            
            sql += """                ),
                previous_period AS (
                    SELECT 
                        COALESCE(SUM(sent_users), 0) AS sent_users,
                        COALESCE(SUM(converted_users), 0) AS converted_users,
                        CASE 
                            WHEN SUM(sent_users) > 0 THEN 
                                ROUND(SUM(converted_users)::DECIMAL / SUM(sent_users) * 100, 2)
                            ELSE 0 
                        END AS user_conversion_rate,
                        COALESCE(AVG(order_conversion_rate), 0) AS order_conversion_rate,
                        COALESCE(AVG(avg_order_value), 0) AS avg_order_value,
                        COALESCE(AVG(roi), 0) AS roi,
                        COALESCE(AVG(sms_roi), 0) AS sms_roi
                    FROM "conversionEffectKpi"
                    WHERE stat_date BETWEEN CAST(:prev_start_date AS DATE) AND CAST(:prev_end_date AS DATE)
                        AND group_type = 'normal'
            """
            
            # 添加渠道筛选条件
            if channel:
                sql += "                        AND channel = :channel\n"
            
            # 构建 SELECT 字段
            sql += """                )
                SELECT 
                    cp.sent_users AS sent_users,
                    CASE 
                        WHEN pp.sent_users > 0 THEN 
                            ROUND((cp.sent_users - pp.sent_users)::DECIMAL / pp.sent_users * 100, 2)
                        ELSE 0 
                    END AS sent_users_change,
                    cp.converted_users AS converted_users,
                    CASE 
                        WHEN pp.converted_users > 0 THEN 
                            ROUND((cp.converted_users - pp.converted_users)::DECIMAL / pp.converted_users * 100, 2)
                        ELSE 0 
                    END AS converted_users_change,
                    cp.user_conversion_rate AS user_conversion_rate,
                    CASE 
                        WHEN pp.user_conversion_rate > 0 THEN 
                            ROUND((cp.user_conversion_rate - pp.user_conversion_rate)::DECIMAL / pp.user_conversion_rate * 100, 2)
                        ELSE 0 
                    END AS user_conversion_rate_change,
                    cp.order_conversion_rate AS order_conversion_rate,
                    CASE 
                        WHEN pp.order_conversion_rate > 0 THEN 
                            ROUND((cp.order_conversion_rate - pp.order_conversion_rate)::DECIMAL / pp.order_conversion_rate * 100, 2)
                        ELSE 0 
                    END AS order_conversion_rate_change,
                    cp.avg_order_value AS avg_order_value,
                    CASE 
                        WHEN pp.avg_order_value > 0 THEN 
                            ROUND((cp.avg_order_value - pp.avg_order_value)::DECIMAL / pp.avg_order_value * 100, 2)
                        ELSE 0 
                    END AS avg_order_value_change,
                    cp.roi AS roi,
                    CASE 
                        WHEN pp.roi > 0 THEN 
                            ROUND((cp.roi - pp.roi)::DECIMAL / pp.roi * 100, 2)
                        ELSE 0 
                    END AS roi_change,
                    cp.sms_roi AS sms_roi,
                    CASE 
                        WHEN pp.sms_roi > 0 THEN 
                            ROUND((cp.sms_roi - pp.sms_roi)::DECIMAL / pp.sms_roi * 100, 2)
                        ELSE 0 
                    END AS sms_roi_change
            """
            
            # 如果包含控制组数据，添加控制组字段
            if include_control_group:
                sql += """,
                    cg.control_group_users,
                    cg.control_group_converted_users,
                    cg.control_group_user_conversion_rate,
                    cg.control_group_order_conversion_rate,
                    cg.control_group_avg_order_value,
                    cg.control_group_roi,
                    CASE 
                        WHEN cg.control_group_user_conversion_rate > 0 THEN
                            ROUND((cp.user_conversion_rate - cg.control_group_user_conversion_rate)::DECIMAL 
                                  / cg.control_group_user_conversion_rate * 100, 2)
                        ELSE 0
                    END AS lift_rate
                FROM current_period cp, previous_period pp
                LEFT JOIN control_group_data cg ON 1=1
                """
            else:
                sql += """
                FROM current_period cp, previous_period pp
                """
            
            params = {
                'start_date': start_date,
                'end_date': end_date,
                'prev_start_date': prev_start_date,
                'prev_end_date': prev_end_date
            }
            
            if channel:
                params['channel'] = channel
            
            result = self.conn.execute_raw(sql, params)
            row = result.fetchone()
            
            if row:
                # 格式化数值，保留2位小数
                def round_float(value, decimals=2):
                    """格式化浮点数，保留指定小数位"""
                    if value is None:
                        return 0.0
                    return round(float(value), decimals)
                
                # 根据是否包含控制组数据，构建不同的视图对象
                if include_control_group and len(row) > 14:
                    kpi_data = ConversionKpiDataView(
                        sentUsers=int(row[0]) if row[0] else 0,
                        sentUsersChange=round_float(row[1], 2),
                        convertedUsers=int(row[2]) if row[2] else 0,
                        convertedUsersChange=round_float(row[3], 2),
                        userConversionRate=round_float(row[4], 2),
                        userConversionRateChange=round_float(row[5], 2),
                        orderConversionRate=round_float(row[6], 2),
                        orderConversionRateChange=round_float(row[7], 2),
                        avgOrderValue=round_float(row[8], 2),
                        avgOrderValueChange=round_float(row[9], 2),
                        roi=round_float(row[10], 2),
                        roiChange=round_float(row[11], 2),
                        smsRoi=round_float(row[12], 2),
                        smsRoiChange=round_float(row[13], 2),
                        controlGroupUsers=int(row[14]) if row[14] else None,
                        controlGroupConvertedUsers=int(row[15]) if row[15] else None,
                        controlGroupUserConversionRate=round_float(row[16], 2) if row[16] else None,
                        controlGroupOrderConversionRate=round_float(row[17], 2) if row[17] else None,
                        controlGroupAvgOrderValue=round_float(row[18], 2) if row[18] else None,
                        controlGroupRoi=round_float(row[19], 2) if row[19] else None,
                        liftRate=round_float(row[20], 2) if len(row) > 20 and row[20] else None
                    )
                else:
                    kpi_data = ConversionKpiDataView(
                        sentUsers=int(row[0]) if row[0] else 0,
                        sentUsersChange=round_float(row[1], 2),
                        convertedUsers=int(row[2]) if row[2] else 0,
                        convertedUsersChange=round_float(row[3], 2),
                        userConversionRate=round_float(row[4], 2),
                        userConversionRateChange=round_float(row[5], 2),
                        orderConversionRate=round_float(row[6], 2),
                        orderConversionRateChange=round_float(row[7], 2),
                        avgOrderValue=round_float(row[8], 2),
                        avgOrderValueChange=round_float(row[9], 2),
                        roi=round_float(row[10], 2),
                        roiChange=round_float(row[11], 2),
                        smsRoi=round_float(row[12], 2),
                        smsRoiChange=round_float(row[13], 2)
                    )
                return resp.success(kpi_data.dict())
            else:
                # 如果没有数据，返回默认值
                kpi_data = ConversionKpiDataView()
                return resp.success(kpi_data.dict())
                
        except Exception as e:
            logger.error(f"获取KPI数据失败: {str(e)}")
            return resp.fail999(f"获取KPI数据失败: {str(e)}")
    
    def get_table_data(
        self,
        current: int = 1,
        page_size: int = 10,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        channel: Optional[str] = None,
        search_keyword: Optional[str] = None,
        view_mode: Optional[str] = None,
        include_control_group: bool = False
    ) -> Dict[str, Any]:
        """
        获取表格数据
        
        Args:
            current: 当前页码，默认: 1
            page_size: 每页数量，默认: 10
            start_date: 开始日期，格式: YYYY-MM-DD
            end_date: 结束日期，格式: YYYY-MM-DD
            channel: 渠道筛选
            search_keyword: 策略名称搜索关键词
            view_mode: 视图模式: all(全部), 7days(最近7天), range(按范围)
        
        Returns:
            ConversionTableDataView 字典
        """
        resp = RespData()
        
        try:
            # 根据 viewMode 确定日期范围
            if view_mode == '7days':
                end_date = DateUtils.new_date().strftime('%Y-%m-%d')
                start_date = (DateUtils.new_date() - timedelta(days=7)).strftime('%Y-%m-%d')
            elif view_mode == 'range':
                if not start_date or not end_date:
                    # 如果范围模式但没有提供日期，默认最近7天
                    end_date = DateUtils.new_date().strftime('%Y-%m-%d')
                    start_date = (DateUtils.new_date() - timedelta(days=7)).strftime('%Y-%m-%d')
            elif view_mode == 'all' or view_mode is None:
                # 全部模式，不限制日期，使用很早的日期和当前日期
                start_date = '1970-01-01'
                end_date = DateUtils.new_date().strftime('%Y-%m-%d')
            
            # 确保日期不为空
            if not start_date:
                start_date = '1970-01-01'
            if not end_date:
                end_date = DateUtils.new_date().strftime('%Y-%m-%d')
            
            # 处理搜索关键词，空字符串转为 None
            if search_keyword and search_keyword.strip() == '':
                search_keyword = None
            
            # 构建数据查询SQL
            data_sql = """
                WITH filtered_data AS (
                    SELECT 
                        d.strategy_id,
                        d.strategy_name,
                        d.channel,
                        SUM(d.sent_users) AS sent_users,
                        SUM(d.converted_users) AS converted_users,
                        CASE 
                            WHEN SUM(d.sent_users) > 0 THEN 
                                ROUND(SUM(d.converted_users)::DECIMAL / SUM(d.sent_users) * 100, 2)
                            ELSE 0 
                        END AS user_conversion_rate,
                        COALESCE(AVG(d.order_conversion_rate), 0) AS order_conversion_rate,
                        COALESCE(AVG(d.avg_order_value), 0) AS avg_order_value,
                        COALESCE(AVG(d.roi), 0) AS roi,
                        COALESCE(AVG(d.sms_roi), 0) AS sms_roi,
                        (
                            SELECT 
                                CASE 
                                    WHEN SUM(sent_users) > 0 THEN 
                                        ROUND(SUM(converted_users)::DECIMAL / SUM(sent_users) * 100, 2)
                                    ELSE 0 
                                END
                            FROM "conversionEffectDetail"
                            WHERE strategy_id = d.strategy_id
                                AND stat_date >= CURRENT_DATE - INTERVAL '7 days'
                        ) AS last_7days_conversion_rate
                    FROM "conversionEffectDetail" d
                    WHERE d.stat_date >= CAST(:start_date AS DATE)
                        AND d.stat_date <= CAST(:end_date AS DATE)
                        AND d.group_type = 'normal'
            """
            
            # 添加渠道筛选条件
            if channel:
                data_sql += "                        AND d.channel = :channel\n"
            
            # 添加搜索关键词条件
            if search_keyword:
                data_sql += "                        AND d.strategy_name LIKE :search_keyword_pattern\n"
            
            # 如果需要控制组数据，添加控制组汇总
            if include_control_group:
                data_sql += """                    GROUP BY d.strategy_id, d.strategy_name, d.channel
                ),
                control_group_summary AS (
                    SELECT 
                        strategy_id,
                        channel,
                        AVG(control_group_user_conversion_rate) AS control_group_user_conversion_rate,
                        AVG(lift_rate) AS lift_rate
                    FROM "conversionEffectDetail"
                    WHERE stat_date >= CAST(:start_date AS DATE)
                        AND stat_date <= CAST(:end_date AS DATE)
                        AND group_type = 'normal'
                """
                
                if channel:
                    data_sql += "                        AND channel = :channel\n"
                
                if search_keyword:
                    data_sql += "                        AND strategy_name LIKE :search_keyword_pattern\n"
                
                data_sql += """                    GROUP BY strategy_id, channel
                )
                SELECT 
                    fd.strategy_name AS "strategyName",
                    fd.channel,
                    fd.sent_users AS "sentUsers",
                    fd.converted_users AS "convertedUsers",
                    fd.user_conversion_rate AS "userConversionRate",
                    fd.order_conversion_rate AS "orderConversionRate",
                    fd.avg_order_value AS "avgOrderValue",
                    fd.roi,
                    fd.sms_roi AS "smsRoi",
                    fd.last_7days_conversion_rate AS "last7DaysConversionRate",
                    cgs.control_group_user_conversion_rate AS "controlGroupUserConversionRate",
                    cgs.lift_rate AS "liftRate"
                FROM filtered_data fd
                LEFT JOIN control_group_summary cgs ON 
                    fd.strategy_id = cgs.strategy_id AND fd.channel = cgs.channel
                ORDER BY fd.sent_users DESC
                LIMIT :page_size OFFSET :offset
            """
            else:
                data_sql += """                    GROUP BY d.strategy_id, d.strategy_name, d.channel
                )
                SELECT 
                    strategy_name AS "strategyName",
                    channel,
                    sent_users AS "sentUsers",
                    converted_users AS "convertedUsers",
                    user_conversion_rate AS "userConversionRate",
                    order_conversion_rate AS "orderConversionRate",
                    avg_order_value AS "avgOrderValue",
                    roi,
                    sms_roi AS "smsRoi",
                    last_7days_conversion_rate AS "last7DaysConversionRate"
                FROM filtered_data
                ORDER BY sent_users DESC
                LIMIT :page_size OFFSET :offset
            """
            
            # 构建总数查询SQL
            count_sql = """
                SELECT COUNT(DISTINCT strategy_id) AS total
                FROM "conversionEffectDetail" d
                WHERE d.stat_date >= CAST(:start_date AS DATE)
                    AND d.stat_date <= CAST(:end_date AS DATE)
                    AND d.group_type = 'normal'
            """
            
            # 添加渠道筛选条件
            if channel:
                count_sql += "                    AND d.channel = :channel\n"
            
            # 添加搜索关键词条件
            if search_keyword:
                count_sql += "                    AND d.strategy_name LIKE :search_keyword_pattern\n"
            
            # 构建参数
            params = {
                'start_date': start_date,
                'end_date': end_date,
                'page_size': page_size,
                'offset': (current - 1) * page_size
            }
            
            if channel:
                params['channel'] = channel
            
            if search_keyword:
                params['search_keyword_pattern'] = f'%{search_keyword}%'
            
            # 查询数据
            data_result = self.conn.execute_raw(data_sql, params)
            rows = data_result.fetchall()
            
            # 查询总数
            count_result = self.conn.execute_raw(count_sql, params)
            total_row = count_result.fetchone()
            total = int(total_row[0]) if total_row and total_row[0] else 0
            
            # 构建返回数据
            def round_float(value, decimals=2):
                """格式化浮点数，保留指定小数位"""
                if value is None:
                    return 0.0
                return round(float(value), decimals)
            
            strategy_list = []
            for row in rows:
                if include_control_group and len(row) > 10:
                    strategy_detail = StrategyDetailView(
                        strategyName=row[0] if row[0] else '',
                        channel=row[1] if row[1] else '',
                        sentUsers=int(row[2]) if row[2] else 0,
                        convertedUsers=int(row[3]) if row[3] else 0,
                        userConversionRate=round_float(row[4], 2),
                        orderConversionRate=round_float(row[5], 2),
                        avgOrderValue=round_float(row[6], 2),
                        roi=round_float(row[7], 2),
                        smsRoi=round_float(row[8], 2),
                        last7DaysConversionRate=round_float(row[9], 2),
                        controlGroupUserConversionRate=round_float(row[10], 2) if row[10] else None,
                        liftRate=round_float(row[11], 2) if len(row) > 11 and row[11] else None
                    )
                else:
                    strategy_detail = StrategyDetailView(
                        strategyName=row[0] if row[0] else '',
                        channel=row[1] if row[1] else '',
                        sentUsers=int(row[2]) if row[2] else 0,
                        convertedUsers=int(row[3]) if row[3] else 0,
                        userConversionRate=round_float(row[4], 2),
                        orderConversionRate=round_float(row[5], 2),
                        avgOrderValue=round_float(row[6], 2),
                        roi=round_float(row[7], 2),
                        smsRoi=round_float(row[8], 2),
                        last7DaysConversionRate=round_float(row[9], 2)
                    )
                strategy_list.append(strategy_detail.dict())
            
            table_data = ConversionTableDataView(
                list=strategy_list,
                total=total
            )
            
            return resp.success(table_data.dict())
            
        except Exception as e:
            logger.error(f"获取表格数据失败: {str(e)}")
            return resp.fail999(f"获取表格数据失败: {str(e)}")
    
    def get_channel_options(self) -> Dict[str, Any]:
        """
        获取渠道选项
        
        Returns:
            渠道选项列表
        """
        resp = RespData()
        
        try:
            channel_options = [
                ChannelOptionView(label="短信", value="sms"),
                ChannelOptionView(label="APP推送", value="app_push"),
                ChannelOptionView(label="微信", value="wechat"),
                ChannelOptionView(label="企微", value="wecom"),
                ChannelOptionView(label="邮件", value="email")
            ]
            
            options_list = [option.dict() for option in channel_options]
            return resp.success(options_list)
            
        except Exception as e:
            logger.error(f"获取渠道选项失败: {str(e)}")
            return resp.fail999(f"获取渠道选项失败: {str(e)}")
    
    def sync_kpi_from_detail(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        从 conversionEffectDetail 聚合数据并同步到 conversionEffectKpi
        
        Args:
            start_date: 开始日期，格式: YYYY-MM-DD，不传则同步所有数据
            end_date: 结束日期，格式: YYYY-MM-DD，不传则同步所有数据
        
        Returns:
            同步结果
        """
        resp = RespData()
        
        try:
            # 构建日期条件
            date_condition = ""
            params = {}
            if start_date and end_date:
                date_condition = "WHERE d.stat_date BETWEEN :start_date AND :end_date"
                params['start_date'] = start_date
                params['end_date'] = end_date
            elif start_date:
                date_condition = "WHERE d.stat_date >= :start_date"
                params['start_date'] = start_date
            elif end_date:
                date_condition = "WHERE d.stat_date <= :end_date"
                params['end_date'] = end_date
            
            # 构建SQL：按日期、渠道和组类型聚合数据
            sql = f"""
                WITH aggregated_data AS (
                    SELECT 
                        d.stat_date,
                        d.channel,
                        d.group_type,
                        SUM(d.sent_users) AS sent_users,
                        SUM(d.converted_users) AS converted_users,
                        CASE 
                            WHEN SUM(d.sent_users) > 0 THEN 
                                ROUND(SUM(d.converted_users)::DECIMAL / SUM(d.sent_users) * 100, 4)
                            ELSE 0 
                        END AS user_conversion_rate,
                        COALESCE(AVG(d.order_conversion_rate), 0) AS order_conversion_rate,
                        COALESCE(AVG(d.avg_order_value), 0) AS avg_order_value,
                        COALESCE(AVG(d.roi), 0) AS roi,
                        COALESCE(AVG(d.sms_roi), 0) AS sms_roi
                    FROM "conversionEffectDetail" d
                    {date_condition}
                    GROUP BY d.stat_date, d.channel, d.group_type
                ),
                all_channels_data AS (
                    SELECT 
                        d.stat_date,
                        NULL AS channel,
                        d.group_type,
                        SUM(d.sent_users) AS sent_users,
                        SUM(d.converted_users) AS converted_users,
                        CASE 
                            WHEN SUM(d.sent_users) > 0 THEN 
                                ROUND(SUM(d.converted_users)::DECIMAL / SUM(d.sent_users) * 100, 4)
                            ELSE 0 
                        END AS user_conversion_rate,
                        COALESCE(AVG(d.order_conversion_rate), 0) AS order_conversion_rate,
                        COALESCE(AVG(d.avg_order_value), 0) AS avg_order_value,
                        COALESCE(AVG(d.roi), 0) AS roi,
                        COALESCE(AVG(d.sms_roi), 0) AS sms_roi
                    FROM "conversionEffectDetail" d
                    {date_condition}
                    GROUP BY d.stat_date, d.group_type
                ),
                combined_data AS (
                    SELECT * FROM aggregated_data
                    UNION ALL
                    SELECT * FROM all_channels_data
                ),
                normal_group_data AS (
                    SELECT * FROM combined_data WHERE group_type = 'normal'
                ),
                control_group_data AS (
                    SELECT * FROM combined_data WHERE group_type = 'control'
                ),
                merged_data AS (
                    SELECT 
                        n.stat_date,
                        n.channel,
                        n.group_type,
                        n.sent_users,
                        n.converted_users,
                        n.user_conversion_rate,
                        n.order_conversion_rate,
                        n.avg_order_value,
                        n.roi,
                        n.sms_roi,
                        c.sent_users AS control_group_users,
                        c.converted_users AS control_group_converted_users,
                        c.user_conversion_rate AS control_group_user_conversion_rate,
                        c.order_conversion_rate AS control_group_order_conversion_rate,
                        c.avg_order_value AS control_group_avg_order_value,
                        c.roi AS control_group_roi,
                        CASE 
                            WHEN c.user_conversion_rate > 0 THEN
                                ROUND((n.user_conversion_rate - c.user_conversion_rate)::DECIMAL 
                                      / c.user_conversion_rate * 100, 4)
                            ELSE 0
                        END AS lift_rate
                    FROM normal_group_data n
                    LEFT JOIN control_group_data c ON 
                        n.stat_date = c.stat_date 
                        AND (n.channel = c.channel OR (n.channel IS NULL AND c.channel IS NULL))
                ),
                control_only_data AS (
                    SELECT 
                        stat_date,
                        channel,
                        group_type,
                        sent_users,
                        converted_users,
                        user_conversion_rate,
                        order_conversion_rate,
                        avg_order_value,
                        roi,
                        sms_roi,
                        sent_users AS control_group_users,
                        converted_users AS control_group_converted_users,
                        user_conversion_rate AS control_group_user_conversion_rate,
                        order_conversion_rate AS control_group_order_conversion_rate,
                        avg_order_value AS control_group_avg_order_value,
                        roi AS control_group_roi,
                        0 AS lift_rate
                    FROM control_group_data
                    WHERE NOT EXISTS (
                        SELECT 1 FROM normal_group_data n 
                        WHERE n.stat_date = control_group_data.stat_date 
                        AND (n.channel = control_group_data.channel OR (n.channel IS NULL AND control_group_data.channel IS NULL))
                    )
                ),
                final_data AS (
                    SELECT * FROM merged_data
                    UNION ALL
                    SELECT * FROM control_only_data
                )
                INSERT INTO "conversionEffectKpi" (
                    stat_date,
                    channel,
                    group_type,
                    sent_users,
                    converted_users,
                    user_conversion_rate,
                    order_conversion_rate,
                    avg_order_value,
                    roi,
                    sms_roi,
                    control_group_users,
                    control_group_converted_users,
                    control_group_user_conversion_rate,
                    control_group_order_conversion_rate,
                    control_group_avg_order_value,
                    control_group_roi,
                    lift_rate,
                    updated_at
                )
                SELECT 
                    stat_date,
                    channel,
                    group_type,
                    sent_users,
                    converted_users,
                    user_conversion_rate,
                    order_conversion_rate,
                    avg_order_value,
                    roi,
                    sms_roi,
                    control_group_users,
                    control_group_converted_users,
                    control_group_user_conversion_rate,
                    control_group_order_conversion_rate,
                    control_group_avg_order_value,
                    control_group_roi,
                    lift_rate,
                    CURRENT_TIMESTAMP
                FROM final_data
                ON CONFLICT (stat_date, channel, group_type) 
                DO UPDATE SET
                    sent_users = EXCLUDED.sent_users,
                    converted_users = EXCLUDED.converted_users,
                    user_conversion_rate = EXCLUDED.user_conversion_rate,
                    order_conversion_rate = EXCLUDED.order_conversion_rate,
                    avg_order_value = EXCLUDED.avg_order_value,
                    roi = EXCLUDED.roi,
                    sms_roi = EXCLUDED.sms_roi,
                    control_group_users = EXCLUDED.control_group_users,
                    control_group_converted_users = EXCLUDED.control_group_converted_users,
                    control_group_user_conversion_rate = EXCLUDED.control_group_user_conversion_rate,
                    control_group_order_conversion_rate = EXCLUDED.control_group_order_conversion_rate,
                    control_group_avg_order_value = EXCLUDED.control_group_avg_order_value,
                    control_group_roi = EXCLUDED.control_group_roi,
                    lift_rate = EXCLUDED.lift_rate,
                    updated_at = CURRENT_TIMESTAMP
            """
            
            # 执行SQL
            result = self.conn.execute_raw(sql, params)
            
            # 获取影响的行数
            rowcount = result.rowcount if hasattr(result, 'rowcount') else 0
            
            logger.info(f"成功同步 {rowcount} 条KPI数据到 conversionEffectKpi 表")
            
            return resp.success({
                "message": "同步成功",
                "rowcount": rowcount,
                "start_date": start_date,
                "end_date": end_date
            })
            
        except Exception as e:
            logger.error(f"同步KPI数据失败: {str(e)}")
            return resp.fail999(f"同步KPI数据失败: {str(e)}")

