from datetime import datetime
import pytz
# from lib.db.sqlserver_orm import sqlserver_utils
from lib.db.pg_orm import postgres_utils
from models.entity.user_entity import UserEntity
from lib.config import ck_tag_tbl, ck_db
from models.view.strategy_view import StrategyListView,StrategyActionView
from models.entity.strategy.strategy_entity import StrategyEntity
from models.entity.strategy.strategy_ext_entity  import StrategyExtEntity
from models.entity.strategy.strategy_action_entity import StrategyActionEntity
from models.entity.strategy.strategy_action_del_entity import StrategyActionDelEntity
from models.entity.strategy.channel_entity import ChannelEntity
from models.entity.user_segment import UserSegmentEntity
from lib.constants import SegmentCalcType, SegmentIsDelete
from models.response import RespData
from models.input.strategy_input import StrategyInput,StrategyActionInput
from lib.db.clickhouse_orm import ClickHouseORM
from lib.utils.id_util import IDUtils
from services.content_service import ContentService
from services.audience_service import audienceService
from loguru import logger
from lib.utils.date_util import DateUtils
from services.schedule_service import ScheduleService
from models.entity.strategy.strategy_ext_ck import StrategyExtCKRow
from sqlalchemy import cast, String
from sqlalchemy.orm.exc import NoResultFound
from typing import List, Dict

from decimal import Decimal
import json
import pandas as pd
from io import BytesIO



