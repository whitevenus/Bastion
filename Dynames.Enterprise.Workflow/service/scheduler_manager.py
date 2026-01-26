# scheduler_manager.py
# ----------------------------------------------------------
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.executors.pool import ThreadPoolExecutor
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.triggers.cron import CronTrigger
from zoneinfo import ZoneInfo
from loguru import logger
import functools
import logging

class SchedulerManager:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(
        self,
        timezone: str = "Asia/Shanghai",
        max_workers: int = 10,
        use_sql_jobstore: bool = False,
        jobstore_url: str | None = None,
    ):
        if hasattr(self, "_initialized"):
            return
        self._initialized = True

        tz = ZoneInfo(timezone)

        # 只有在需要持久化时才构建 jobstores 字典
        jobstores_cfg = None
        if use_sql_jobstore:
            if not jobstore_url:
                raise ValueError("Must supply jobstore_url when use_sql_jobstore=True")
            jobstores_cfg = {"default": SQLAlchemyJobStore(url=jobstore_url)}

        # ✅ 关键修复：仅当 jobstores_cfg 不为空时再作为参数传入
        scheduler_kwargs = dict(
            timezone=tz,
            executors={"default": ThreadPoolExecutor(max_workers)},
            job_defaults={"coalesce": True, "misfire_grace_time": 30},
        )
        if jobstores_cfg:
            scheduler_kwargs["jobstores"] = jobstores_cfg

        self.scheduler = BlockingScheduler(**scheduler_kwargs)

        logging.getLogger("apscheduler").setLevel(logging.INFO)
        logger.info(f"Scheduler initialized (tz={timezone})")
    # def scheduled_interval(**interval_kwargs):
    #     """
    #     只在函数对象上挂个标记，真正注册推迟到实例化之后再做。
    #     """
    #     def deco(func):
    #         func.__interval_kwargs__ = interval_kwargs      # ← 加个自定义属性
    #         return func
    #     return deco

    # ────────── 注册接口 ──────────
    def add_interval_job(self, func, *, id=None, **interval):
        self.scheduler.add_job(
            func,
            trigger="interval",
            id=id or func.__name__,
            replace_existing=True,
            **interval,
        )
        logger.info(f"[REG] interval job '{id or func.__name__}' -> {interval}")

    def add_cron_job(self, func, *, id=None, timezone=None, **expr):
        trig = CronTrigger(timezone=timezone or self.scheduler.timezone, **expr)
        self.scheduler.add_job(
            func, trigger=trig, id=id or func.__name__, replace_existing=True
        )
        logger.info(f"[REG] cron job '{id or func.__name__}' -> {expr}")

    # ────────── 装饰器语法 ──────────
    def scheduled_interval(self, **interval):
        def deco(func):
            self.add_interval_job(func, **interval)
            return func
        return deco

    def scheduled_cron(self, **expr):
        def deco(func):
            self.add_cron_job(func, **expr)
            return func
        return deco

    # ────────── 启动 ──────────
    def start(self):
        logger.info("🔔 Scheduler started.")
        try:
            self.scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            logger.info("⏹️  Scheduler stopped.")

# 全局实例
sched = SchedulerManager()
