

from lib.log.AppLogger import AppLogger
from loguru import logger



from service.push_service import PushService
from service.workflow_service import WorkflowService
from service.token_service import TokenService
from service.scheduler_manager import sched 

if __name__ == "__main__":

    AppLogger.configure()
   
    sched.start()            
    logger.info("####service port:" + str(7000) + ", loading >>> ")

   