class StrategyService:
    _INT_DEFAULT_COLUMNS = {
        "InsertIntoAvoidTable", "ExcludeFromAvoidTable",
        "IfApp", "IfSms", "IfRgm", "IfWx", "IfEmail",
        "if_miniprogram", "OnlyPushGroup", "DeduplicateWithOtherStrategy",
        "PriorityRank", "StrategyTrackingPeriod",
        "DailySmsLimit", "ItemRecall"
    }
     
    def __init__(self, update_time_window=5):
        # self.conn = sqlserver_utils
        self.conn=postgres_utils
        self.contentService= ContentService()
        self.scheduleService = ScheduleService()
        self.ck_db = ClickHouseORM()
        self.audience= audienceService()
        self.ck_tag_tbl = ck_tag_tbl
        self.update_time_window = update_time_window

    def get_strategy_list(self,tenantId, tab_name=None, strategy_id=None, strategy_name=None, cur_page=1, page_size=10):
       
        resp = RespData()
        now_date = DateUtils.new_datetime()
        utc_timezone = pytz.timezone('UTC')
        
        # add condition for sql
        filters = [StrategyEntity.IsDelete == 0, StrategyEntity.TenantId == tenantId]

        if strategy_id:
            filters.append(cast(StrategyEntity.StrategyId, String).like("%" + str(strategy_id) + "%")) 
        if strategy_name:
            filters.append(StrategyEntity.StrategyName.like("%" + strategy_name + "%"))

        if tab_name == 'run':
            filters.extend([
                StrategyEntity.IsDelete == 0,
                StrategyEntity.Status==1,
                StrategyEntity.StartDateUTC <= now_date,
                StrategyEntity.EndDateUTC >= now_date
            ])
        elif tab_name == 'wait':
            filters.extend([
                StrategyEntity.IsDelete == 0,
                StrategyEntity.Status==1,
                StrategyEntity.StartDateUTC > now_date
            ])
        elif tab_name == 'over':
            filters.extend([
                StrategyEntity.IsDelete == 0,
                StrategyEntity.Status==1,
                StrategyEntity.EndDateUTC < now_date
            ])
        elif tab_name == 'stop':
            filters.extend([StrategyEntity.Status == 0,
                            StrategyEntity.IsDelete == 0,
                            StrategyEntity.StartDateUTC < now_date,
                            StrategyEntity.EndDateUTC > now_date
                            ])
        
        # execute query data for batch
        total = self.conn.count(StrategyEntity, filters)
        
        strategy_main_list = self.conn.filter_paged(StrategyEntity, cur_page, page_size, StrategyEntity.CreatedAt.desc(), filters)
  
        # 如果没有数据，直接返回
        if not strategy_main_list:
            resp = resp.pagination([], cur_page, page_size, total)
            return resp
        
        # 优化：批量查询所有相关数据，避免N+1查询问题
        # 1. 收集所有需要的ID（去重）
        strategy_ids = list(set([main.StrategyId for main in strategy_main_list]))
        segment_ids = list(set([main.SegmentId for main in strategy_main_list if main.SegmentId]))
        
        # 2. 批量查询 StrategyExtEntity
        ext_entities = {}
        if strategy_ids:
            try:
                ext_list = self.conn.filter(StrategyExtEntity, [StrategyExtEntity.StrategyId.in_(strategy_ids)])
                ext_entities = {ext.StrategyId: ext for ext in ext_list}
            except Exception as e:
                logger.warning(f"批量查询StrategyExtEntity失败: {str(e)}")
        
        # 3. 批量查询 StrategyActionEntity
        action_entities_map = {}
        if strategy_ids:
            try:
                action_list = self.conn.filter(
                    StrategyActionEntity, 
                    [StrategyActionEntity.StrategyId.in_(strategy_ids)],
                    StrategyActionEntity.CreatedAt.desc()
                )
                # 按StrategyId分组
                for action in action_list:
                    if action.StrategyId not in action_entities_map:
                        action_entities_map[action.StrategyId] = []
                    action_entities_map[action.StrategyId].append(action)
            except Exception as e:
                logger.warning(f"批量查询StrategyActionEntity失败: {str(e)}")
        
        # 4. 批量查询 UserSegmentEntity
        segment_entities = {}
        if segment_ids:
            try:
                segment_list = self.conn.filter(UserSegmentEntity, [UserSegmentEntity.SegmentId.in_(segment_ids)])
                segment_entities = {seg.SegmentId: seg for seg in segment_list}
            except Exception as e:
                logger.warning(f"批量查询UserSegmentEntity失败: {str(e)}")
        
        # 5. 构建策略的 BindEnterpriseWeChatId 映射（从主表数据中获取）
        strategy_bind_wechat_map = {}
        for main in strategy_main_list:
            if main.BindEnterpriseWeChatId:
                strategy_bind_wechat_map[main.StrategyId] = main.BindEnterpriseWeChatId
        
        # 6. 组装数据
        strategyList = []
        for main in strategy_main_list:
            # 从批量查询的结果中获取数据
            extEnt = ext_entities.get(main.StrategyId)
            strategy_action_list = action_entities_map.get(main.StrategyId, [])
            segment = segment_entities.get(main.SegmentId)
            
            # 如果segment不存在，跳过
            if not segment:
                logger.warning(f"Segment not found for StrategyId={main.StrategyId}, SegmentId={main.SegmentId}")
                continue
            
            # 移除冗余的详细日志，只在DEBUG级别记录
            logger.debug(f"Processing strategy: StrategyId={main.StrategyId}, StrategyName={main.StrategyName}")
            
            strategyListResp = StrategyListView.toViewObj(main, extEnt)
            user_count = segment.UserCount
            strategyListResp.user_total_count = user_count
            
            # 计算策略状态
            start_date = utc_timezone.localize(main.StartDateUTC)
            end_date = utc_timezone.localize(main.EndDateUTC)
            if (main.Status == 0) & (start_date <= now_date <= end_date):
                strategyListResp.strategy_status = '0'
            else:
                if start_date <= now_date <= end_date:
                    strategyListResp.strategy_status = '1'
                elif end_date < now_date:
                    strategyListResp.strategy_status = '2'
                elif start_date > now_date:
                    strategyListResp.strategy_status = '3'
            
            # 构建action列表视图
            action_list_view = StrategyActionView.toViewList(strategy_action_list, strategy_bind_wechat_map)
            strategyListResp.__setattr__("strategyActionList", action_list_view)
            strategyList.append(strategyListResp)
        
        strategyList = self.get_user_name(strategyList, tenantId)
        
        resp=resp.pagination(strategyList, cur_page, page_size, total)

        return resp

    def get_all_strategy_names_and_ids(self, tenantId):
        """
        获取所有策略的名称和ID（不分页）
        """
        filters = [StrategyEntity.IsDelete == 0, StrategyEntity.TenantId == tenantId]
        
        # 查询所有策略，只获取 StrategyId 和 StrategyName
        strategy_list = self.conn.filter(StrategyEntity, filters, StrategyEntity.CreatedAt.desc())
        
        # 构建返回数据
        result = []
        for strategy in strategy_list:
            result.append({
                "strategy_id": strategy.StrategyId,
                "strategy_name": strategy.StrategyName
            })
        
        return RespData().success(result)


    def count_segment_ck(self,where=None):
        logger.info(f'where:{where}')
        cnt = self.ck_db.count(self.ck_tag_tbl,where=where)
        return cnt

    def get_user_name(self, list_view, tenantId):
        user_rows = self.conn.filter(UserEntity, [UserEntity.TenantId == tenantId])
        user_dict = {str(row.UserId): row.UserName for row in user_rows}
        for view in list_view:
            view.created_user_name = user_dict.get(str(view.created_user_id), '')
        return list_view
    
    def _build_ck_row(self, ext: StrategyExtEntity) -> StrategyExtCKRow:
        return StrategyExtCKRow(
            StrategyId               = int(ext.StrategyId),
            Condition                = ext.Constraint or "",
            CouponId                 = ext.CouponId or "",
            InsertIntoAvoidTable     = ext.InsertIntoAvoidTable,
            ExcludeFromAvoidTable    = ext.ExcludeFromAvoidTable,
            PriorityAdjustment       = ext.PriorityAdjustment or "",
            PriorityRank             = int(ext.PriorityRank or 0),
            StrategyTrackingPeriod   = int(ext.StrategyTrackingPeriod or 0),
            ControlRate              = float(ext.ControlRate or 0),
            IfApp                    = ext.IfApp,
            IfSms                    = ext.IfSms,
            IfRgm                    = ext.IfRgm,
            IfWx                     = ext.IfWx,
            IfEmail                  = ext.IfEmail,
            if_miniprogram           = ext.IfMiniprogram,
            IfQw                     = ext.IfQw,
            OnlyPushGroup            = ext.OnlyPushGroup,
            DeduplicateWithOtherStrategy = ext.DeduplicateWithOtherStrategy,
            DailySmsLimit            = ext.DailySmsLimit,
            ItemRecall               = ext.ItemRecall,
            CreatedAt                = ext.CreatedAt,
            UpdatedAt                = datetime.now()
        )

    def _sync_strategy_ext_ck(self, strategy_id: int) -> None:
        """
        将 StrategyExtEntity 同步到 ClickHouse 表 StrategyExt。
        1. 先删旧行
        2. 再插入最新行（插入前做类型/空值清洗）
        """
        # ───────── 查询最新实体 ─────────
        ext = self.conn.get_unique(
            StrategyExtEntity, [StrategyExtEntity.StrategyId == strategy_id]
        )
        if not ext:
            logger.warning("StrategyExtEntity not found: %s", strategy_id)
            return

        # ───────── 1) DELETE 旧数据 ─────────
        self.ck_db.delete("StrategyExt", f"StrategyId = {strategy_id}")

        # ───────── 2) INSERT 新数据 ─────────
        # _build_ck_row 返回自定义行对象；to_ck_dict() → dict
        raw_dict = self._build_ck_row(ext).to_ck_dict()

        cleaned: dict[str, object] = {}
        for col, val in raw_dict.items():
            # 2-1) 把 None 变成 ClickHouse 能接受的默认值
            if val is None:
                cleaned[col] = 0 if col in self._INT_DEFAULT_COLUMNS else ""
                continue

            # 2-2) bool → 0 / 1（UInt8）
            if isinstance(val, bool):
                cleaned[col] = 1 if val else 0
            # 2-3) datetime 带 tzinfo → 去掉 tzinfo（ClickHouse DateTime64 不带 TZ）
            elif isinstance(val, datetime):
                cleaned[col] = val.replace(tzinfo=None)
            # 2-4) Decimal → float（或 str，看表字段是 Decimal 还是 String）
            elif isinstance(val, Decimal):
                cleaned[col] = float(val)
            else:
                cleaned[col] = val

        # 真正插入
        self.ck_db.insert("StrategyExt", [cleaned])

    def create_strategy(
        self,
        item: StrategyInput,
        tenant_id: int,
        user_id: int,
        StrategyTypeId:int,
    ) -> RespData:
        """新增策略"""
        now_date = DateUtils.new_to_yyyy_mm_ddhhmmss()
        # 生成新 ID
        strategy_id = IDUtils(datacenter_id=4).generate()

        # 初始化实体（主 + 扩展）
        strategy_ent = StrategyEntity(

            TenantId=tenant_id,

            CreatedUserId=user_id,
            StrategyId=strategy_id,
            CreatedAt=now_date,
            StrategyTypeId=StrategyTypeId,
        )
        strategy_ext_ent = StrategyExtEntity(
            StrategyId=strategy_id,
            CreatedAt=now_date,
        )

        # 公共字段赋值
        try:
            self._populate_entities(
                item=item,
                tenant_id=tenant_id,
                user_id=user_id,
                now_date=now_date,
                strategy_ent=strategy_ent,
                strategy_ext_ent=strategy_ext_ent,
            )
        except ValueError as e:
            # 捕获人群禁用等验证错误，返回给前端
            return RespData().fail(errorCode='500', errorMessage=str(e))

        # 入库
        self.conn.insert(strategy_ent)
        self.conn.insert(strategy_ext_ent)

        # 下游同步
        # self._safe_sync_ck(strategy_id)

        return RespData().success(strategy_id)


    
    def update_strategy(
        self,
        item: StrategyInput,
        tenant_id: int,
        user_id: int,
        strategy_id: int,
    ) -> RespData:
        """更新策略。找不到对应记录直接抛错"""
        now_date = DateUtils.new_to_yyyy_mm_ddhhmmss()

        # 查旧记录
      

        strategy_ent = self.conn.get_unique(
            StrategyEntity, [StrategyEntity.StrategyId == int(strategy_id)]
        )
        if not strategy_ent:
            raise ValueError(f"StrategyId={strategy_id} 不存在（或租户不匹配），无法更新")

       

        strategy_ext_ent = self.conn.get_unique(
            StrategyExtEntity, [StrategyExtEntity.StrategyId == int(strategy_id)]
        )

        # 公共字段赋值
        try:
            self._populate_entities(
                item=item,
                tenant_id=tenant_id,
                user_id=user_id,
                now_date=now_date,
                strategy_ent=strategy_ent,
                strategy_ext_ent=strategy_ext_ent,
            )
        except ValueError as e:
            # 捕获人群禁用等验证错误，返回给前端
            return RespData().fail(errorCode='500', errorMessage=str(e))

        # 更新库
        self.conn.update(strategy_ent)
        self.conn.update(strategy_ext_ent)

        # 下游同步
        # self._safe_sync_ck(strategy_id)

        return RespData().success(strategy_id)

    # ========= 私有工具 =========
    def _populate_entities(
        self,
        *,
        item: StrategyInput,
        tenant_id: int,
        user_id: int,
        now_date: str,
        strategy_ent: StrategyEntity,
        strategy_ext_ent: StrategyExtEntity,
    ) -> None:
        """把公共字段一次性写入两个实体"""
        # 处理周期型 ScheduleType
        schedule_type = (
            f"{item.strategy_type}-{item.repeat}"
            if item.strategy_type == "Cycle"
            else item.strategy_type
        )

        # 取 Segment 信息
        segment_entities = self.audience.get_segment_entity(tenant_id, item.segment_id)
        if not segment_entities:
            raise ValueError("SegmentEntity not found")
        segment = segment_entities[0]
        
        # 如果启用策略，需要检查人群是否启用
        if item.status == 1:  # 策略启用
            if segment.IsDelete == int(SegmentIsDelete.deleted.value):
                raise ValueError(f"无法启用策略：绑定的人群 {segment.SegmentId} ({segment.SegmentName}) 已被禁用")
        
        condition_sql = (
            segment.ConditionSql
            if segment.CalcType == SegmentCalcType.dynamics.value
            else ""
        )

        # ------- StrategyEntity -------
        strategy_ent.StrategyName = item.strategy_name
        strategy_ent.TimeZone = item.time_zone
        strategy_ent.StartDate = item.expiry_start_date
        strategy_ent.EndDate = item.expiry_end_date
        strategy_ent.TenantId = tenant_id
        strategy_ent.StrategyTypeId = item.StrategyTypeId
        strategy_ent.ReceiveMode = item.ReceiveMode

        strategy_ent.UpdatedAt = now_date
        strategy_ent.UpdatedUserId = user_id
        strategy_ent.Status = item.status
        strategy_ent.SegmentId = int(item.segment_id)
        strategy_ent.ScheduleType = schedule_type
        # ScheduleValue 存储为字符串格式的列表 "[0,1,2,3,4]"，而不是字典格式 "{0,1,2,3,4}"
        if isinstance(item.schedule_value, list):
            strategy_ent.ScheduleValue = json.dumps(item.schedule_value, ensure_ascii=False)
        elif isinstance(item.schedule_value, (dict, set)):
            # 如果是字典或集合，转换为列表再转为字符串
            schedule_list = list(item.schedule_value) if hasattr(item.schedule_value, '__iter__') else []
            strategy_ent.ScheduleValue = json.dumps(schedule_list, ensure_ascii=False)
        else:
            # 其他情况，尝试转换为字符串
            strategy_ent.ScheduleValue = str(item.schedule_value) if item.schedule_value else "[]"
        strategy_ent.IsDelete = 0
        strategy_ent.StartDateUTC = DateUtils.convert_timezone(
            item.expiry_start_date, item.time_zone, "UTC"
        )
        strategy_ent.EndDateUTC = DateUtils.convert_timezone(
            item.expiry_end_date, item.time_zone, "UTC"
        )

        # ------- StrategyExtEntity -------
        strategy_ext_ent.Constraint = condition_sql
        strategy_ext_ent.InsertIntoAvoidTable = item.insert_into_avoid_table
        strategy_ext_ent.ExcludeFromAvoidTable = item.exclude_from_avoid_table
        strategy_ext_ent.PriorityAdjustment = item.priority_adjustment
        strategy_ext_ent.PriorityRank =  0 if item.priority_rank in (None, "") else int(item.priority_rank)
        strategy_ext_ent.StrategyTrackingPeriod =  0 if item.strategy_tracking_period in (None, "") else int(item.strategy_tracking_period) 
        strategy_ext_ent.ControlRate = float(item.control_rate if item.control_rate else 0.0)
        strategy_ext_ent.IfApp = 0
        strategy_ext_ent.IfSms = 0
        strategy_ext_ent.IfRgm = 0
        strategy_ext_ent.IfWx = 0
        strategy_ext_ent.IfEmail = 0
        strategy_ext_ent.IfMiniprogram = 0
        strategy_ext_ent.OnlyPushGroup = 0
        strategy_ext_ent.IfQw = 0
        strategy_ext_ent.DeduplicateWithOtherStrategy = (
            item.deduplicate_with_other_strategy
        )
        strategy_ext_ent.DailySmsLimit = item.daily_sms_limit
        strategy_ext_ent.ItemRecall = item.item_recall
        strategy_ext_ent.UpdatedAt = now_date
        strategy_ext_ent.StrategyName = strategy_ent.StrategyName
        strategy_ext_ent.ReceiveMode = item.ReceiveMode



    def _safe_sync_ck(self, strategy_id: int) -> None:
        """封装 ClickHouse 同步，错误仅记录日志"""
        try:
            self._sync_strategy_ext_ck(strategy_id)
        except Exception as e:
            logger.error(f"[CK Sync] {e}")
    def to_comma_ids(self,raw) -> str:
        """
        把 coupon_id 转成逗号分隔的字符串。
        - raw 可以是 str / int  / Iterable[str|int] / None
        - 如果本来就是逗号分隔的字符串，保持原样（去掉首尾空白）
        """
        if raw is None:                          # 空值直接返回空串
            return ""

        # 已经是字符串：直接 strip，避免对字符逐个 join
        if isinstance(raw, str):
            return raw.strip()

        # 可迭代对象（list、tuple、set、pandas Series …）
        try:
            return ",".join(str(x).strip() for x in raw if str(x).strip())
        except TypeError:
            # 不是可迭代（例如单个 int），直接转成字符串
            return str(raw).strip()
    def create_strategy_action(self, item: StrategyActionInput, tenant_id, userId):
        DetailId = None
        DetailName = None
        if(item.action_type == 1 or item.action_type == 2 or item.action_type == 9):
            content = self.contentService.query_content_by_id(tenant_id, item.detail_id, item.action_type)
            DetailId = content.ContentId
            DetailName = content.ContentName

            data = {}


        elif(item.action_type == 4):
            DetailId = self.to_comma_ids(item.detail_id)
            DetailName = self.to_comma_ids(item.detail_name)
                # 将manually转换为列表形式
            coupon_list =  item.coupon_id if item.coupon_id is not None else ""
            backup_list = item.coupon_backup if item.coupon_backup is not None else []
            
            # 组装JSON对象
            data = {
                "backupList": backup_list,
                "couponList": coupon_list
            }
        elif(item.action_type == 7):
             data = {}

        else:
            DetailId = item.detail_id
            DetailName = item.detail_name
            coupon_list =  item.coupon_id if item.coupon_id is not None else ""
            backup_list = item.coupon_backup if item.coupon_backup is not None else []
            
            # 组装JSON对象
            data = {
                "backupList": backup_list,
                "couponList": coupon_list
            }
        ReissueAction = json.dumps({}, ensure_ascii=False)
        if item.action_type == 6:
            ReissueAction = json.dumps({'ReissueChannel': item.ReissueChannel, 'WeChatCopywriting': item.WeChatCopywriting, 'NoteCopywriting': item.NoteCopywriting}, ensure_ascii=False)


        channelQuery =[ChannelEntity.ActionType==item.action_type]

        channel = self.conn.get_one(ChannelEntity, channelQuery)

        # if item.action_type == '4':
        # 确保列表不为None，如果是None则转为空列表
           

         
        now_date = DateUtils.new_to_yyyy_mm_ddhhmmss()
        coupons= json.dumps(data, ensure_ascii=False)
        if item.id == 0:  # Creating new strategy action
            count = self.conn.count(StrategyActionEntity,[StrategyActionEntity.StrategyId==item.strategy_id,StrategyActionEntity.ActionType==str(item.action_type)])    
            if count >0 :
                resp = RespData().fail("500","行为创建重复")    
                return resp
            strategyActionId = IDUtils(datacenter_id=5).generate()  

            strategyActionEntity = StrategyActionEntity(
                TenantId=tenant_id,
                StrategyId=item.strategy_id,
                ActionId=strategyActionId,
                ActionType=item.action_type,
                ActionName=item.action_name,
                ContentType=item.content_type,
                Coupons =coupons,
                DetailId=DetailId,
                DetailName=DetailName,
                PushTime=item.push_time,
                CreatedUserId=userId,
                CreatedAt=now_date,
                UpdatedAt=now_date,
                UpdatedUserId=userId,
                ChannelName = channel.ChannelName,
                ReissueAction = ReissueAction,
                AccountId=item.accountId if item.accountId is not None else "",
                SendType = item.send_type if item.send_type is not None else '2',
                Status=1
            )
            saveOrUpdObj = self.conn.insert(strategyActionEntity)

            # Update StrategyExtEntity based on action_type
            self.update_strategy_ext_entity_based_on_action(item.strategy_id, item.action_type,coupons)
            
            # 当action_type 为9时，需要更新策略表中绑定企微的策略BindEnterpriseWeChatId
            if item.action_type == 9:
                self.update_bind_enterprise_wechat_id(item.strategy_id, item.BindEnterpriseWeChatId)
           
        else:  # Updating existing strategy action
            oldItem = self.conn.get_by_id(StrategyActionEntity, item.id)
            if oldItem.ActionType != str(item.action_type) :
                count = self.conn.count(StrategyActionEntity,[StrategyActionEntity.StrategyId==item.strategy_id,StrategyActionEntity.ActionType==str(item.action_type)])    
                if count >0 :
                    resp = RespData().fail("500","行为创建重复")    
                    return resp
                else:
                    oldItem.ActionType = str(item.action_type) 
                    oldItem.ActionName=channel.ChannelName
                    oldItem.ContentType=item.content_type
                    oldItem.ChannelName=channel.ChannelName

            oldItem.DetailId=DetailId
            oldItem.DetailName = DetailName
            oldItem.PushTime= item.push_time
            oldItem.Coupons= coupons
            oldItem.ReissueAction =ReissueAction
            oldItem.AccountId=item.accountId if item.accountId is not None else ""
            oldItem.SendType = item.send_type if item.send_type is not None else oldItem.SendType

            
            saveOrUpdObj = self.conn.update(oldItem)
            logger.info(f"saveOrUpdObj:{saveOrUpdObj}")

            # Update StrategyExtEntity based on action_type
            self.update_strategy_ext_entity_based_on_action(item.strategy_id, item.action_type,coupons)

            # 当action_type 为9时，需要更新策略表中绑定企微的策略BindEnterpriseWeChatId
            if item.action_type == 9:
                self.update_bind_enterprise_wechat_id(item.strategy_id, item.BindEnterpriseWeChatId)

        resp = RespData().success(200)    
        return resp

    def update_strategy_ext_entity_based_on_action(self, strategy_id, action_type,coupons):
        """
        Update StrategyExtEntity based on action type.
        This function sets the appropriate flags in StrategyExtEntity based on the action type.
        """
        # Fetch the corresponding StrategyExtEntity
        strategy_id = int(strategy_id) if strategy_id not in (None, '') else None
        actionsQuery =[StrategyExtEntity.StrategyId==strategy_id]
        strategyExtEntity = self.conn.get_unique(StrategyExtEntity, actionsQuery)

        if not strategyExtEntity:
            logger.error(f"StrategyExtEntity not found for StrategyId: {strategy_id}")
            return

       

        strategyExtEntity.CouponId = coupons
      

        # Update the StrategyExtEntity record
        strategyExtEntity.UpdatedAt = DateUtils.new_to_yyyy_mm_ddhhmmss()
        self.conn.update(strategyExtEntity)
        logger.info(f"Updated StrategyExtEntity for StrategyId: {strategy_id} with action_type {action_type}")

    def update_bind_enterprise_wechat_id(self, strategy_id, bind_enterprise_wechat_id):
        """
        更新策略表中绑定企微的策略BindEnterpriseWeChatId
        将列表转换为逗号分隔的字符串存储
        同时更新 StrategyEntity 和 StrategyExtEntity 两个表
        
        Args:
            strategy_id: 策略ID
            bind_enterprise_wechat_id: 企微ID列表或字符串
        """
        strategy_id = int(strategy_id) if strategy_id not in (None, '') else None
        
        # 将列表转换为逗号分隔的字符串
        if isinstance(bind_enterprise_wechat_id, list):
            # 明确处理空数组的情况
            if len(bind_enterprise_wechat_id) == 0:
                bind_ids_str = ""
            else:
                bind_ids_str = ','.join(str(id) for id in bind_enterprise_wechat_id if id)
        elif bind_enterprise_wechat_id:
            # 如果不是列表，直接转换为字符串
            bind_ids_str = str(bind_enterprise_wechat_id)
        else:
            # 如果为 None，设置为空字符串
            bind_ids_str = ""
        
        now_date = DateUtils.new_to_yyyy_mm_ddhhmmss()
        
        # 更新 StrategyEntity
        strategyQuery = [StrategyEntity.StrategyId == strategy_id]
        strategyEntity = self.conn.get_unique(StrategyEntity, strategyQuery)
        if strategyEntity:
            strategyEntity.BindEnterpriseWeChatId = bind_ids_str
            strategyEntity.UpdatedAt = now_date
            self.conn.update(strategyEntity)
            logger.info(f"更新 StrategyEntity 的 BindEnterpriseWeChatId: {bind_ids_str}，StrategyId: {strategy_id}")
        else:
            logger.error(f"未找到 StrategyEntity，StrategyId: {strategy_id}")
        
        # 更新 StrategyExtEntity
        actionsQuery = [StrategyExtEntity.StrategyId == strategy_id]
        strategyExtEntity = self.conn.get_unique(StrategyExtEntity, actionsQuery)
        if strategyExtEntity:
            strategyExtEntity.BindEnterpriseWeChatId = bind_ids_str
            strategyExtEntity.UpdatedAt = now_date
            self.conn.update(strategyExtEntity)
            logger.info(f"更新 StrategyExtEntity 的 BindEnterpriseWeChatId: {bind_ids_str}，StrategyId: {strategy_id}")
        else:
            logger.error(f"未找到 StrategyExtEntity，StrategyId: {strategy_id}")

    def get_all_strategy_action(self,strategyId:int,tenant_id):
      
        actionsQuery =[StrategyActionEntity.StrategyId==strategyId,StrategyActionEntity.TenantId==tenant_id]
       
        strategy_action_list = self.conn.filter(StrategyActionEntity, actionsQuery,StrategyActionEntity.CreatedAt.desc())
        
        # 查询策略表获取 BindEnterpriseWeChatId
        strategy_bind_wechat_map = {}
        if strategy_action_list:
            strategyQuery = [StrategyEntity.StrategyId == strategyId]
            strategyEntity = self.conn.get_unique(StrategyEntity, strategyQuery)
            if strategyEntity and strategyEntity.BindEnterpriseWeChatId:
                strategy_bind_wechat_map[strategyId] = strategyEntity.BindEnterpriseWeChatId
        
        action_list_view = StrategyActionView.toViewList(strategy_action_list, strategy_bind_wechat_map)
        resp = RespData().success(action_list_view)
        return resp
    
    def del_strategy_by_id(self, id: int, tenant_id, userId: int):
        # Check if there are any associated StrategyActionEntity records
        strategy = self.conn.get_by_id(StrategyEntity, id)
        print(f"strategy:{strategy}")
        if not strategy:
            return RespData().fail999("Strategy not found")
        actionsQuery = [StrategyActionEntity.StrategyId == strategy.StrategyId, StrategyActionEntity.TenantId == tenant_id]
        # Check if there are any associated actions
        logger.info(f"actionsQuery:{actionsQuery}")
        # associated_actions = self.conn.filter(StrategyActionEntity, actionsQuery)
        associated_actions = self.conn.filter(StrategyActionEntity, actionsQuery)
        logger.info(f"associated_actions:{associated_actions}")
        if associated_actions:
            return RespData().fail999("Associated actions exist, please delete them first")
        else:
            strategy = self.conn.get_by_id(StrategyEntity, id)
            strategy.IsDelete = 1
            strategy.Status=0
            strategy.UpdatedAt = DateUtils.new_to_yyyy_mm_ddhhmmss()
          
            insertObj = self.conn.update(strategy)
        
            resp = RespData().success({})
            return resp
    
    def del_strategy_action_by_id(self,id:int,tenant_id,userId:int):
      
    
        action = self.conn.get_by_id(StrategyActionEntity,id)
        del_entity = self.convert_to_del_entity(action, del_user_id=id)
        insertObj = self.conn.insert(del_entity)
        self.conn.delete(action)
        try:
            self.scheduleService.recall_schedule_instance(tenant_id, action.StrategyId, action.ActionId, create_new=False)
        except Exception as e:
            logger.error(f"{e}")
            return RespData().fail("500", f"Error deleting existing schedule instance")
        resp = RespData().success({})
        return resp

    def convert_to_del_entity(self,source: StrategyActionEntity, del_user_id: int) -> StrategyActionDelEntity:
        # 获取源对象的所有字段（排除 SQLAlchemy 内部属性）
        data = {key: getattr(source, key) for key in source.__dict__ if not key.startswith("_")}
        
        # 创建目标对象并设置字段
        del_entity = StrategyActionDelEntity(
            Sid=data.pop("Id"),          # 将原 Id 设为 Sid
            DelUserId=del_user_id,       # 设置删除用户ID
            **data                       # 复制其他字段
        )
        return del_entity


    def copy_strategy(self, strategy_id: int, strategy_name: str) -> RespData:
        """
        复制策略。复制后新策略的 ID 和名称会被修改。
        """
        # 获取原策略
        original_strategy = self.conn.get_unique(
            StrategyEntity, [StrategyEntity.StrategyId == strategy_id]
        )
        if not original_strategy:
            return RespData().fail("404", "Original strategy not found")        
        # 获取原策略的扩展信息
        original_ext = self.conn.get_unique(
            StrategyExtEntity, [StrategyExtEntity.StrategyId == strategy_id]
        )       
        if not original_ext:
            return RespData().fail("404", "Original strategy extension not found")  
        # 获取原策略的所有动作      
        actionsQuery = [StrategyActionEntity.StrategyId == strategy_id]
        original_actions = self.conn.filter(StrategyActionEntity, actionsQuery) 
        # 注意：original_actions 可以为空，如果为空则只复制策略和扩展信息，不复制动作
        
        # 生成新策略 ID
        new_strategy_id = IDUtils(datacenter_id=4).generate()
        # 创建新策略实体
        new_strategy = StrategyEntity(
            TenantId=original_strategy.TenantId,
            CreatedUserId=original_strategy.CreatedUserId,
            StrategyId=new_strategy_id,
            CreatedAt=DateUtils.new_to_yyyy_mm_ddhhmmss(),
            StrategyName=strategy_name,
            TimeZone=original_strategy.TimeZone,
            StartDate=original_strategy.StartDate,
            EndDate=original_strategy.EndDate,
            SegmentId=original_strategy.SegmentId,
            StrategyTypeId=original_strategy.StrategyTypeId,
            ScheduleType=original_strategy.ScheduleType,
            ScheduleValue=original_strategy.ScheduleValue,
            Status=original_strategy.Status,
            IsDelete=0,
            StartDateUTC=original_strategy.StartDateUTC,
            EndDateUTC=original_strategy.EndDateUTC,
            UpdatedAt=DateUtils.new_to_yyyy_mm_ddhhmmss(),
            UpdatedUserId=original_strategy.UpdatedUserId,
            ReceiveMode=original_strategy.ReceiveMode if hasattr(original_strategy, 'ReceiveMode') and original_strategy.ReceiveMode is not None else 0,
    
        )
        # 创建新策略扩展实体
        new_ext = StrategyExtEntity(
            StrategyId=new_strategy_id,
            CreatedAt=DateUtils.new_to_yyyy_mm_ddhhmmss(),
            Constraint=original_ext.Constraint,
            InsertIntoAvoidTable=original_ext.InsertIntoAvoidTable,
            ExcludeFromAvoidTable=original_ext.ExcludeFromAvoidTable,
            PriorityAdjustment=original_ext.PriorityAdjustment, 
            PriorityRank=original_ext.PriorityRank,
            StrategyTrackingPeriod=original_ext.StrategyTrackingPeriod,
            ControlRate=original_ext.ControlRate,   
            IfApp=original_ext.IfApp,
            IfSms=original_ext.IfSms,
            IfRgm=original_ext.IfRgm,
            IfWx=original_ext.IfWx,
            IfEmail=original_ext.IfEmail,
            IfMiniprogram=original_ext.IfMiniprogram,
            OnlyPushGroup=original_ext.OnlyPushGroup,
            DeduplicateWithOtherStrategy=original_ext.DeduplicateWithOtherStrategy,
            DailySmsLimit=original_ext.DailySmsLimit,
            ItemRecall=original_ext.ItemRecall,
            UpdatedAt=DateUtils.new_to_yyyy_mm_ddhhmmss(),
            StrategyName=new_strategy.StrategyName,
            CouponId=original_ext.CouponId,
            ReceiveMode=original_ext.ReceiveMode if hasattr(original_ext, 'ReceiveMode') and original_ext.ReceiveMode is not None else 0,
        )
        # 插入新策略和扩展实体
        self.conn.insert(new_strategy)
        self.conn.insert(new_ext)
        # 复制所有动作
        for action in original_actions:
            new_action_id = IDUtils(datacenter_id=5).generate()
            new_action = StrategyActionEntity(
                TenantId=action.TenantId, 
                StrategyId=new_strategy_id,
                ActionId=new_action_id,
                ActionType=action.ActionType,
                ActionName=action.ActionName,
                ContentType=action.ContentType,
                Coupons=action.Coupons,
                DetailId=action.DetailId,
                DetailName=action.DetailName,
                PushTime=action.PushTime,
                CreatedUserId=action.CreatedUserId,
                CreatedAt=DateUtils.new_to_yyyy_mm_ddhhmmss(),
                UpdatedAt=DateUtils.new_to_yyyy_mm_ddhhmmss(),
                UpdatedUserId=action.UpdatedUserId,
                ChannelName=action.ChannelName,
                ReissueAction=action.ReissueAction,
                Status=action.Status
            )
            self.conn.insert(new_action)    
        # 下游同步
        # self._safe_sync_ck(strategy_id)
        # 返回成功响应
        return RespData().success(new_strategy_id)

