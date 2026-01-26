from dataclasses import dataclass, field
from typing import Any, List, Dict
from lib.constants import Const


@dataclass
class RespData:

    def __init__(self, code=None, msg=None, data=[], obj={}):
        code: int = None
        message: str = None
        data: Any = field(default_factory=list)
        obj: Dict = field(default_factory=dict)
        pageSize: int = 10
        curPage: int = 1
        totalCount: int = 0

    def success(self, data):
        self.code = Const._SUCCESS.value
        self.message = Const._SUCCESS_MESSAGE.value
        self.data = data
        return self.__dict__

    def pagination(self, data, curPage, pageSize, totalCount):
        self.code = Const._SUCCESS.value
        self.message = Const._SUCCESS_MESSAGE.value
        self.curPage = curPage
        self.pageSize = pageSize
        self.totalCount = totalCount
        self.data = data
        return self.__dict__

    def fail(self, errorCode, errorMessage):
        self.code = errorCode
        self.message = errorMessage
        return self.__dict__

    def fail400(self):
        self.code = Const._FAIL_400.value
        self.message = Const._FAIL_400.value
        return self.__dict__

    def fail401(self):
        self.code = Const._FAIL_401.value
        self.message = Const._FAIL_401.value
        return self.__dict__

    def fail403(self):
        self.code = Const._FAIL_403.value
        self.message = Const._FAIL_403.value
        return self.__dict__

    def fail404(self):
        self.code = Const._FAIL_404.value
        self.message = Const._FAIL_404.value
        return self.__dict__

    def fail500(self):
        self.code = Const._FAIL_500.value
        self.message = Const._FAIL_500.value
        return self.__dict__
    
    def fail999(self,errorMessage:str):
        self.code = Const._FAIL_999.value
        self.message = errorMessage
        return self.__dict__
