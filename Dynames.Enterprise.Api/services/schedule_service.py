import pytz
# from lib.db.sqlserver_orm import sqlserver_utils
from lib.db.pg_orm import postgres_utils
from lib.utils.sms_util import SMSService
from models.entity.strategy.push_record_entity import PushSMSRecordEntity
from models.entity.strategy.schedule_instance_entity import ScheduleInstanceEntity
from models.entity.strategy.strategy_entity import StrategyEntity
from models.entity.strategy.strategy_action_entity import StrategyActionEntity
from models.entity.platform.platform_entity import PlatformSMSEntity
from lib.utils.id_util import IDUtils
from loguru import logger
from lib.utils.date_util import DateUtils
from datetime import datetime, timedelta



class ScheduleService:
    def __init__(self, update_time_window=5):
        # self.conn = sqlserver_utils
        self.conn=postgres_utils
        self.update_time_window = update_time_window

    def get_related_instances(self, tenant_id: str, startegy_id: int, action_id: int = None):
        """
        Retrieves the schedule instances associated with the specified tenant, strategy, and optionally, action.

        Args:
            tenant_id (str): The unique identifier of the tenant.
            startegy_id (int): The unique identifier of the strategy.
            action_id (int, optional): The unique identifier of the action. If not provided, all related instances are queried.

        Returns:
            list: A list of schedule instances that match the specified criteria.
        """
        # Construct the query conditions to filter instances by strategy, tenant, and status (1 or 2)
        schedule_instance_query = [
            ScheduleInstanceEntity.StrategyId == startegy_id,
            ScheduleInstanceEntity.TenantId == tenant_id,
            (ScheduleInstanceEntity.Status == 1) | (ScheduleInstanceEntity.Status == 2),
        ]

        # If an action_id is provided, add it to the query conditions
        if action_id is not None:
            schedule_instance_query.append(ScheduleInstanceEntity.ActionId == action_id)

        # Filter the schedule instances based on the constructed query
        related_instances = self.conn.filter(ScheduleInstanceEntity, schedule_instance_query)

        return related_instances

    def can_delete_instance(self, original_target_time, timezone) -> bool:
        """
        Checks if an instance can be updated based on the original target time.

        Args:
            original_target_time (datetime): The original target time of the instance.

        Returns:
            bool: True if the instance can be updated, False otherwise.
        """
        target_timezone = pytz.timezone(timezone)
        current_local_datetime = datetime.now(target_timezone)
        original_target_time = target_timezone.localize(original_target_time)
        delta = original_target_time - current_local_datetime
        logger.info(f"Time difference between current time and original target time: {delta}")

        return delta.total_seconds() > self.update_time_window * 60

    def get_sms_service_config(self, tenant_id: str):
        """
        Retrieves the SMS service configuration for the specified tenant.

        Args:
            tenant_id (str): The unique identifier of the tenant.

        Returns:
            dict: The SMS service configuration parameters.
        """
        condition = [PlatformSMSEntity.TenantId == tenant_id, PlatformSMSEntity.APIType == "abort"]
        platform = self.conn.get_unique(PlatformSMSEntity, condition)
        return platform.toServiceParam()

    def abort_request(self, tenant_id, instance: ScheduleInstanceEntity):
        """
        Sends an abort request for the specified schedule instance.

        Args:
            tenant_id (str): The unique identifier of the tenant.
            instance (ScheduleInstanceEntity): The schedule instance to abort.
        """
        condition = [
            PushSMSRecordEntity.TenantId == instance.TenantId,
            PushSMSRecordEntity.ScheduleId == instance.ScheduleId,
        ]
        message_id = self.conn.get_unique(PushSMSRecordEntity, condition).ResponseBody["MessageID"]
        platform_config = self.get_sms_service_config(tenant_id)
        sms_service = SMSService(auth_token=platform_config["auth_token"], url=platform_config["url"])
        sms_service.abort_request(message_id)

    def handle_instance_deletion(self, tenant_id, instance: ScheduleInstanceEntity):
        """
        Handles the deletion of a schedule instance, including aborting it if necessary.

        Args:
            tenant_id (str): The unique identifier of the tenant.
            instance (ScheduleInstanceEntity): The schedule instance to delete.
        """
        if instance.Status == 2:
            self.abort_request(tenant_id, instance)
        self.conn.delete(instance)

    def recall_schedule_instance(self, tenant_id: str, strategy_id: int, action_id: int = None,
                                 create_new: bool = True):
        """
        Recalls and optionally recreates schedule instances associated with the specified tenant, strategy, and action.

        Args:
            tenant_id (str): The unique identifier of the tenant.
            strategy_id (int): The unique identifier of the strategy.
            action_id (int, optional): The unique identifier of the action. If not provided, all related instances are recalled.
            create_new (bool, optional): Whether to create a new instance after deletion. Defaults to True.

        Returns:
            bool: False if an error occurs during the process, otherwise None.
        """
        related_instances = self.get_related_instances(tenant_id, strategy_id, action_id)
        logger.info(f"{len(related_instances)} related instances were found")
        try:
            for instance in related_instances:
                if self.can_delete_instance(instance.TargetTime, instance.TimeZone):
                    self.handle_instance_deletion(tenant_id, instance)
                    logger.info(f"Instance {instance.ScheduleId} was deleted")
                    if create_new:
                        self.create_instance(tenant_id, instance.StrategyId, instance.ActionId)
                        logger.info(f"Instance {instance.ScheduleId} was created")
                else:
                    raise Exception("Instance cannot be updated")
        except Exception as e:
            logger.error(f"Error occurred: {str(e)}")
            return False

    def get_strategy(self, tenant_id: str, startegy_id: int):
        """
        Retrieves the strategy entity associated with the specified tenant and strategy ID.

        Args:
            tenant_id (str): The unique identifier of the tenant.
            startegy_id (int): The unique identifier of the strategy.

        Returns:
            StrategyEntity: The strategy entity matching the specified criteria.
        """
        condition = [
            StrategyEntity.StrategyId == startegy_id,
            StrategyEntity.TenantId == tenant_id,
        ]
        strategy = self.conn.get_unique(StrategyEntity, condition)
        return strategy

    def get_action(self, tenant_id: str, action_id: int):
        """
        Retrieves the action entity associated with the specified tenant and action ID.

        Args:
            tenant_id (str): The unique identifier of the tenant.
            action_id (int): The unique identifier of the action.

        Returns:
            StrategyActionEntity: The action entity matching the specified criteria.
        """
        condition = [
            StrategyActionEntity.ActionId == action_id,
            StrategyActionEntity.TenantId == tenant_id,
        ]
        action = self.conn.get_unique(StrategyActionEntity, condition)
        return action

    def get_single_task_send_time(self, current_local_time, timezone, end_date, target_time):
        """
        Calculates the next task send time for a single-time schedule.

        Args:
            current_local_time (datetime): The current local time.
            timezone (pytz.timezone): The timezone for the task.
            end_date (datetime): The end date of the schedule.
            target_time (datetime.time): The target time for the task.

        Returns:
            datetime: The next task send time if it is within the schedule range, otherwise None.
        """
        if current_local_time > end_date:
            return None
        else:
            next_task_send_time = timezone.localize(datetime.combine(end_date, target_time))
            return next_task_send_time

    def get_cycle_task_send_time(self, start_date, end_date, schedule_value, timezone, target_time_str,
                                 time_format='%H:%M',
                                 current_datetime=None):
        """
        Calculates the next task send time for a cyclic schedule.

        Args:
            start_date (datetime): The start date of the schedule.
            end_date (datetime): The end date of the schedule.
            schedule_value (list): The list of weekdays (0-6) when the task should be sent.
            timezone (pytz.timezone): The timezone for the task.
            target_time_str (str): The target time for the task in string format.
            time_format (str, optional): The format of the target time string. Defaults to '%H:%M'.
            current_datetime (datetime, optional): The current datetime. If not provided, it uses the current time in the specified timezone.

        Returns:
            datetime: The next task send time if it is within the schedule range, otherwise None.
        """
        target_time = datetime.strptime(target_time_str, time_format).time()
        target_timezone = pytz.timezone(timezone)
        current_datetime = current_datetime if current_datetime else datetime.now(target_timezone)
        start_date = target_timezone.localize(start_date)
        start_date = max(start_date, current_datetime)
        end_date = target_timezone.localize(end_date)
        days_diff = (end_date - current_datetime).days + 1

        for i in range(days_diff):
            day = start_date + timedelta(days=i)
            if day.weekday() in schedule_value:
                next_datetime = target_timezone.localize(
                    datetime.combine(day, target_time)
                )
                if next_datetime < current_datetime:
                    continue
                if next_datetime > end_date:
                    continue
                return next_datetime
        return None

    def get_next_task_send_time(self, strategy, action, timezone, time_format='%H:%M'):
        """
        Determines the next task send time based on the schedule type (single-time or cyclic).

        Args:
            strategy (StrategyEntity): The strategy entity containing schedule details.
            action (StrategyActionEntity): The action entity containing the target time.
            timezone (pytz.timezone): The timezone for the task.
            time_format (str, optional): The format of the target time string. Defaults to '%H:%M'.

        Returns:
            datetime: The next task send time if it is within the schedule range, otherwise None.
        """
        # Convert target_time_str to datetime.time
        target_time = datetime.strptime(action.PushTime, time_format).time()
        target_timezone = pytz.timezone(timezone)

        # Get current datetime in target timezone
        current_local_datetime = datetime.now(target_timezone)

        # Convert start_date and end_date to datetime objects in target timezone
        start_datetime = target_timezone.localize(strategy.StartDate)
        end_datetime = target_timezone.localize(strategy.EndDate)
        if strategy.ScheduleType == 'SingleTime':
            next_task_send_time = self.get_single_task_send_time(
                current_local_datetime, target_timezone, end_datetime, target_time
            )
        else:
            next_task_send_time = self.get_cycle_task_send_time(
                strategy.StartDate, strategy.EndDate, eval(strategy.ScheduleValue), strategy.TimeZone, action.PushTime,
                time_format='%H:%M', current_datetime=None
            )
        # Check if next_task_datetime is within the start_date and end_date
        if next_task_send_time is not None:
            return next_task_send_time
        logger.info(f'next_task_send_time {next_task_send_time}')
        # If no valid date found within the range, raise an error
        logger.info("No valid task datetime found within the specified date range")
        return None

    def create_instance(self, tenant_id: str, strategy_id: int, action_id: int):
        """
        Creates a new schedule instance for the specified tenant, strategy, and action.

        Args:
            tenant_id (str): The unique identifier of the tenant.
            strategy_id (int): The unique identifier of the strategy.
            action_id (int): The unique identifier of the action.

        Raises:
            ValueError: If the ScheduleValue of the strategy is None.

        Returns:
            None
        """
        strategy = self.get_strategy(tenant_id, strategy_id)
        action = self.get_action(tenant_id, action_id)
        if strategy.ScheduleValue is None:
            raise ValueError("ScheduleValue cannot be None")
        elif strategy.Status == 0:
            logger.info("Strategy is not active")
            return None
        else:
            target_datetime = self.get_next_task_send_time(
                strategy=strategy, action=action, timezone=strategy.TimeZone, time_format='%H:%M'
            )
        if target_datetime is not None:
            instance = ScheduleInstanceEntity(
                TenantId=tenant_id,
                ScheduleId=IDUtils(datacenter_id=10).generate(),
                StrategyId=strategy_id,
                ActionId=action_id,
                TargetTime=target_datetime,
                TargetTimeUTC=target_datetime.astimezone(pytz.utc),
                Status=1,
                TimeZone=strategy.TimeZone,
                ActionType=action.ActionType,
                CreatedAt=DateUtils.new_to_yyyy_mm_ddhhmmss(),
            )

            self.conn.insert(instance)
            logger.info(f"Created instance")
        else:
            logger.info(f"No need to create new instance for strategy_id: {strategy_id}")

    def get_all_strategy_action(self, strategy_id: int, tenant_id):
        """
        Retrieves all actions associated with the specified strategy and tenant.

        Args:
            strategy_id (int): The unique identifier of the strategy.
            tenant_id (str): The unique identifier of the tenant.

        Returns:
            list: A list of action entities associated with the specified strategy and tenant.
        """
        condition = [
            StrategyActionEntity.StrategyId == strategy_id,
            StrategyActionEntity.TenantId == tenant_id,
        ]
        actions = self.conn.filter(StrategyActionEntity, condition)
        return actions

    def create_strategy_instance(self, tenant_id: str, strategy_id: int):
        """
        Creates schedule instances for all actions associated with the specified strategy and tenant.

        Args:
            tenant_id (str): The unique identifier of the tenant.
            strategy_id (int): The unique identifier of the strategy.

        Returns:
            None
        """
        actions = self.get_all_strategy_action(strategy_id, tenant_id)
        for action in actions:
            self.create_instance(tenant_id, strategy_id, action.ActionId)