# 创建智能短信策略，匹配智能发券
    def create_smart_sms_strategy(self, items: Dict) -> RespData:
        """
        创建智能短信/企微策略，匹配智能发券
        支持同时创建短信和企微1v1两种动作
        """
        # 根据逗号区分
        # 支持字典和对象两种格式
        strategy_id = items.get("strategy_id") if isinstance(items, dict) else items.strategy_id
        strategy_id_list = str(strategy_id).split(",")
        # 查询第一个strategy_id的策略
        first_strategy_id = strategy_id_list[0].strip()
        strategy = self.conn.get_unique(
            StrategyEntity, [StrategyEntity.StrategyId == int(first_strategy_id)]
        )
        if not strategy:
            return RespData().fail("404", "Strategy not found")
        
        # 获取原策略的扩展信息（和 copy_strategy 一样）
        original_ext = self.conn.get_unique(
            StrategyExtEntity, [StrategyExtEntity.StrategyId == int(first_strategy_id)]
        )
        if not original_ext:
            return RespData().fail("404", "Original strategy extension not found")
        
        # 获取参数
        now_date = DateUtils.new_to_yyyy_mm_ddhhmmss()
        
        # 将父策略ID列表转为逗号分隔的字符串
        parent_strategy_ids_str = ",".join([sid.strip() for sid in strategy_id_list])
        
        created_strategy_ids = []
        
        # 获取全局渠道选择配置（支持字典和对象两种格式）
        global_enable_sms = items.get("enable_sms", False) if isinstance(items, dict) else getattr(items, "enable_sms", False)
        global_enable_wecom = items.get("enable_wecom", False) if isinstance(items, dict) else getattr(items, "enable_wecom", False)
        
        strategy_all = items.get("strategy_all") if isinstance(items, dict) else items.strategy_all
        for item in strategy_all:
            strategy_name = item.get("strategy_name") if isinstance(item, dict) else getattr(item, "strategy_name", None)
            coupon_id = item.get("coupon_id") if isinstance(item, dict) else getattr(item, "coupon_id", None)
            # 短信和企微使用不同的 content_id
            sms_content_id = item.get("sms_content_id") if isinstance(item, dict) else getattr(item, "sms_content_id", None)
            wecom_content_id = item.get("wecom_content_id") if isinstance(item, dict) else getattr(item, "wecom_content_id", None)
            # 兼容旧的 content_id 字段（如果存在，作为短信的 content_id）
            if not sms_content_id:
                sms_content_id = item.get("content_id") if isinstance(item, dict) else getattr(item, "content_id", None)
            # 每个 item 必须单独配置短信和企微文案
            item_sms_content = item.get("sms_content") if isinstance(item, dict) else getattr(item, "sms_content", None)
            item_wecom_content = item.get("wecom_content") if isinstance(item, dict) else getattr(item, "wecom_content", None)
            
            if not strategy_name:
                logger.warning(f"Missing strategy_name in item: {item}")
                continue
            
            new_strategy_id = IDUtils(datacenter_id=4).generate()
            
            # 创建新策略实体（和 copy_strategy 一样，复制所有字段）
            new_strategy = StrategyEntity(
                TenantId=strategy.TenantId,
                CreatedUserId=strategy.CreatedUserId,
                StrategyId=new_strategy_id,
                CreatedAt=now_date,
                StrategyName=strategy_name,
                TimeZone=strategy.TimeZone,
                StartDate=strategy.StartDate,
                EndDate=strategy.EndDate,
                SegmentId=strategy.SegmentId,
                StrategyTypeId=strategy.StrategyTypeId,
                ScheduleType=strategy.ScheduleType,
                ScheduleValue=strategy.ScheduleValue,
                Status=strategy.Status,
                IsDelete=0,
                StartDateUTC=strategy.StartDateUTC,
                EndDateUTC=strategy.EndDateUTC,
                UpdatedAt=now_date,
                UpdatedUserId=strategy.UpdatedUserId,
                parent_startegy_id=parent_strategy_ids_str,
                homologous_coupon_id=str(coupon_id) if coupon_id else "",
                ReceiveMode=strategy.ReceiveMode if hasattr(strategy, 'ReceiveMode') and strategy.ReceiveMode is not None else 0,
            )
            
            # 使用全局渠道选择配置（每个策略都使用相同的渠道配置）
            enable_sms = global_enable_sms
            enable_wecom = global_enable_wecom
            # 使用 item 级别的文案配置（如果 item 中有配置则优先使用，否则使用全局配置）
            sms_content = item_sms_content
            wecom_content = item_wecom_content
            
            # 创建新策略扩展实体（根据选择的渠道设置 IfSms 和 IfWx）
            new_strategy_ext = StrategyExtEntity(
                StrategyId=new_strategy_id,
                CreatedAt=now_date,
                Constraint=original_ext.Constraint,
                InsertIntoAvoidTable=original_ext.InsertIntoAvoidTable,
                ExcludeFromAvoidTable=original_ext.ExcludeFromAvoidTable,
                PriorityAdjustment=original_ext.PriorityAdjustment,
                PriorityRank=original_ext.PriorityRank,
                StrategyTrackingPeriod=original_ext.StrategyTrackingPeriod,
                ControlRate=original_ext.ControlRate,
                IfApp=0,
                IfSms=1 if enable_sms else 0,  # 根据 enable_sms 设置
                IfRgm=0,
                IfWx=1 if enable_wecom else 0,  # 根据 enable_wecom 设置
                IfEmail=0,
                IfMiniprogram=original_ext.IfMiniprogram,
                OnlyPushGroup=original_ext.OnlyPushGroup,
                DeduplicateWithOtherStrategy=original_ext.DeduplicateWithOtherStrategy,
                DailySmsLimit=original_ext.DailySmsLimit,
                ItemRecall=original_ext.ItemRecall,
                UpdatedAt=now_date,
                StrategyName=strategy_name,
                CouponId=json.dumps({"backupList": "", "couponList": []}, ensure_ascii=False),
                parent_startegy_id = parent_strategy_ids_str,
                homologous_coupon_id=str(coupon_id) if coupon_id else "",
                ReceiveMode=original_ext.ReceiveMode if hasattr(original_ext, 'ReceiveMode') and original_ext.ReceiveMode is not None else 0,
            )
            
            # 插入策略和扩展实体
            self.conn.insert(new_strategy)
            self.conn.insert(new_strategy_ext)
            
            # 获取推送时间
            push_time = items.get("pushTime") if isinstance(items, dict) else getattr(items, "pushTime", "")
            
            # 创建短信动作（如果启用了短信）
            if enable_sms:
                try:
                    new_action_id = IDUtils(datacenter_id=5).generate()
                    
                    # 查询内容信息（如果有sms_content_id）
                    DetailId = ""
                    DetailName = sms_content if sms_content else ""  # 使用传入的短信文案
                    if sms_content_id:
                        content = self.contentService.query_content_by_id(
                            strategy.TenantId, sms_content_id, 1  # 1表示短信类型
                        )
                        if content:
                            DetailId = str(content.ContentId)
                            if not DetailName:  # 如果没有传入文案，使用内容名称
                                DetailName = content.ContentName
                        else:
                            DetailId = str(sms_content_id)
                    
                    # 查询短信渠道信息
                    channelQuery = [ChannelEntity.ActionType == 1]  # 1表示短信类型
                    channel = self.conn.get_one(ChannelEntity, channelQuery)
                    channel_name = channel.ChannelName if channel else "短信"
                    
                    new_action = StrategyActionEntity(
                        TenantId=strategy.TenantId,
                        StrategyId=new_strategy_id,
                        ActionId=new_action_id,
                        ActionType="1",  # 短信类型
                        ActionName=channel_name,
                        ContentType="SMS",  # 短信内容类型
                        Coupons=json.dumps({}, ensure_ascii=False),
                        DetailId=DetailId,
                        DetailName=DetailName,  # 短信文案
                        PushTime=push_time,
                        CreatedUserId=strategy.CreatedUserId,
                        CreatedAt=now_date,
                        UpdatedAt=now_date,
                        UpdatedUserId=strategy.UpdatedUserId,
                        ChannelName=channel_name,
                        ReissueAction=json.dumps({}, ensure_ascii=False),
                        AccountId="",
                        SendType="2",
                        Status=1
                    )
                    self.conn.insert(new_action)
                    logger.info(f"Created SMS action for strategy {new_strategy_id}")
                except Exception as e:
                    logger.error(f"Error creating SMS action for strategy {new_strategy_id}: {e}")
            
            # 创建企微1v1动作（如果启用了企微）
            if enable_wecom:
                try:
                    new_action_id = IDUtils(datacenter_id=5).generate()
                    
                    # 查询内容信息（如果有wecom_content_id）
                    DetailId = ""
                    DetailName = wecom_content if wecom_content else ""  # 使用传入的企微文案
                    if wecom_content_id:
                        content = self.contentService.query_content_by_id(
                            strategy.TenantId, wecom_content_id, 5  # 5表示企微1v1类型
                        )
                        if content:
                            DetailId = str(content.ContentId)
                            if not DetailName:  # 如果没有传入文案，使用内容名称
                                DetailName = content.ContentName
                        else:
                            DetailId = str(wecom_content_id)
                    
                    # 查询企微1v1渠道信息
                    channelQuery = [ChannelEntity.ActionType == 5]  # 5表示企微1v1类型
                    channel = self.conn.get_one(ChannelEntity, channelQuery)
                    channel_name = channel.ChannelName if channel else "企微1v1"
                    
                    new_action = StrategyActionEntity(
                        TenantId=strategy.TenantId,
                        StrategyId=new_strategy_id,
                        ActionId=new_action_id,
                        ActionType="5",  # 企微1v1类型
                        ActionName=channel_name,
                        ContentType="Wecom1v1",  # 企微1v1内容类型
                        Coupons=json.dumps({}, ensure_ascii=False),
                        DetailId=DetailId,
                        DetailName=DetailName,  # 企微文案
                        PushTime=push_time,
                        CreatedUserId=strategy.CreatedUserId,
                        CreatedAt=now_date,
                        UpdatedAt=now_date,
                        UpdatedUserId=strategy.UpdatedUserId,
                        ChannelName=channel_name,
                        ReissueAction=json.dumps({}, ensure_ascii=False),
                        AccountId="",
                        SendType="2",
                        Status=1
                    )
                    self.conn.insert(new_action)
                    logger.info(f"Created WeCom 1v1 action for strategy {new_strategy_id}")
                except Exception as e:
                    logger.error(f"Error creating WeCom 1v1 action for strategy {new_strategy_id}: {e}")
            
            created_strategy_ids.append(new_strategy_id)
        
        if not created_strategy_ids:
            return RespData().fail("400", "No strategies were created")
        
        return RespData().success(created_strategy_ids)

    def import_smart_sms_strategy_from_excel(self, file_content: bytes, filename: str) -> RespData:
        """
        从 Excel 文件导入智能短信策略数据
        Excel 格式要求：
        - 第一行：表头（strategy_name, coupon_id, content_id）
        - 从第二行开始：数据行
        - 必需字段：strategy_name
        - 可选字段：coupon_id, content_id
        
        返回格式：
        {
            "strategy_all": [
                {
                    "strategy_name": "...",
                    "coupon_id": "...",
                    "content_id": "..."
                },
                ...
            ]
        }
        """
        try:
            # 检查文件类型
            if not (filename.endswith('.xlsx') or filename.endswith('.xls')):
                return RespData().fail("400", "只支持 Excel 文件格式 (.xlsx, .xls)")
            
            # 读取 Excel 文件
            df = pd.read_excel(BytesIO(file_content))
            
            # 检查列名（支持中英文表头）
            column_mapping = {}
            expected_columns = {
                'strategy_name': ['strategy_name', '策略名称', '策略名', 'strategy_name','策略名称'],
                'coupon_id': ['coupon_id', '优惠券ID', '券ID', 'coupon_id','优惠券ID'],
                'content_id': ['content_id', '内容ID', 'content_id','文案ID']
            }
            
            # 尝试匹配列名（不区分大小写）
            df_columns_lower = {col.lower().strip(): col for col in df.columns}
            
            for key, possible_names in expected_columns.items():
                for name in possible_names:
                    name_lower = name.lower().strip()
                    if name_lower in df_columns_lower:
                        column_mapping[key] = df_columns_lower[name_lower]
                        break
            
            # 检查必需字段
            if 'strategy_name' not in column_mapping:
                return RespData().fail("400", "Excel 文件缺少必需列：strategy_name（策略名称）")
            
            # 处理数据
            strategy_all = []
            errors = []
            
            for index, row in df.iterrows():
                try:
                    # 获取策略名称（必需）
                    strategy_name = str(row[column_mapping['strategy_name']]).strip()
                    if pd.isna(row[column_mapping['strategy_name']]) or strategy_name == '' or strategy_name == 'nan':
                        errors.append(f"第 {index + 2} 行：策略名称不能为空")
                        continue
                    
                    # 获取优惠券ID（可选）
                    coupon_id = None
                    if 'coupon_id' in column_mapping:
                        coupon_value = row[column_mapping['coupon_id']]
                        if pd.notna(coupon_value):
                            coupon_id = str(coupon_value).strip()
                            if coupon_id == '' or coupon_id == 'nan':
                                coupon_id = None
                    
                    # 获取内容ID（可选）
                    content_id = None
                    if 'content_id' in column_mapping:
                        content_value = row[column_mapping['content_id']]
                        if pd.notna(content_value):
                            content_id = str(content_value).strip()
                            if content_id == '' or content_id == 'nan':
                                content_id = None
                    
                    # 构建数据项
                    item = {
                        "strategy_name": strategy_name,
                        "coupon_id": coupon_id,
                        "content_id": content_id
                    }
                    strategy_all.append(item)
                    
                except Exception as e:
                    errors.append(f"第 {index + 2} 行处理失败：{str(e)}")
                    logger.error(f"处理 Excel 第 {index + 2} 行时出错：{e}")
                    continue
            
            if not strategy_all:
                error_msg = "未能从 Excel 文件中提取有效数据"
                if errors:
                    error_msg += f"。错误详情：{'; '.join(errors[:5])}"  # 只显示前5个错误
                return RespData().fail("400", error_msg)
            
            # 如果有错误但仍有有效数据，记录警告
            if errors:
                logger.warning(f"Excel 导入完成，但有以下错误：{errors}")
            
            logger.info(f"成功从 Excel 导入 {len(strategy_all)} 条策略数据")
            return RespData().success(strategy_all)
            
        except pd.errors.EmptyDataError:
            return RespData().fail("400", "Excel 文件为空")
        except Exception as e:
            logger.error(f"导入 Excel 文件失败：{e}")
            return RespData().fail("500", f"导入 Excel 文件失败：{str(e)}")


# 批量导出

    def export_strategies(
        self,
        tenant_id: int,
        start_date: str | None = None,
        end_date: str | None = None,
        status: str | None = None,
    ) -> tuple[BytesIO, str]:
        """批量导出投放策略、行为及筛选逻辑。"""
        filters = [
            StrategyEntity.IsDelete == 0,
            StrategyEntity.TenantId == tenant_id,
        ]

        def _parse_date(value: str, label: str) -> datetime:
            try:
                return datetime.strptime(value, "%Y-%m-%d")
            except ValueError:
                raise ValueError(f"{label}格式应为 YYYY-MM-DD")

        if start_date:
            filters.append(StrategyEntity.StartDate >= _parse_date(start_date, "起始日期"))
        if end_date:
            filters.append(StrategyEntity.EndDate <= _parse_date(end_date, "结束日期"))
        
        # 应用与 get_strategy_list 相同的 status/tab_name 逻辑
        now_date = DateUtils.new_datetime()
        if status == 'run':
            filters.extend([
                StrategyEntity.IsDelete == 0,
                StrategyEntity.Status == 1,
                StrategyEntity.StartDateUTC <= now_date,
                StrategyEntity.EndDateUTC >= now_date
            ])
        elif status == 'wait':
            filters.extend([
                StrategyEntity.IsDelete == 0,
                StrategyEntity.Status == 1,
                StrategyEntity.StartDateUTC > now_date
            ])
        elif status == 'over':
            filters.extend([
                StrategyEntity.IsDelete == 0,
                StrategyEntity.Status == 1,
                StrategyEntity.EndDateUTC < now_date
            ])
        elif status == 'stop':
            filters.extend([
                StrategyEntity.Status == 0,
                StrategyEntity.IsDelete == 0,
                StrategyEntity.StartDateUTC < now_date,
                StrategyEntity.EndDateUTC > now_date
            ])
        elif status not in (None, "", "null"):
            # 兼容旧的数字 status 参数
            try:
                filters.append(StrategyEntity.Status == int(status))
            except (ValueError, TypeError):
                pass

        strategies = self.conn.filter(
            StrategyEntity,
            filters,
            StrategyEntity.CreatedAt.desc(),
        )

        strategy_rows: list[dict[str, object]] = []
        action_rows: list[dict[str, object]] = []
        segment_rows: list[dict[str, object]] = []

        for strategy in strategies:
            try:
                ext = self.conn.get_unique(
                    StrategyExtEntity, [StrategyExtEntity.StrategyId == strategy.StrategyId]
                )
            except NoResultFound:
                ext = None

            try:
                segment = self.conn.get_unique(
                    UserSegmentEntity, [UserSegmentEntity.SegmentId == strategy.SegmentId]
                )
            except NoResultFound:
                segment = None

            strategy_rows.append(
                {
                    "StrategyId": strategy.StrategyId,
                    "StrategyName": strategy.StrategyName,
                    "Status": strategy.Status,
                    "StartDate": DateUtils.convert_to_yyyy_mm_dd(strategy.StartDate),
                    "EndDate": DateUtils.convert_to_yyyy_mm_dd(strategy.EndDate),
                    "ScheduleType": strategy.ScheduleType,
                    "ScheduleValue": strategy.ScheduleValue,
                    "SegmentId": strategy.SegmentId,
                    "CreatedAt": DateUtils.convert_to_yyyy_mm_ddhhmmss(strategy.CreatedAt),
                    "UpdatedAt": DateUtils.convert_to_yyyy_mm_ddhhmmss(strategy.UpdatedAt),
                }
            )

            actions = self.conn.filter(
                StrategyActionEntity,
                [StrategyActionEntity.StrategyId == strategy.StrategyId],
                StrategyActionEntity.CreatedAt.asc(),
            )
            for action in actions:
                action_rows.append(
                    {
                        "StrategyId": action.StrategyId,
                        "ActionId": action.ActionId,
                        "ActionType": action.ActionType,
                        "ActionName": action.ActionName,
                        "ChannelName": action.ChannelName,
                        "SendType": action.SendType,
                        "PushTime": action.PushTime or "",
                        "Status": action.Status,
                        "CreatedAt": DateUtils.convert_to_yyyy_mm_ddhhmmss(action.CreatedAt),
                    }
                )

            segment_rows.append(
                {
                    "StrategyId": strategy.StrategyId,
                    "SegmentId": strategy.SegmentId,
                    "SegmentName": getattr(segment, "SegmentName", ""),
                    "SegmentType": getattr(segment, "SegmentType", ""),
                    "FilterLogic": ext.Constraint if ext else "",
                }
            )

        def _to_dataframe(rows: list[dict[str, object]], columns: list[str]) -> pd.DataFrame:
            if not rows:
                return pd.DataFrame(columns=columns)
            return pd.DataFrame(rows, columns=columns)

        strategy_df = _to_dataframe(
            strategy_rows,
            [
                "StrategyId",
                "StrategyName",
                "Status",
                "StartDate",
                "EndDate",
                "ScheduleType",
                "ScheduleValue",
                "SegmentId",
                "CreatedAt",
                "UpdatedAt",
            ],
        )
        action_df = _to_dataframe(
            action_rows,
            [
                "StrategyId",
                "ActionId",
                "ActionType",
                "ActionName",
                "ChannelName",
                "SendType",
                "PushTime",
                "Status",
                "CreatedAt",
            ],
        )
        segment_df = _to_dataframe(
            segment_rows,
            [
                "StrategyId",
                "SegmentId",
                "SegmentName",
                "SegmentType",
                "FilterLogic",
            ],
        )

        output = BytesIO()
        with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
            strategy_df.to_excel(writer, sheet_name="策略", index=False)
            action_df.to_excel(writer, sheet_name="投放行为", index=False)
            segment_df.to_excel(writer, sheet_name="筛选逻辑", index=False)
        output.seek(0)

        filename = f"strategy_export_{DateUtils.new_to_yyyymmddhhmmss()}.xlsx"
        return output, filename


# 批量导入模板下载

    def download_import_template(self) -> tuple[BytesIO, str]:
        """下载批量导入策略的Excel模板
        第一个sheet对应create_strategy接口的StrategyInput字段
        第二个sheet对应create_strategy_action接口的StrategyActionInput字段
        """
        output = BytesIO()
        
        with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
            # 第一个sheet：策略配置（对应StrategyInput，只包含需要用户填写的字段，自动生成的字段已移除）
            strategy_columns = [
                "strategy_id/策略ID(用于策略动作关联)",  # 策略ID（可选，用于关联）
                "strategy_name/策略名称",  # 策略名称
                "time_zone/时区(一般填写)",  # 时区（必填）
                "expiry_start_date/开始日期（包含）",  # 开始日期
                "expiry_end_date/结束日期（包含）（若投放周期为单次则为空）",  # 结束日期
                "segment_id/目标人群ID",  # 分群ID（必填）
                "strategy_type/(周期[SingleTime/Cycle])",  # 策略类型：Cycle / OneOff（必填）
                "repeat/重复[daily/weekly（当strategy_type为Cycle时使用）]",  # 重复类型：daily / weekly（当strategy_type为Cycle时使用）
                "schedule_value/在周几(投放周期为单次为空，重复在Daily为0-6，Weekly为)",  # 调度值，默认"[]"：可以是字符串或列表
                "status/状态(0/1[0-停止/1-运行])",  # 状态，默认1
                "priority_rank/策略优先级",  # 优先级排名
                "priority_adjustment(不知道干嘛用的先空着)",  # 优先级调整
                "strategy_tracking_period/策略观察期",  # 策略跟踪周期
                "control_rate/控制组比例",  # 控制率，默认0.0
                "exclude_from_avoid_table/避开避投人群包（0/1[0-否/1-是]）",  # 排除避免表，默认0
                "insert_into_avoid_table/存入避投人群包（0/1[0-否/1-是]）",  # 插入避免表，默认0
                "deduplicate_with_other_strategy/与其他策略去重（0/1[0-否/1-是]）",  # 与其他策略去重，默认0
                "daily_sms_limit/占用短信额度（0/1[0-否/1-是]）",  # 每日短信限制，默认0
                "item_recall/智能策略（0/1[0-否/1-是]）",  # 商品召回，默认0
                "ReceiveMode/接收模式[0/1(0-member_id/1-unid)]",  # 接收模式，默认0
                "BindEnterpriseWeChatId/绑定企微ID[绑定企微ID列表（当action_type为9时必填）]",  # 绑定企微ID列表
            ]
            strategy_df = pd.DataFrame(columns=strategy_columns)
            strategy_df.to_excel(writer, sheet_name="策略", index=False)
            
            # 第二个sheet：策略动作（对应StrategyActionInput）
            action_columns = [
                "tenantId[请问DE要]",  # 可选
                "strategy_id/绑定策略ID",  # 可选
                "action_type/发送类型[1-短信/2-邮件/4-塞券/5-企微1v1/6-小程序通知]",  # 可选
                "action_name/动作名称[短信/邮件/塞券/企微1v1/小程序通知]",  # 可选
                "content_type/内容类型[SMS-短信/EMAIL-邮件/COUPON-塞券/WechatTemplate-小程序通知/Wecom1v1-企微]",  # 可选
                "detail_id/内容ID",  # 可选
                "detail_name/内容名称",  # 可选
                "push_time/推送时间",  # 可选
                "status/状态(0/1[0-停止/1-运行])",  # 可选c
                "coupon_id/优惠券ID[优惠券ID列表]",  # 可选：列表类型
                "coupon_backup/优惠券备份[优惠券备份列表]",  # 可选
                "ReissueChannel/重新发送渠道[1/5,(1-短信/5-企微1v1)]",  # 可选：列表类型
                "WeChatCopywriting/企微文案ID(补发渠道选择企微必填)",  # 可选
                "NoteCopywriting/短信文案ID(补发渠道选择短信必填)",  # 可选
                "accountId/[行为ID]",  # 可选
                "send_type/发送类型[1/2(1-平台推送/2-智能推送）]",  # 可选，默认'2'（按智能推送）
            ]
            action_df = pd.DataFrame(columns=action_columns)
            action_df.to_excel(writer, sheet_name="策略动作", index=False)
        
        output.seek(0)
        filename = f"strategy_import_template_{DateUtils.new_to_yyyymmddhhmmss()}.xlsx"
        return output, filename

# 批量导入

    def import_strategies_from_excel(
        self,
        tenant_id: int,
        user_id: int,
        file_content: bytes,
        filename: str,
    ) -> RespData:
        """从 Excel 批量导入投放策略、行为及筛选逻辑。
        按照 download_import_template 生成的模板格式解析：
        - 第一个 sheet "策略" 对应 StrategyInput 字段
        - 第二个 sheet "策略动作" 对应 StrategyActionInput 字段
        """
        if not filename.lower().endswith((".xlsx", ".xls")):
            return RespData().fail("400", "仅支持 Excel 文件(.xlsx/.xls)")

        try:
            excel_io = BytesIO(file_content)
            workbook = pd.ExcelFile(excel_io)
        except Exception as exc:
            logger.error(f"读取 Excel 失败: {exc}")
            return RespData().fail("400", "Excel 文件解析失败")

        def _read_sheet(sheet_name: str) -> pd.DataFrame:
            try:
                df = workbook.parse(sheet_name)
                # 解析列名：去掉 "/说明" 部分，提取字段名
                if not df.empty:
                    new_columns = {}
                    for col in df.columns:
                        # 列名格式可能是 "字段名/说明" 或直接是字段名
                        if "/" in str(col):
                            field_name = str(col).split("/")[0].strip()
                        else:
                            field_name = str(col).strip()
                        new_columns[col] = field_name
                    df = df.rename(columns=new_columns)
                return df
            except ValueError:
                logger.warning(f"未找到工作表: {sheet_name}")
                return pd.DataFrame()

        strategy_df = _read_sheet("策略")
        action_df = _read_sheet("策略动作")

        if strategy_df.empty:
            return RespData().fail("400", '工作表"策略"不能为空')

        # 必填字段检查
        required_fields = ["strategy_name", "time_zone", "expiry_start_date", "segment_id", "strategy_type"]
        missing_fields = [f for f in required_fields if f not in strategy_df.columns]
        if missing_fields:
            return RespData().fail("400", f"策略工作表缺少必要列: {', '.join(missing_fields)}")

        # 存储策略ID映射（用于关联策略动作）
        # key可以是用户填写的strategy_id（字符串或数字）或strategy_name，value是新生成的策略ID
        strategy_id_map: Dict[object, int] = {}  # 用于通过strategy_id关联
        strategy_name_to_id: Dict[str, int] = {}  # 用于通过strategy_name关联
        created_info: List[Dict[str, object]] = []
        errors: List[str] = []
        
        # 用于事务性批量插入的实体列表
        strategy_inputs: List[tuple] = []  # (strategy_input, strategy_type_id, user_strategy_id, strategy_name, idx)
        action_inputs: List[tuple] = []  # (action_input, target_strategy_id, idx)

        # 第一步：验证和准备所有数据（不插入数据库）
        for idx, row in strategy_df.iterrows():
            try:
                # 提取字段值，处理空值
                def _get_value(key: str, default=None):
                    if key not in row:
                        return default
                    value = row[key]
                    if pd.isna(value) or value == "":
                        return default
                    return value

                # 读取用户填写的strategy_id（如果填写了，用于后续关联）
                user_strategy_id_raw = _get_value("strategy_id")
                # 处理浮点数情况（Excel读取数字时可能变成浮点数）
                user_strategy_id = None
                if user_strategy_id_raw:
                    if isinstance(user_strategy_id_raw, float):
                        user_strategy_id = int(user_strategy_id_raw)
                    else:
                        try:
                            user_strategy_id = int(str(user_strategy_id_raw).rstrip('.0'))
                        except:
                            user_strategy_id = str(user_strategy_id_raw).rstrip('.0')
                
                strategy_name = _get_value("strategy_name")
                if not strategy_name:
                    errors.append(f"第 {idx + 2} 行：策略名称不能为空")
                    continue

                # 处理日期字段：清理微秒部分，确保格式为 YYYY-MM-DD 或 YYYY-MM-DD HH:MM:SS
                def _clean_date_string(date_value):
                    """清理日期字符串，去掉微秒部分"""
                    if not date_value:
                        return ""
                    date_str = str(date_value).strip()
                    # 检查是否是 datetime 对象（通过检查是否有 strftime 方法）
                    if hasattr(date_value, 'strftime') and hasattr(date_value, 'hour'):
                        # 如果是 datetime 对象，转换为字符串
                        try:
                            # 如果包含时间部分，格式化为 YYYY-MM-DD HH:MM:SS（不含微秒）
                            if date_value.hour != 0 or date_value.minute != 0 or date_value.second != 0:
                                date_str = date_value.strftime("%Y-%m-%d %H:%M:%S")
                            else:
                                date_str = date_value.strftime("%Y-%m-%d")
                        except:
                            date_str = str(date_value).strip()
                    # 如果字符串包含微秒（.995000 或类似格式），去掉微秒部分
                    if '.' in date_str and ':' in date_str:
                        # 格式可能是 2025-12-10 12:00:00.995000
                        parts = date_str.split('.')
                        if len(parts) == 2:
                            date_str = parts[0]  # 只保留小数点前的部分
                    # 如果只包含日期部分（YYYY-MM-DD），保持不变
                    elif len(date_str) == 10 and date_str.count('-') == 2:
                        pass  # 已经是 YYYY-MM-DD 格式
                    return date_str
                
                expiry_start_date_raw = _get_value("expiry_start_date")
                expiry_end_date_raw = _get_value("expiry_end_date", "")
                
                # 构建 StrategyInput 对象
                strategy_input_dict = {
                    "id": 0,
                    "strategy_name": str(strategy_name),
                    "time_zone": str(_get_value("time_zone", "UTC")),
                    "expiry_start_date": _clean_date_string(expiry_start_date_raw),
                    "expiry_end_date": _clean_date_string(expiry_end_date_raw),
                    "segment_id": str(_get_value("segment_id")),
                    "strategy_type": str(_get_value("strategy_type", "OneOff")),
                    "repeat": str(_get_value("repeat", "")),
                    "schedule_value": _get_value("schedule_value", "[]"),
                    "status": int(_get_value("status", 1)),
                    "priority_rank": _get_value("priority_rank"),
                    "priority_adjustment": _get_value("priority_adjustment"),
                    "strategy_tracking_period": _get_value("strategy_tracking_period"),
                    "control_rate": float(_get_value("control_rate", 0.0)),
                    "exclude_from_avoid_table": int(_get_value("exclude_from_avoid_table", 0)),
                    "insert_into_avoid_table": int(_get_value("insert_into_avoid_table", 0)),
                    "deduplicate_with_other_strategy": int(_get_value("deduplicate_with_other_strategy", 0)),
                    "daily_sms_limit": int(_get_value("daily_sms_limit", 0)),
                    "item_recall": int(_get_value("item_recall", 0)),
                    "StrategyTypeId": None,  # 需要从数据库查询或使用默认值
                    "ReceiveMode": int(_get_value("ReceiveMode", 0)),
                    "BindEnterpriseWeChatId": _get_value("BindEnterpriseWeChatId", ""),
                }

                # 处理 schedule_value：确保是列表格式 [0,1,2,3,4]，而不是字典格式 {0,1,2,3,4}
                schedule_value = strategy_input_dict["schedule_value"]
                if isinstance(schedule_value, str):
                    schedule_value_str = schedule_value.strip()
                    try:
                        # 如果是字典格式 {0,1,2,3,4}，转换为列表格式 [0,1,2,3,4]
                        if schedule_value_str.startswith("{") and schedule_value_str.endswith("}"):
                            # 解析字典/集合，转换为列表
                            parsed_set = json.loads(schedule_value_str.replace("{", "[").replace("}", "]"))
                            if isinstance(parsed_set, list):
                                schedule_value = parsed_set
                            else:
                                schedule_value = list(parsed_set) if hasattr(parsed_set, '__iter__') else []
                        # 如果是列表格式 [0,1,2,3,4]
                        elif schedule_value_str.startswith("[") and schedule_value_str.endswith("]"):
                            schedule_value = json.loads(schedule_value_str)
                        # 如果是逗号分隔的字符串 "0,1,2,3,4"
                        elif "," in schedule_value_str:
                            schedule_value = [int(x.strip()) for x in schedule_value_str.split(",") if x.strip().isdigit()]
                        # 其他情况，默认为空列表
                        else:
                            schedule_value = []
                    except Exception as e:
                        logger.warning(f"解析 schedule_value 失败: {schedule_value}, 错误: {e}")
                        schedule_value = []
                elif isinstance(schedule_value, (dict, set)):
                    # 如果是字典或集合，转换为列表
                    schedule_value = list(schedule_value) if hasattr(schedule_value, '__iter__') else []
                elif not isinstance(schedule_value, list):
                    # 如果不是列表，尝试转换
                    try:
                        schedule_value = [int(schedule_value)]
                    except:
                        schedule_value = []
                
                # 确保最终是列表格式，存储时转换为字符串 "[0,1,2,3,4]"
                if isinstance(schedule_value, list):
                    strategy_input_dict["schedule_value"] = schedule_value
                else:
                    strategy_input_dict["schedule_value"] = []

                # 创建 StrategyInput 对象
                strategy_input = StrategyInput(**strategy_input_dict)

                # 获取 StrategyTypeId（如果模板中没有，需要查询或使用默认值）
                # 这里先使用 None，create_strategy 可能需要处理
                strategy_type_id = _get_value("StrategyTypeId")
                if strategy_type_id is None:
                    # 尝试从数据库查询默认的策略类型，这里先使用 0
                    strategy_type_id = 0

                # 先验证数据，不立即创建，收集到列表中稍后统一在事务中创建
                strategy_inputs.append((
                    strategy_input,
                    int(strategy_type_id) if strategy_type_id else 0,
                    user_strategy_id,
                    strategy_name,
                    idx
                ))

            except Exception as e:
                logger.error(f"处理策略第 {idx + 2} 行时出错: {e}")
                errors.append(f"第 {idx + 2} 行：{str(e)}")
                continue

        # 处理策略动作数据
        if not action_df.empty:
            # 检查是否有 strategy_id 字段（用于关联策略）
            has_strategy_id = "strategy_id" in action_df.columns
            has_strategy_name = "strategy_name" in action_df.columns

            for idx, action_row in action_df.iterrows():
                try:
                    def _get_action_value(key: str, default=None):
                        if key not in action_row:
                            return default
                        value = action_row[key]
                        if pd.isna(value) or value == "":
                            return default
                        return value

                    # 确定关联的策略ID
                    # 优先级：1. 通过strategy_id_map（用户填写的strategy_id） 2. 通过strategy_name_to_id 3. 直接使用strategy_id值
                    target_strategy_id = None
                    if has_strategy_id:
                        strategy_id_value = _get_action_value("strategy_id")
                        if strategy_id_value:
                            # 首先尝试从strategy_id_map中查找（用户填写的strategy_id）
                            if strategy_id_value in strategy_id_map:
                                target_strategy_id = strategy_id_map[strategy_id_value]
                            elif str(strategy_id_value) in strategy_id_map:
                                target_strategy_id = strategy_id_map[str(strategy_id_value)]
                            # 如果不是用户填写的ID，可能是策略名称
                            elif str(strategy_id_value) in strategy_name_to_id:
                                target_strategy_id = strategy_name_to_id[str(strategy_id_value)]
                            else:
                                # 尝试作为新生成的策略ID直接使用（如果用户填的是新生成的ID）
                                try:
                                    target_strategy_id = int(strategy_id_value)
                                except:
                                    pass
                    
                    # 如果通过strategy_id没找到，尝试通过strategy_name查找
                    if not target_strategy_id and has_strategy_name:
                        strategy_name_value = _get_action_value("strategy_name")
                        if strategy_name_value and str(strategy_name_value) in strategy_name_to_id:
                            target_strategy_id = strategy_name_to_id[str(strategy_name_value)]

                    if not target_strategy_id:
                        errors.append(f"策略动作第 {idx + 2} 行：无法确定关联的策略ID或策略名称，请确保strategy_id或strategy_name在策略sheet中存在")
                        continue

                    # 构建 StrategyActionInput 对象
                    # 处理 accountId：确保是字符串类型
                    account_id_value = _get_action_value("accountId")
                    account_id_str = str(account_id_value) if account_id_value is not None else None
                    
                    # 处理 push_time：如果格式是 12:00:00，转换为 12:00（不精确到秒）
                    push_time_value = _get_action_value("push_time", "")
                    if push_time_value:
                        push_time_str = str(push_time_value).strip()
                        # 如果格式是 HH:MM:SS，转换为 HH:MM
                        if len(push_time_str) == 8 and push_time_str.count(':') == 2:
                            try:
                                # 尝试解析为时间格式
                                from datetime import datetime
                                time_obj = datetime.strptime(push_time_str, '%H:%M:%S').time()
                                push_time_str = time_obj.strftime('%H:%M')
                            except:
                                # 如果解析失败，直接截取前5个字符（HH:MM）
                                if len(push_time_str) >= 5:
                                    push_time_str = push_time_str[:5]
                    else:
                        push_time_str = ""
                    
                    # 处理 detail_id：Excel 读取数字时可能变成浮点数（如 2510221609858906.0），需要转换
                    detail_id_value = _get_action_value("detail_id", "")
                    if detail_id_value:
                        # 如果是浮点数，先转换为整数再转字符串（去掉小数点）
                        if isinstance(detail_id_value, float):
                            detail_id_str = str(int(detail_id_value))
                        else:
                            detail_id_str = str(detail_id_value).rstrip('.0') if str(detail_id_value).endswith('.0') else str(detail_id_value)
                    else:
                        detail_id_str = ""
                    
                    action_input_dict = {
                        "id": 0,
                        "tenantId": str(tenant_id),
                        "strategy_id": str(target_strategy_id),
                        "action_type": int(_get_action_value("action_type", 1)),
                        "action_name": str(_get_action_value("action_name", "")),
                        "content_type": str(_get_action_value("content_type", "")),
                        "detail_id": detail_id_str,
                        "detail_name": str(_get_action_value("detail_name", "")),
                        "push_time": push_time_str,
                        "status": int(_get_action_value("status", 1)),
                        "coupon_id": [],  # 默认为空列表，而不是 None
                        "coupon_backup": "",  # 默认为空字符串，而不是 None
                        "ReissueChannel": None,
                        "WeChatCopywriting": _get_action_value("WeChatCopywriting"),
                        "NoteCopywriting": _get_action_value("NoteCopywriting"),
                        "accountId": account_id_str,
                        "send_type": str(_get_action_value("send_type", "2")),
                    }

                    # 处理 coupon_id（可能是列表），确保所有元素都是字符串
                    coupon_id_value = _get_action_value("coupon_id")
                    if coupon_id_value:
                        if isinstance(coupon_id_value, str):
                            try:
                                if coupon_id_value.startswith("[") and coupon_id_value.endswith("]"):
                                    parsed_list = json.loads(coupon_id_value)
                                    # 确保列表中的元素都是字符串
                                    action_input_dict["coupon_id"] = [str(item) for item in parsed_list] if isinstance(parsed_list, list) else [str(parsed_list)]
                                elif "," in coupon_id_value:
                                    action_input_dict["coupon_id"] = [x.strip() for x in coupon_id_value.split(",")]
                                else:
                                    action_input_dict["coupon_id"] = [str(coupon_id_value)]
                            except:
                                action_input_dict["coupon_id"] = [str(coupon_id_value)]
                        elif isinstance(coupon_id_value, list):
                            # 处理列表中的每个元素，如果元素是 JSON 数组字符串，需要解析
                            parsed_coupon_list = []
                            for item in coupon_id_value:
                                if isinstance(item, str):
                                    item_str = item.strip()
                                    # 检查是否是 JSON 数组格式的字符串
                                    if item_str.startswith("[") and item_str.endswith("]"):
                                        try:
                                            parsed = json.loads(item_str)
                                            if isinstance(parsed, list):
                                                parsed_coupon_list.extend([str(x) for x in parsed])
                                            else:
                                                parsed_coupon_list.append(str(parsed))
                                        except (json.JSONDecodeError, ValueError):
                                            # 解析失败，按逗号分隔处理
                                            if "," in item_str:
                                                parsed_coupon_list.extend([x.strip() for x in item_str.strip("[]").split(",") if x.strip()])
                                            else:
                                                parsed_coupon_list.append(item_str)
                                    elif "," in item_str:
                                        # 逗号分隔的字符串
                                        parsed_coupon_list.extend([x.strip() for x in item_str.split(",") if x.strip()])
                                    else:
                                        parsed_coupon_list.append(item_str)
                                else:
                                    parsed_coupon_list.append(str(item))
                            action_input_dict["coupon_id"] = parsed_coupon_list
                        else:
                            # 其他类型，转换为字符串列表
                            action_input_dict["coupon_id"] = [str(coupon_id_value)]

                    # 处理 coupon_backup（应该是字符串类型）
                    coupon_backup_value = _get_action_value("coupon_backup")
                    if coupon_backup_value:
                        if isinstance(coupon_backup_value, str):
                            action_input_dict["coupon_backup"] = coupon_backup_value
                        elif isinstance(coupon_backup_value, list):
                            # 如果是列表，转换为逗号分隔的字符串
                            action_input_dict["coupon_backup"] = ",".join(str(x) for x in coupon_backup_value)
                        else:
                            action_input_dict["coupon_backup"] = str(coupon_backup_value)

                    # 处理 ReissueChannel
                    reissue_channel_value = _get_action_value("ReissueChannel")
                    if reissue_channel_value:
                        if isinstance(reissue_channel_value, str):
                            try:
                                if reissue_channel_value.startswith("[") and reissue_channel_value.endswith("]"):
                                    action_input_dict["ReissueChannel"] = json.loads(reissue_channel_value)
                                elif "," in reissue_channel_value:
                                    action_input_dict["ReissueChannel"] = [x.strip() for x in reissue_channel_value.split(",")]
                                else:
                                    action_input_dict["ReissueChannel"] = [reissue_channel_value]
                            except:
                                action_input_dict["ReissueChannel"] = [reissue_channel_value]
                        elif isinstance(reissue_channel_value, list):
                            action_input_dict["ReissueChannel"] = reissue_channel_value

                    # 创建 StrategyActionInput 对象
                    action_input = StrategyActionInput(**action_input_dict)

                    # 对于 action_type 为 1 或 2 的情况，尝试查询内容（如果不存在，使用 detail_id 和 detail_name 直接创建）
                    if action_input.action_type in (1, 2) and action_input.detail_id:
                        try:
                            # 尝试查询内容，如果不存在也不报错，使用 detail_id 和 detail_name 直接创建
                            content = self.contentService.query_content_by_id(
                                tenant_id, action_input.detail_id, action_input.action_type
                            )
                            if not content:
                                logger.warning(f"策略动作第 {idx + 2} 行：内容ID {action_input.detail_id} 不存在（类型：{action_input.action_type}），将使用 detail_id 和 detail_name 直接创建")
                        except Exception as e:
                            # 查询失败也不报错，使用 detail_id 和 detail_name 直接创建
                            logger.warning(f"策略动作第 {idx + 2} 行：查询内容失败 - {str(e)}（内容ID: {action_input.detail_id}），将使用 detail_id 和 detail_name 直接创建")

                    # 先验证数据，不立即创建，收集到列表中稍后统一在事务中创建
                    action_inputs.append((action_input, target_strategy_id, idx))

                except Exception as e:
                    logger.error(f"处理策略动作第 {idx + 2} 行时出错: {e}")
                    errors.append(f"策略动作第 {idx + 2} 行：{str(e)}")
                    continue

        # 第二步：如果有错误，直接返回，不进行数据库操作
        if errors:
            logger.warning(f"导入验证失败，有 {len(errors)} 个错误: {errors}")
            return RespData().fail("400", f"导入验证失败，共 {len(errors)} 个错误。第一个错误: {errors[0]}")

        # 第三步：在一个事务中批量创建所有策略和策略动作
        try:
            with self.conn.Session() as session:
                with session.begin():  # 开始事务
                    # 批量创建策略
                    for strategy_input, strategy_type_id, user_strategy_id, strategy_name, idx in strategy_inputs:
                        try:
                            # 创建策略实体（复用 create_strategy 的逻辑，但使用统一事务）
                            now_date = DateUtils.new_to_yyyy_mm_ddhhmmss()
                            
                            # 如果用户填写了strategy_id，检查是否重复；否则生成新的ID
                            if user_strategy_id:
                                # 确保user_strategy_id是整数
                                try:
                                    user_strategy_id_int = int(user_strategy_id) if not isinstance(user_strategy_id, int) else user_strategy_id
                                except:
                                    user_strategy_id_int = None
                                
                                if user_strategy_id_int:
                                    # 检查用户填写的ID是否已存在
                                    existing_strategy = session.query(StrategyEntity).filter(
                                        StrategyEntity.StrategyId == user_strategy_id_int,
                                        StrategyEntity.TenantId == tenant_id
                                    ).first()
                                    
                                    if existing_strategy:
                                        # 如果已存在，生成新的ID，并建立映射（用户填写的ID -> 新生成的ID）
                                        new_strategy_id = IDUtils(datacenter_id=4).generate()
                                        # 建立映射关系，让策略动作可以通过用户填写的ID找到新生成的ID
                                        strategy_id_map[user_strategy_id_int] = new_strategy_id
                                        strategy_id_map[str(user_strategy_id_int)] = new_strategy_id
                                        logger.info(f"策略ID {user_strategy_id_int} 已存在，生成新的策略ID {new_strategy_id}，并建立映射: {strategy_name}")
                                    else:
                                        # 如果不存在，使用用户填写的ID创建新策略
                                        new_strategy_id = user_strategy_id_int
                                        logger.info(f"使用用户填写的策略ID {new_strategy_id} 创建策略: {strategy_name}")
                                else:
                                    # 无法转换为整数，生成新的ID
                                    new_strategy_id = IDUtils(datacenter_id=4).generate()
                                    logger.warning(f"用户填写的策略ID {user_strategy_id} 无法转换为整数，生成新的策略ID {new_strategy_id}")
                            else:
                                # 用户没有填写ID，生成新的ID
                                new_strategy_id = IDUtils(datacenter_id=4).generate()
                                logger.info(f"生成新的策略ID {new_strategy_id} 创建策略: {strategy_name}")
                            
                            strategy_ent = StrategyEntity(

                            
                                TenantId=tenant_id,

                            
                                CreatedUserId=user_id,
                                StrategyId=new_strategy_id,
                                CreatedAt=now_date,
                                StrategyTypeId=strategy_type_id,
                            )
                            strategy_ext_ent = StrategyExtEntity(
                                StrategyId=new_strategy_id,
                                CreatedAt=now_date,
                            )
                            
                            # 使用 _populate_entities 填充字段
                            self._populate_entities(
                                item=strategy_input,
                                tenant_id=tenant_id,
                                user_id=user_id,
                                now_date=now_date,
                                strategy_ent=strategy_ent,
                                strategy_ext_ent=strategy_ext_ent,
                            )
                            
                            # 添加新策略（因为如果ID重复，我们已经生成了新的ID）
                            session.add(strategy_ent)
                            session.add(strategy_ext_ent)
                            
                            # 建立映射关系
                            strategy_name_to_id[str(strategy_name)] = new_strategy_id
                            if user_strategy_id is not None:
                                strategy_id_map[user_strategy_id] = new_strategy_id
                                strategy_id_map[str(user_strategy_id)] = new_strategy_id
                            
                            created_info.append({"strategy_id": new_strategy_id, "strategy_name": strategy_name})
                            logger.info(f"准备创建策略: {strategy_name} (ID: {new_strategy_id})")
                            
                        except Exception as e:
                            logger.error(f"准备策略第 {idx + 2} 行时出错: {e}")
                            raise  # 抛出异常，触发回滚
                    
                    # 批量创建策略动作
                    for action_input, target_strategy_id, idx in action_inputs:
                        try:
                            # 创建策略动作实体（复用 create_strategy_action 的逻辑，但使用统一事务）
                            # 这里需要调用 create_strategy_action 的核心逻辑，但使用传入的 session
                            # 由于 create_strategy_action 内部使用了 self.conn.insert，我们需要直接创建实体
                            
                            # 处理 DetailId 和 DetailName
                            DetailId = None
                            DetailName = None
                            if action_input.action_type == 1 or action_input.action_type == 2:
                                if action_input.detail_id:
                                    # 确保 detail_id 是字符串格式（处理浮点数情况）
                                    detail_id_str = str(action_input.detail_id).rstrip('.0') if str(action_input.detail_id).endswith('.0') else str(action_input.detail_id)
                                    try:
                                        content = self.contentService.query_content_by_id(
                                            tenant_id, detail_id_str, action_input.action_type
                                        )
                                        if content:
                                            DetailId = str(content.ContentId)
                                            DetailName = content.ContentName
                                        else:
                                            # 内容不存在，使用 detail_id 和 detail_name 直接创建
                                            DetailId = detail_id_str
                                            DetailName = action_input.detail_name or ""
                                    except Exception as e:
                                        # 查询失败，使用 detail_id 和 detail_name 直接创建
                                        logger.warning(f"策略动作第 {idx + 2} 行：查询内容失败 - {str(e)}（内容ID: {detail_id_str}），使用 detail_id 和 detail_name 直接创建")
                                        DetailId = detail_id_str
                                        DetailName = action_input.detail_name or ""
                                else:
                                    DetailId = ""
                                    DetailName = action_input.detail_name or ""
                            elif action_input.action_type == 4:
                                DetailId = self.to_comma_ids(action_input.detail_id)
                                DetailName = self.to_comma_ids(action_input.detail_name)
                            else:
                                DetailId = action_input.detail_id or ""
                                DetailName = action_input.detail_name or ""
                            
                            # 处理 Coupons
                            data = {}
                            if action_input.action_type == 4 or action_input.action_type not in (1, 2, 7):
                                # 确保 coupon_id 列表中的元素都是字符串
                                coupon_list = action_input.coupon_id if action_input.coupon_id is not None else ""
                                if isinstance(coupon_list, list):
                                    # 处理列表中的每个元素
                                    parsed_coupon_list = []
                                    for coupon_item in coupon_list:
                                        if isinstance(coupon_item, str):
                                            # 如果元素是字符串，检查是否是 JSON 数组格式
                                            coupon_str = coupon_item.strip()
                                            if coupon_str.startswith("[") and coupon_str.endswith("]"):
                                                try:
                                                    # 解析 JSON 数组字符串
                                                    parsed = json.loads(coupon_str)
                                                    if isinstance(parsed, list):
                                                        parsed_coupon_list.extend([str(item) for item in parsed])
                                                    else:
                                                        parsed_coupon_list.append(str(parsed))
                                                except (json.JSONDecodeError, ValueError):
                                                    # 解析失败，按逗号分隔处理
                                                    if "," in coupon_str:
                                                        parsed_coupon_list.extend([x.strip() for x in coupon_str.strip("[]").split(",") if x.strip()])
                                                    else:
                                                        parsed_coupon_list.append(coupon_str)
                                            elif "," in coupon_str:
                                                # 逗号分隔的字符串
                                                parsed_coupon_list.extend([x.strip() for x in coupon_str.split(",") if x.strip()])
                                            else:
                                                parsed_coupon_list.append(coupon_str)
                                        else:
                                            parsed_coupon_list.append(str(coupon_item))
                                    coupon_list = parsed_coupon_list if parsed_coupon_list else ""
                                elif coupon_list:
                                    # 如果是字符串，检查是否是 JSON 数组格式
                                    coupon_str = str(coupon_list).strip()
                                    if coupon_str.startswith("[") and coupon_str.endswith("]"):
                                        try:
                                            parsed = json.loads(coupon_str)
                                            coupon_list = [str(item) for item in parsed] if isinstance(parsed, list) else [str(parsed)]
                                        except (json.JSONDecodeError, ValueError):
                                            # 解析失败，按逗号分隔处理
                                            if "," in coupon_str:
                                                coupon_list = [x.strip() for x in coupon_str.strip("[]").split(",") if x.strip()]
                                            else:
                                                coupon_list = [coupon_str]
                                    elif "," in coupon_str:
                                        coupon_list = [x.strip() for x in coupon_str.split(",") if x.strip()]
                                    else:
                                        coupon_list = [str(coupon_list)]
                                else:
                                    coupon_list = ""
                                
                                backup_list = action_input.coupon_backup if action_input.coupon_backup is not None else ""
                                if backup_list and not isinstance(backup_list, str):
                                    backup_list = str(backup_list)
                                
                                data = {
                                    "backupList": backup_list,
                                    "couponList": coupon_list
                                }
                            coupons = json.dumps(data, ensure_ascii=False)
                            
                            # 处理 ReissueAction
                            ReissueAction = json.dumps({}, ensure_ascii=False)
                            if action_input.action_type == 6:
                                ReissueAction = json.dumps({
                                    'ReissueChannel': action_input.ReissueChannel,
                                    'WeChatCopywriting': action_input.WeChatCopywriting,
                                    'NoteCopywriting': action_input.NoteCopywriting
                                }, ensure_ascii=False)
                            
                            # 查询渠道信息
                            channelQuery = [ChannelEntity.ActionType == action_input.action_type]
                            channel = self.conn.get_one(ChannelEntity, channelQuery)
                            
                            # 检查是否已存在相同类型的动作
                            count = self.conn.count(
                                StrategyActionEntity,
                                [StrategyActionEntity.StrategyId == target_strategy_id,
                                 StrategyActionEntity.ActionType == str(action_input.action_type)]
                            )
                            if count > 0:
                                raise ValueError(f"策略动作第 {idx + 2} 行：行为创建重复（策略ID: {target_strategy_id}, 动作类型: {action_input.action_type}）")
                            
                            # 创建策略动作实体
                            now_date = DateUtils.new_to_yyyy_mm_ddhhmmss()
                            strategyActionId = IDUtils(datacenter_id=5).generate()
                            
                            strategyActionEntity = StrategyActionEntity(
                    TenantId=tenant_id,
                    StrategyId=target_strategy_id,
                                ActionId=strategyActionId,
                                ActionType=action_input.action_type,
                                ActionName=action_input.action_name,
                                ContentType=action_input.content_type,
                                Coupons=coupons,
                                DetailId=DetailId or "",
                                DetailName=DetailName or "",
                                PushTime=action_input.push_time or "",
                    CreatedUserId=user_id,
                                CreatedAt=now_date,
                                UpdatedAt=now_date,
                    UpdatedUserId=user_id,
                                ChannelName=channel.ChannelName if channel else "",
                                ReissueAction=ReissueAction,
                                AccountId=action_input.accountId if action_input.accountId is not None else "",
                                SendType=action_input.send_type if action_input.send_type is not None else '2',
                                Status=1
                            )
                            
                            # 添加到会话（不立即提交）
                            session.add(strategyActionEntity)
                            
                            # 更新 StrategyExtEntity 的 CouponId（在事务内直接更新）
                            strategy_ext_query = session.query(StrategyExtEntity).filter(
                                StrategyExtEntity.StrategyId == target_strategy_id
                            ).first()
                            if strategy_ext_query:
                                strategy_ext_query.CouponId = coupons
                                strategy_ext_query.UpdatedAt = now_date
                                session.add(strategy_ext_query)  # 标记为已修改
                                logger.info(f"更新 StrategyExtEntity 的 CouponId (策略ID: {target_strategy_id})")
                            else:
                                logger.warning(f"未找到 StrategyExtEntity (策略ID: {target_strategy_id})，无法更新 CouponId")
                            
                            # 当action_type 为9时，需要更新策略表中绑定企微的策略BindEnterpriseWeChatId
                            if action_input.action_type == 9:
                                # 在事务内更新 StrategyEntity 和 StrategyExtEntity 的 BindEnterpriseWeChatId
                                bind_ids_str = ""
                                if isinstance(action_input.BindEnterpriseWeChatId, list):
                                    if action_input.BindEnterpriseWeChatId:
                                        bind_ids_str = ','.join(str(id) for id in action_input.BindEnterpriseWeChatId if id)
                                elif action_input.BindEnterpriseWeChatId is not None:
                                    bind_ids_str = str(action_input.BindEnterpriseWeChatId)
                                
                                # 更新 StrategyEntity
                                strategy_query = session.query(StrategyEntity).filter(
                                    StrategyEntity.StrategyId == target_strategy_id
                                ).first()
                                if strategy_query:
                                    strategy_query.BindEnterpriseWeChatId = bind_ids_str
                                    strategy_query.UpdatedAt = now_date
                                    session.add(strategy_query)
                                
                                # 更新 StrategyExtEntity
                                if strategy_ext_query:
                                    strategy_ext_query.BindEnterpriseWeChatId = bind_ids_str
                                    strategy_ext_query.UpdatedAt = now_date
                                    session.add(strategy_ext_query)
                            
                            logger.info(f"准备创建策略动作: {action_input.action_name} (策略ID: {target_strategy_id})")
                            
                        except Exception as e:
                            logger.error(f"准备策略动作第 {idx + 2} 行时出错: {e}")
                            raise  # 抛出异常，触发回滚
                    
                    # 所有操作成功，事务会自动提交
                    logger.info(f"成功在事务中创建 {len(created_info)} 个策略和 {len(action_inputs)} 个策略动作")
                    
        except Exception as e:
            # 事务会自动回滚
            logger.error(f"导入失败，已回滚所有操作: {e}")
            return RespData().fail("500", f"导入失败，所有操作已回滚: {str(e)}")

        # 返回结果
        if errors:
            logger.warning(f"导入过程中有 {len(errors)} 个错误: {errors}")
            return RespData().success({
                "created_count": len(created_info),
                "items": created_info,
                "errors": errors,
                "error_count": len(errors)
            })
        else:
            return RespData().success({
                "created_count": len(created_info),
                "items": created_info
            })

